"""Tree-walking interpreter for DjongLang enforcing immutability (`let` vs `let mut`) and Result/Option safety."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from djonglang import ast_nodes as ast
from djonglang.parser import parse_source


class DjongRuntimeError(RuntimeError):
    """Raised on runtime errors such as mutating an immutable `let` binding."""


class _ReturnSignal(Exception):
    """Internal control-flow signal carrying a function return value."""

    def __init__(self, value: Any) -> None:
        """Initialize the return signal with the returned value."""
        self.value = value


class _BreakSignal(Exception):
    """Internal control-flow signal raised by a `break` statement."""

    pass


class _ContinueSignal(Exception):
    """Internal control-flow signal raised by a `continue` statement."""

    pass


@dataclass
class DjongResult:
    """Rust-inspired Result<T, E> container (`Ok(val)` / `Err(msg)`)."""

    ok: bool
    value: Any

    def __repr__(self) -> str:
        """Return a readable `Ok(...)` or `Err(...)` representation."""
        return f"Ok({self.value!r})" if self.ok else f"Err({self.value!r})"


@dataclass
class DjongOption:
    """Rust-inspired Option<T> container (`Some(val)` / `None`)."""

    some: bool
    value: Any = None

    def __repr__(self) -> str:
        """Return a readable `Some(...)` or `None` representation."""
        return f"Some({self.value!r})" if self.some else "None"


@dataclass
class DjongStructInstance:
    """Runtime instance of a user-defined DjongLang `struct`."""

    type_name: str
    fields: dict[str, Any]

    def __repr__(self) -> str:
        """Return a formatted representation of the struct type and its fields."""
        inner = ", ".join(f"{k}: {v!r}" for k, v in self.fields.items())
        return f"{self.type_name} {{ {inner} }}"


class Environment:
    """Lexical scope tracking variable values and immutability flags."""

    def __init__(self, parent: "Environment | None" = None) -> None:
        """Create a new lexical environment with an optional enclosing parent."""
        self.parent = parent
        self.bindings: dict[str, tuple[Any, bool]] = {}  # name -> (value, mutable)

    def define(self, name: str, value: Any, *, mutable: bool = False) -> None:
        """Bind `name` to `value` in the current scope with the given mutability."""
        self.bindings[name] = (value, mutable)

    def get(self, name: str) -> Any:
        """Look up `name` in the current scope or enclosing parent scopes."""
        if name in self.bindings:
            return self.bindings[name][0]
        if self.parent is not None:
            return self.parent.get(name)
        raise DjongRuntimeError(f"Undefined identifier: {name}")

    def assign(self, name: str, value: Any) -> None:
        """Reassign an existing mutable variable in the nearest enclosing scope."""
        if name in self.bindings:
            _, mutable = self.bindings[name]
            if not mutable:
                raise DjongRuntimeError(f"Cannot reassign immutable variable '{name}'. Declare it with 'let mut {name} = ...'.")
            self.bindings[name] = (value, True)
            return
        if self.parent is not None:
            self.parent.assign(name, value)
            return
        raise DjongRuntimeError(f"Undefined variable: {name}")


class DjongFunction:
    """Callable user-defined function capturing its defining lexical environment."""

    def __init__(self, decl: ast.FnDecl, closure: Environment) -> None:
        """Initialize a function value from its AST declaration and closure scope."""
        self.decl = decl
        self.closure = closure


class Interpreter:
    """Executes DjongLang AST programs with a zero-dependency standard library."""

    def __init__(
        self,
        *,
        stdout: Callable[[str], None] | None = None,
        base_dir: Path | str | None = None,
        max_call_depth: int = 256,
    ) -> None:
        """Initialize the interpreter state, global environment, and built-in functions."""
        self.output: list[str] = []
        self._stdout = stdout or self._default_print
        self.structs: dict[str, ast.StructDecl] = {}
        self.global_env = Environment()
        self._root_dir: Path = Path(base_dir).resolve() if base_dir is not None else Path.cwd().resolve()
        self._current_dir: Path = self._root_dir
        self._loaded_modules: set[Path] = set()
        self._loading_modules: set[Path] = set()
        self._max_call_depth: int = max(1, int(max_call_depth))
        self._call_depth: int = 0
        self._install_stdlib()

    def _default_print(self, line: str) -> None:
        """Record an output line and print it to standard output."""
        self.output.append(line)
        print(line)

    def _install_stdlib(self) -> None:
        """Register built-in standard library functions and constructors in global scope."""
        def _dj_print(*args: Any) -> None:
            """Format and emit one or more values through the configured stdout sink."""
            text = " ".join(self._format_val(a) for a in args)
            self._stdout(text)

        builtins: dict[str, Any] = {
            "print": _dj_print,
            "len": lambda x: len(x),
            "str": lambda x: self._format_val(x),
            "int": lambda x: int(x),
            "float": lambda x: float(x),
            "abs": lambda x: abs(x),
            "min": lambda a, b: a if a < b else b,
            "max": lambda a, b: a if a > b else b,
            "range": lambda *a: list(range(*[int(v) for v in a])),
            "push": lambda lst, item: (lst.append(item), lst)[1],
            "keys": lambda m: list(m.keys()),
            "type_of": lambda x: x.type_name if isinstance(x, DjongStructInstance) else type(x).__name__,
            # Result & Option constructors and helpers
            "Ok": lambda v: DjongResult(True, v),
            "Err": lambda e: DjongResult(False, e),
            "Some": lambda v: DjongOption(True, v),
            "None": DjongOption(False, None),
            "is_ok": lambda r: isinstance(r, DjongResult) and r.ok,
            "is_err": lambda r: isinstance(r, DjongResult) and not r.ok,
            "is_some": lambda o: isinstance(o, DjongOption) and o.some,
            "is_none": lambda o: isinstance(o, DjongOption) and not o.some,
            "unwrap_or": lambda box, fallback: box.value if ((isinstance(box, DjongResult) and box.ok) or (isinstance(box, DjongOption) and box.some)) else fallback,
            # Data & Crypto stdlib
            "json_encode": lambda v: json.dumps(v),
            "json_decode": lambda s: DjongResult(True, json.loads(s)) if isinstance(s, str) else DjongResult(False, "Expected string"),
            "sha256": lambda s: hashlib.sha256(str(s).encode("utf-8")).hexdigest(),
            "read_file": lambda p: DjongResult(True, Path(p).read_text(encoding="utf-8")) if Path(p).exists() else DjongResult(False, f"File not found: {p}"),
            "write_file": lambda p, content: (Path(p).write_text(str(content), encoding="utf-8"), DjongResult(True, True))[1],
        }
        for name, val in builtins.items():
            self.global_env.define(name, val, mutable=False)

    @staticmethod
    def _format_val(val: Any) -> str:
        """Convert a runtime value into its DjongLang string representation."""
        if isinstance(val, bool):
            return "true" if val else "false"
        if val is None:
            return "()"
        return str(val)

    def run(self, source: str, *, source_path: Path | str | None = None) -> Any:
        """Parses and executes DjongLang source, auto-invoking `main()` if defined."""
        prev_dir = self._current_dir
        prev_root = self._root_dir
        resolved_src: Path | None = None
        if source_path is not None:
            resolved_src = Path(source_path).resolve()
            self._current_dir = resolved_src.parent
            self._root_dir = resolved_src.parent
            self._loading_modules.add(resolved_src)
        try:
            program = parse_source(source)
            last = None
            for stmt in program.statements:
                last = self._exec(stmt, self.global_env)
            # Auto-run main() if the program defines it
            if "main" in self.global_env.bindings:
                main_fn = self.global_env.get("main")
                if isinstance(main_fn, DjongFunction):
                    return self._call(main_fn, [])
            return last
        finally:
            if resolved_src is not None:
                self._loading_modules.discard(resolved_src)
                self._loaded_modules.add(resolved_src)
            self._current_dir = prev_dir
            self._root_dir = prev_root

    def _exec_import(self, node: ast.ImportStmt, env: Environment) -> None:
        """Loads and executes a relative `.djong` module into the current scope.

        Guards against path traversal outside the project root, null bytes,
        circular/duplicate imports, and skips any `main()` in imported modules.
        """
        raw_path = node.path
        if "\x00" in raw_path or not raw_path.strip():
            raise DjongRuntimeError(f"Invalid import path: {raw_path!r}")
        rel_path = Path(raw_path)
        if rel_path.is_absolute():
            raise DjongRuntimeError(f"Absolute import paths are forbidden: {raw_path!r}")

        candidate = (self._current_dir / rel_path).resolve()
        try:
            candidate.relative_to(self._root_dir)
        except ValueError as exc:
            raise DjongRuntimeError(f"Import path escapes project root: {raw_path!r}") from exc

        if not candidate.is_file():
            raise DjongRuntimeError(f"Import file not found: {raw_path}")

        if candidate in self._loading_modules or candidate in self._loaded_modules:
            return None

        prev_dir = self._current_dir
        self._current_dir = candidate.parent
        self._loading_modules.add(candidate)
        try:
            mod_source = candidate.read_text(encoding="utf-8")
            mod_program = parse_source(mod_source)
            for stmt in mod_program.statements:
                # Never overwrite or auto-run an imported module's main()
                if isinstance(stmt, ast.FnDecl) and stmt.name == "main":
                    continue
                self._exec(stmt, env)
        finally:
            self._loading_modules.discard(candidate)
            self._loaded_modules.add(candidate)
            self._current_dir = prev_dir
        return None

    def _exec_block(self, stmts: list[Any], env: Environment) -> Any:
        """Execute a sequence of statements in `env` and return the last value."""
        last = None
        for stmt in stmts:
            last = self._exec(stmt, env)
        return last

    def _exec(self, node: Any, env: Environment) -> Any:
        """Execute a single statement AST node within the given lexical environment."""
        if isinstance(node, ast.ImportStmt):
            return self._exec_import(node, env)
        if isinstance(node, ast.LetStmt):
            val = self._eval(node.value, env)
            env.define(node.name, val, mutable=node.mutable)
            return val
        if isinstance(node, ast.AssignStmt):
            val = self._eval(node.value, env)
            if isinstance(node.target, ast.Identifier):
                env.assign(node.target.name, val)
            elif isinstance(node.target, ast.IndexExpr):
                obj = self._eval(node.target.obj, env)
                idx = self._eval(node.target.index, env)
                obj[idx] = val
            elif isinstance(node.target, ast.FieldExpr):
                obj = self._eval(node.target.obj, env)
                if isinstance(obj, DjongStructInstance):
                    obj.fields[node.target.field] = val
                elif isinstance(obj, dict):
                    obj[node.target.field] = val
                else:
                    raise DjongRuntimeError(f"Cannot set field '{node.target.field}' on {type(obj).__name__}")
            return val
        if isinstance(node, ast.FnDecl):
            fn = DjongFunction(node, env)
            env.define(node.name, fn, mutable=False)
            return fn
        if isinstance(node, ast.StructDecl):
            self.structs[node.name] = node
            return None
        if isinstance(node, ast.ReturnStmt):
            val = self._eval(node.value, env) if node.value is not None else None
            raise _ReturnSignal(val)
        if isinstance(node, ast.IfStmt):
            if self._eval(node.condition, env):
                return self._exec_block(node.then_branch, Environment(env))
            if node.else_branch:
                return self._exec_block(node.else_branch, Environment(env))
            return None
        if isinstance(node, ast.WhileStmt):
            while self._eval(node.condition, env):
                try:
                    self._exec_block(node.body, Environment(env))
                except _ContinueSignal:
                    continue
                except _BreakSignal:
                    break
            return None
        if isinstance(node, ast.ForStmt):
            iterable = self._eval(node.iterable, env)
            for item in iterable:
                loop_env = Environment(env)
                loop_env.define(node.var_name, item, mutable=False)
                try:
                    self._exec_block(node.body, loop_env)
                except _ContinueSignal:
                    continue
                except _BreakSignal:
                    break
            return None
        if isinstance(node, ast.BreakStmt):
            raise _BreakSignal()
        if isinstance(node, ast.ContinueStmt):
            raise _ContinueSignal()
        if isinstance(node, ast.ExprStmt):
            return self._eval(node.expr, env)
        raise DjongRuntimeError(f"Unknown statement: {node!r}")

    def _call(self, callee: Any, args: list[Any]) -> Any:
        """Invoke a DjongLang user-defined function or native Python callable."""
        if isinstance(callee, DjongFunction):
            if len(args) != len(callee.decl.params):
                raise DjongRuntimeError(
                    f"Function '{callee.decl.name}' expects {len(callee.decl.params)} args, got {len(args)}"
                )
            if self._call_depth >= self._max_call_depth:
                raise DjongRuntimeError(f"Maximum call depth ({self._max_call_depth}) exceeded")
            call_env = Environment(callee.closure)
            for (p_name, _), arg in zip(callee.decl.params, args):
                call_env.define(p_name, arg, mutable=False)
            self._call_depth += 1
            try:
                return self._exec_block(callee.decl.body, call_env)
            except _ReturnSignal as ret:
                return ret.value
            finally:
                self._call_depth -= 1
        if callable(callee):
            return callee(*args)
        raise DjongRuntimeError(f"Object of type {type(callee).__name__} is not callable")

    def _eval(self, node: Any, env: Environment) -> Any:
        """Evaluate an expression AST node in the given lexical environment."""
        if isinstance(node, ast.Literal):
            return node.value
        if isinstance(node, ast.Identifier):
            return env.get(node.name)
        if isinstance(node, ast.ListExpr):
            return [self._eval(it, env) for it in node.items]
        if isinstance(node, ast.MapExpr):
            return {self._eval(k, env): self._eval(v, env) for k, v in node.entries}
        if isinstance(node, ast.StructInitExpr):
            if node.struct_name not in self.structs:
                raise DjongRuntimeError(f"Unknown struct: {node.struct_name}")
            fields = {k: self._eval(v, env) for k, v in node.fields}
            return DjongStructInstance(node.struct_name, fields)
        if isinstance(node, ast.UnaryOp):
            val = self._eval(node.operand, env)
            if node.op == "-":
                return -val
            if node.op == "not":
                return not val
        if isinstance(node, ast.BinaryOp):
            if node.op == "and":
                return bool(self._eval(node.left, env) and self._eval(node.right, env))
            if node.op == "or":
                return bool(self._eval(node.left, env) or self._eval(node.right, env))
            left = self._eval(node.left, env)
            right = self._eval(node.right, env)
            if node.op == "+":
                if isinstance(left, str) or isinstance(right, str):
                    return self._format_val(left) + self._format_val(right)
                return left + right
            if node.op == "-": return left - right
            if node.op == "*": return left * right
            if node.op == "/": return left / right
            if node.op == "%": return left % right
            if node.op == "==": return left == right
            if node.op == "!=": return left != right
            if node.op == "<": return left < right
            if node.op == "<=": return left <= right
            if node.op == ">": return left > right
            if node.op == ">=": return left >= right
        if isinstance(node, ast.CallExpr):
            callee = self._eval(node.callee, env)
            args = [self._eval(a, env) for a in node.args]
            return self._call(callee, args)
        if isinstance(node, ast.IndexExpr):
            return self._eval(node.obj, env)[self._eval(node.index, env)]
        if isinstance(node, ast.FieldExpr):
            obj = self._eval(node.obj, env)
            if isinstance(obj, DjongStructInstance):
                if node.field not in obj.fields:
                    raise DjongRuntimeError(f"Field '{node.field}' not found on struct {obj.type_name}")
                return obj.fields[node.field]
            if isinstance(obj, dict):
                return obj.get(node.field)
            raise DjongRuntimeError(f"Cannot read field '{node.field}' on {type(obj).__name__}")
        if isinstance(node, ast.MatchExpr):
            subject = self._eval(node.subject, env)
            for arm in node.arms:
                matched, binding = self._match_pattern(arm, subject)
                if matched:
                    arm_env = Environment(env)
                    if binding is not None:
                        b_name, b_val = binding
                        if b_name != "_":
                            arm_env.define(b_name, b_val, mutable=False)
                    if arm.is_block:
                        return self._exec_block(arm.body, arm_env)
                    return self._eval(arm.body, arm_env)
            return None
        raise DjongRuntimeError(f"Unknown expression: {node!r}")

    @staticmethod
    def _match_pattern(arm: ast.MatchArm, subject: Any) -> tuple[bool, tuple[str, Any] | None]:
        """Tests whether `subject` matches a single `MatchArm` pattern."""
        kind = arm.pattern_kind
        if kind == "wildcard":
            return (True, None)
        if kind == "ok":
            if isinstance(subject, DjongResult) and subject.ok:
                return (True, (arm.pattern_value, subject.value))
            return (False, None)
        if kind == "err":
            if isinstance(subject, DjongResult) and not subject.ok:
                return (True, (arm.pattern_value, subject.value))
            return (False, None)
        if kind == "some":
            if isinstance(subject, DjongOption) and subject.some:
                return (True, (arm.pattern_value, subject.value))
            return (False, None)
        if kind == "none":
            if isinstance(subject, DjongOption) and not subject.some:
                return (True, None)
            return (False, None)
        if kind == "literal":
            pat = arm.pattern_value
            # Distinguish bool from int (in Python True == 1 and False == 0)
            if isinstance(pat, bool) or isinstance(subject, bool):
                return (type(subject) is type(pat) and subject == pat, None)
            return (subject == pat, None)
        return (False, None)
