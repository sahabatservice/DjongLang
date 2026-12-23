"""Static type and immutability checker for DjongLang (.djong) ASTs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from djonglang import ast_nodes as ast
from djonglang.parser import parse_source


@dataclass(frozen=True)
class TypeDiagnostic:
    """Single static analysis warning or error."""

    message: str


class TypeChecker:
    """Performs compile-time immutability, arity, struct-field, and basic type checking."""

    def __init__(self, *, base_dir: Path | None = None) -> None:
        """Initialize the type checker state and optional base directory for imports."""
        self.errors: list[TypeDiagnostic] = []
        self.structs: dict[str, dict[str, str]] = {}
        self.functions: dict[str, tuple[list[tuple[str, str | None]], str | None]] = {}
        self._base_dir = base_dir
        self._seen_imports: set[Path] = set()

    def _collect_decls(self, program: ast.Program, cur_dir: Path | None) -> None:
        """Collect top-level struct and function signatures, following relative imports."""
        for stmt in program.statements:
            if isinstance(stmt, ast.StructDecl):
                self.structs[stmt.name] = {k: (t or "any") for k, t in stmt.fields}
            elif isinstance(stmt, ast.FnDecl):
                self.functions[stmt.name] = (stmt.params, stmt.return_type)
            elif isinstance(stmt, ast.ImportStmt) and cur_dir is not None:
                raw_path = stmt.path
                if "\x00" in raw_path or not raw_path.strip() or Path(raw_path).is_absolute():
                    self.errors.append(TypeDiagnostic(f"Unsafe import path: {raw_path!r}"))
                    continue
                root_dir = self._base_dir.resolve() if self._base_dir is not None else cur_dir.resolve()
                candidate = (cur_dir / raw_path).resolve()
                try:
                    candidate.relative_to(root_dir)
                except ValueError:
                    self.errors.append(TypeDiagnostic(f"Import path escapes project root: {raw_path!r}"))
                    continue
                if candidate.is_file() and candidate not in self._seen_imports:
                    self._seen_imports.add(candidate)
                    imported = parse_source(candidate.read_text(encoding="utf-8"))
                    self._collect_decls(imported, candidate.parent)

    def check(self, program: ast.Program) -> list[TypeDiagnostic]:
        """Run static type and immutability checks on `program` and return diagnostics."""
        # First pass: collect top-level struct and function signatures (including relative imports)
        self._collect_decls(program, self._base_dir)

        # Second pass: check statements in lexical scopes
        env: dict[str, tuple[str, bool]] = {}
        for stmt in program.statements:
            self._check_stmt(stmt, env, expected_return=None)
        return self.errors

    def _infer(self, node: Any, env: dict[str, tuple[str, bool]]) -> str:
        """Infer the static type of an expression AST node and record any diagnostics."""
        if isinstance(node, ast.Literal):
            if isinstance(node.value, bool):
                return "bool"
            if isinstance(node.value, int):
                return "int"
            if isinstance(node.value, float):
                return "float"
            if isinstance(node.value, str):
                return "str"
            return "any"
        if isinstance(node, ast.Identifier):
            return env[node.name][0] if node.name in env else "any"
        if isinstance(node, ast.StructInitExpr):
            if node.struct_name not in self.structs:
                self.errors.append(TypeDiagnostic(f"Unknown struct '{node.struct_name}'"))
                return "any"
            schema = self.structs[node.struct_name]
            for f_name, f_val in node.fields:
                if f_name not in schema:
                    self.errors.append(TypeDiagnostic(f"Unknown field '{f_name}' on struct '{node.struct_name}'"))
                else:
                    actual = self._infer(f_val, env)
                    exp = schema[f_name]
                    if exp != "any" and actual != "any" and exp != actual:
                        self.errors.append(
                            TypeDiagnostic(f"Field '{node.struct_name}.{f_name}' expects {exp}, got {actual}")
                        )
            return node.struct_name
        if isinstance(node, ast.CallExpr) and isinstance(node.callee, ast.Identifier):
            fn_name = node.callee.name
            if fn_name in self.functions:
                params, ret_type = self.functions[fn_name]
                if len(node.args) != len(params):
                    self.errors.append(
                        TypeDiagnostic(f"Function '{fn_name}' expects {len(params)} argument(s), got {len(node.args)}")
                    )
                for (p_name, p_type), arg in zip(params, node.args):
                    actual = self._infer(arg, env)
                    if p_type and actual != "any" and p_type != actual:
                        self.errors.append(
                            TypeDiagnostic(f"Argument '{p_name}' of '{fn_name}' expects {p_type}, got {actual}")
                        )
                return ret_type or "any"
            for arg in node.args:
                self._infer(arg, env)
            return "any"
        if isinstance(node, ast.BinaryOp):
            lt = self._infer(node.left, env)
            rt = self._infer(node.right, env)
            if node.op in ("==", "!=", "<", "<=", ">", ">=", "and", "or"):
                return "bool"
            if node.op == "+" and ("str" in (lt, rt)):
                return "str"
            if lt == rt:
                return lt
            return "any"
        if isinstance(node, ast.UnaryOp):
            t = self._infer(node.operand, env)
            return "bool" if node.op == "not" else t
        if isinstance(node, ast.ListExpr):
            for it in node.items:
                self._infer(it, env)
            return "list"
        if isinstance(node, ast.MapExpr):
            for k, v in node.entries:
                self._infer(k, env)
                self._infer(v, env)
            return "map"
        if isinstance(node, ast.FieldExpr):
            obj_t = self._infer(node.obj, env)
            if obj_t in self.structs:
                if node.field not in self.structs[obj_t]:
                    self.errors.append(TypeDiagnostic(f"Unknown field '{node.field}' on struct '{obj_t}'"))
                    return "any"
                return self.structs[obj_t][node.field]
            return "any"
        if isinstance(node, ast.MatchExpr):
            self._infer(node.subject, env)
            arm_types: list[str] = []
            for arm in node.arms:
                arm_env = dict(env)
                if arm.pattern_kind in ("ok", "err", "some") and arm.pattern_value != "_":
                    arm_env[arm.pattern_value] = ("any", False)
                if arm.is_block:
                    for s in arm.body:
                        self._check_stmt(s, arm_env, expected_return=None)
                    arm_types.append("any")
                else:
                    arm_types.append(self._infer(arm.body, arm_env))
            non_any = {t for t in arm_types if t != "any"}
            return next(iter(non_any)) if len(non_any) == 1 else "any"
        return "any"

    def _check_stmt(self, stmt: Any, env: dict[str, tuple[str, bool]], expected_return: str | None) -> None:
        """Type-check a single statement node within `env`."""
        if isinstance(stmt, ast.LetStmt):
            inferred = self._infer(stmt.value, env)
            if stmt.type_ann and inferred != "any" and stmt.type_ann != inferred:
                self.errors.append(
                    TypeDiagnostic(f"Variable '{stmt.name}' declared as {stmt.type_ann}, initialized with {inferred}")
                )
            env[stmt.name] = (stmt.type_ann or inferred, stmt.mutable)
        elif isinstance(stmt, ast.AssignStmt):
            val_t = self._infer(stmt.value, env)
            if isinstance(stmt.target, ast.Identifier):
                if stmt.target.name not in env:
                    self.errors.append(TypeDiagnostic(f"Assignment to undeclared variable '{stmt.target.name}'"))
                else:
                    var_t, mutable = env[stmt.target.name]
                    if not mutable:
                        self.errors.append(
                            TypeDiagnostic(f"Cannot reassign immutable variable '{stmt.target.name}' (use 'let mut')")
                        )
                    elif var_t != "any" and val_t != "any" and var_t != val_t:
                        self.errors.append(
                            TypeDiagnostic(f"Cannot assign {val_t} to variable '{stmt.target.name}' of type {var_t}")
                        )
        elif isinstance(stmt, ast.FnDecl):
            fn_env = dict(env)
            for p_name, p_type in stmt.params:
                fn_env[p_name] = (p_type or "any", False)
            for s in stmt.body:
                self._check_stmt(s, fn_env, expected_return=stmt.return_type)
        elif isinstance(stmt, ast.ReturnStmt):
            if stmt.value is not None:
                ret_t = self._infer(stmt.value, env)
                if expected_return and ret_t != "any" and expected_return != ret_t:
                    self.errors.append(TypeDiagnostic(f"Return type mismatch: expected {expected_return}, got {ret_t}"))
        elif isinstance(stmt, ast.IfStmt):
            self._infer(stmt.condition, env)
            for s in stmt.then_branch:
                self._check_stmt(s, dict(env), expected_return)
            for s in stmt.else_branch:
                self._check_stmt(s, dict(env), expected_return)
        elif isinstance(stmt, ast.WhileStmt):
            self._infer(stmt.condition, env)
            for s in stmt.body:
                self._check_stmt(s, dict(env), expected_return)
        elif isinstance(stmt, ast.ForStmt):
            self._infer(stmt.iterable, env)
            loop_env = dict(env)
            loop_env[stmt.var_name] = ("int", False)
            for s in stmt.body:
                self._check_stmt(s, loop_env, expected_return)
        elif isinstance(stmt, ast.ExprStmt):
            self._infer(stmt.expr, env)
        elif isinstance(stmt, ast.ImportStmt):
            pass


def check_source(source: str, *, source_path: Path | str | None = None) -> list[TypeDiagnostic]:
    """Parses and statically type-checks DjongLang source code."""
    base_dir = Path(source_path).resolve().parent if source_path is not None else None
    return TypeChecker(base_dir=base_dir).check(parse_source(source))
