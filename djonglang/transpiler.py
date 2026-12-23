"""Multi-target transpiler converting DjongLang AST to JavaScript (Node.js), Python, or C."""

from __future__ import annotations

import json
from typing import Any

from djonglang import ast_nodes as ast
from djonglang.parser import parse_source


def _expr_js(node: Any) -> str:
    """Transpile a DjongLang expression AST node to a JavaScript expression string."""
    if isinstance(node, ast.Literal):
        return json.dumps(node.value)
    if isinstance(node, ast.Identifier):
        return node.name
    if isinstance(node, ast.ListExpr):
        return "[" + ", ".join(_expr_js(i) for i in node.items) + "]"
    if isinstance(node, ast.MapExpr):
        return "{" + ", ".join(f"[{_expr_js(k)}]: {_expr_js(v)}" for k, v in node.entries) + "}"
    if isinstance(node, ast.StructInitExpr):
        return "{" + ", ".join(f"{k}: {_expr_js(v)}" for k, v in node.fields) + "}"
    if isinstance(node, ast.UnaryOp):
        op = "!" if node.op == "not" else "-"
        return f"({op}{_expr_js(node.operand)})"
    if isinstance(node, ast.BinaryOp):
        op_map = {"and": "&&", "or": "||", "==": "===", "!=": "!=="}
        op = op_map.get(node.op, node.op)
        return f"({_expr_js(node.left)} {op} {_expr_js(node.right)})"
    if isinstance(node, ast.CallExpr):
        callee = _expr_js(node.callee)
        args = ", ".join(_expr_js(a) for a in node.args)
        if callee == "print":
            return f"console.log({args})"
        if callee == "str":
            return f"String({args})"
        if callee == "len":
            return f"({args}).length"
        return f"{callee}({args})"
    if isinstance(node, ast.IndexExpr):
        return f"{_expr_js(node.obj)}[{_expr_js(node.index)}]"
    if isinstance(node, ast.FieldExpr):
        return f"{_expr_js(node.obj)}.{node.field}"
    return "undefined"


def _stmts_js(stmts: list[Any], indent: int = 0) -> list[str]:
    """Transpile a list of DjongLang statements into indented JavaScript lines."""
    pad = "  " * indent
    out: list[str] = []
    for s in stmts:
        if isinstance(s, ast.LetStmt):
            kw = "let" if s.mutable else "const"
            out.append(f"{pad}{kw} {s.name} = {_expr_js(s.value)};")
        elif isinstance(s, ast.AssignStmt):
            out.append(f"{pad}{_expr_js(s.target)} = {_expr_js(s.value)};")
        elif isinstance(s, ast.FnDecl):
            params = ", ".join(p for p, _ in s.params)
            out.append(f"{pad}function {s.name}({params}) {{")
            out.extend(_stmts_js(s.body, indent + 1))
            out.append(f"{pad}}}")
        elif isinstance(s, ast.StructDecl):
            out.append(f"{pad}// struct {s.name}")
        elif isinstance(s, ast.ReturnStmt):
            out.append(f"{pad}return {_expr_js(s.value)};" if s.value is not None else f"{pad}return;")
        elif isinstance(s, ast.IfStmt):
            out.append(f"{pad}if ({_expr_js(s.condition)}) {{")
            out.extend(_stmts_js(s.then_branch, indent + 1))
            if s.else_branch:
                out.append(f"{pad}}} else {{")
                out.extend(_stmts_js(s.else_branch, indent + 1))
            out.append(f"{pad}}}")
        elif isinstance(s, ast.WhileStmt):
            out.append(f"{pad}while ({_expr_js(s.condition)}) {{")
            out.extend(_stmts_js(s.body, indent + 1))
            out.append(f"{pad}}}")
        elif isinstance(s, ast.ForStmt):
            out.append(f"{pad}for (const {s.var_name} of {_expr_js(s.iterable)}) {{")
            out.extend(_stmts_js(s.body, indent + 1))
            out.append(f"{pad}}}")
        elif isinstance(s, ast.BreakStmt):
            out.append(f"{pad}break;")
        elif isinstance(s, ast.ContinueStmt):
            out.append(f"{pad}continue;")
        elif isinstance(s, ast.ExprStmt):
            out.append(f"{pad}{_expr_js(s.expr)};")
    return out


def _expr_py(node: Any) -> str:
    """Transpile a DjongLang expression AST node to a Python expression string."""
    if isinstance(node, ast.Literal):
        return repr(node.value)
    if isinstance(node, ast.Identifier):
        return node.name
    if isinstance(node, ast.ListExpr):
        return "[" + ", ".join(_expr_py(i) for i in node.items) + "]"
    if isinstance(node, ast.MapExpr):
        return "{" + ", ".join(f"{_expr_py(k)}: {_expr_py(v)}" for k, v in node.entries) + "}"
    if isinstance(node, ast.StructInitExpr):
        return "{" + ", ".join(f"{k!r}: {_expr_py(v)}" for k, v in node.fields) + "}"
    if isinstance(node, ast.UnaryOp):
        return f"(not {_expr_py(node.operand)})" if node.op == "not" else f"(-{_expr_py(node.operand)})"
    if isinstance(node, ast.BinaryOp):
        return f"({_expr_py(node.left)} {node.op} {_expr_py(node.right)})"
    if isinstance(node, ast.CallExpr):
        return f"{_expr_py(node.callee)}({', '.join(_expr_py(a) for a in node.args)})"
    if isinstance(node, ast.IndexExpr):
        return f"{_expr_py(node.obj)}[{_expr_py(node.index)}]"
    if isinstance(node, ast.FieldExpr):
        return f"{_expr_py(node.obj)}[{node.field!r}]"
    return "None"


def _stmts_py(stmts: list[Any], indent: int = 0) -> list[str]:
    """Transpile a list of DjongLang statements into indented Python lines."""
    pad = "    " * indent
    out: list[str] = []
    if not stmts:
        return [f"{pad}pass"]
    for s in stmts:
        if isinstance(s, ast.LetStmt):
            out.append(f"{pad}{s.name} = {_expr_py(s.value)}")
        elif isinstance(s, ast.AssignStmt):
            out.append(f"{pad}{_expr_py(s.target)} = {_expr_py(s.value)}")
        elif isinstance(s, ast.FnDecl):
            params = ", ".join(p for p, _ in s.params)
            out.append(f"{pad}def {s.name}({params}):")
            out.extend(_stmts_py(s.body, indent + 1))
        elif isinstance(s, ast.StructDecl):
            out.append(f"{pad}# struct {s.name}")
        elif isinstance(s, ast.ReturnStmt):
            out.append(f"{pad}return {_expr_py(s.value)}" if s.value is not None else f"{pad}return None")
        elif isinstance(s, ast.IfStmt):
            out.append(f"{pad}if {_expr_py(s.condition)}:")
            out.extend(_stmts_py(s.then_branch, indent + 1))
            if s.else_branch:
                out.append(f"{pad}else:")
                out.extend(_stmts_py(s.else_branch, indent + 1))
        elif isinstance(s, ast.WhileStmt):
            out.append(f"{pad}while {_expr_py(s.condition)}:")
            out.extend(_stmts_py(s.body, indent + 1))
        elif isinstance(s, ast.ForStmt):
            out.append(f"{pad}for {s.var_name} in {_expr_py(s.iterable)}:")
            out.extend(_stmts_py(s.body, indent + 1))
        elif isinstance(s, ast.BreakStmt):
            out.append(f"{pad}break")
        elif isinstance(s, ast.ContinueStmt):
            out.append(f"{pad}continue")
        elif isinstance(s, ast.ExprStmt):
            out.append(f"{pad}{_expr_py(s.expr)}")
    return out


def _c_type(ann: str | None) -> str:
    """Map a DjongLang type annotation to its corresponding C11 type."""
    return {"int": "long long", "float": "double", "bool": "bool", "str": "const char*"}.get(ann or "", "long long")


def _escape_c_string(value: str) -> str:
    """Safely escapes a string as an ISO C11 double-quoted string literal."""
    out: list[str] = ['"']
    for ch in value:
        code = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\x00":
            out.append("\\000")
        elif ch == "?":
            # Prevent C trigraph sequences such as ??= or ??/
            out.append("\\?")
        elif code < 0x20 or code == 0x7F:
            out.append(f"\\{code:03o}")
        elif code > 0x7F:
            for b in ch.encode("utf-8"):
                out.append(f"\\{b:03o}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _expr_c(node: Any) -> str:
    """Transpile a DjongLang expression AST node to a C11 expression string."""
    if isinstance(node, ast.Literal):
        if isinstance(node.value, bool):
            return "true" if node.value else "false"
        if isinstance(node.value, str):
            return _escape_c_string(node.value)
        return str(node.value)
    if isinstance(node, ast.Identifier):
        return node.name
    if isinstance(node, ast.UnaryOp):
        return f"(!{_expr_c(node.operand)})" if node.op == "not" else f"(-{_expr_c(node.operand)})"
    if isinstance(node, ast.BinaryOp):
        op_map = {"and": "&&", "or": "||"}
        return f"({_expr_c(node.left)} {op_map.get(node.op, node.op)} {_expr_c(node.right)})"
    if isinstance(node, ast.CallExpr):
        callee = _expr_c(node.callee)
        args = ", ".join(_expr_c(a) for a in node.args)
        if callee == "print" and len(node.args) == 1:
            arg = node.args[0]
            if isinstance(arg, ast.Literal) and isinstance(arg.value, str):
                return f'printf("%s\\n", {_expr_c(arg)})'
            return f'printf("%lld\\n", (long long)({_expr_c(arg)}))'
        return f"{callee}({args})"
    if isinstance(node, ast.FieldExpr):
        return f"{_expr_c(node.obj)}.{node.field}"
    return "0"


def _stmts_c(stmts: list[Any], indent: int = 1) -> list[str]:
    """Transpile a list of DjongLang statements into indented C11 lines."""
    pad = "    " * indent
    out: list[str] = []
    for s in stmts:
        if isinstance(s, ast.LetStmt):
            ctype = _c_type(s.type_ann)
            if not s.type_ann and isinstance(s.value, ast.Literal) and isinstance(s.value.value, str):
                ctype = "const char*"
            qual = "" if s.mutable or ctype.startswith("const ") else "const "
            out.append(f"{pad}{qual}{ctype} {s.name} = {_expr_c(s.value)};")
        elif isinstance(s, ast.AssignStmt):
            out.append(f"{pad}{_expr_c(s.target)} = {_expr_c(s.value)};")
        elif isinstance(s, ast.ReturnStmt):
            out.append(f"{pad}return {_expr_c(s.value)};" if s.value is not None else f"{pad}return;")
        elif isinstance(s, ast.IfStmt):
            out.append(f"{pad}if ({_expr_c(s.condition)}) {{")
            out.extend(_stmts_c(s.then_branch, indent + 1))
            if s.else_branch:
                out.append(f"{pad}}} else {{")
                out.extend(_stmts_c(s.else_branch, indent + 1))
            out.append(f"{pad}}}")
        elif isinstance(s, ast.WhileStmt):
            out.append(f"{pad}while ({_expr_c(s.condition)}) {{")
            out.extend(_stmts_c(s.body, indent + 1))
            out.append(f"{pad}}}")
        elif isinstance(s, ast.ForStmt):
            # Support `for i in range(a, b)` in C11
            if isinstance(s.iterable, ast.CallExpr) and isinstance(s.iterable.callee, ast.Identifier) and s.iterable.callee.name == "range":
                a_expr = _expr_c(s.iterable.args[0]) if len(s.iterable.args) == 2 else "0"
                b_expr = _expr_c(s.iterable.args[1]) if len(s.iterable.args) == 2 else _expr_c(s.iterable.args[0])
                out.append(f"{pad}for (long long {s.var_name} = {a_expr}; {s.var_name} < {b_expr}; {s.var_name}++) {{")
                out.extend(_stmts_c(s.body, indent + 1))
                out.append(f"{pad}}}")
        elif isinstance(s, ast.BreakStmt):
            out.append(f"{pad}break;")
        elif isinstance(s, ast.ContinueStmt):
            out.append(f"{pad}continue;")
        elif isinstance(s, ast.ExprStmt):
            out.append(f"{pad}{_expr_c(s.expr)};")
    return out


def transpile(source: str, target: str = "js") -> str:
    """Transpiles DjongLang source code to `js` (Node.js), `py` (Python 3), or `c` (ISO C11)."""
    program = parse_source(source)
    t = target.lower()
    has_main = any(isinstance(s, ast.FnDecl) and s.name == "main" for s in program.statements)

    if t == "c":
        lines = [
            "/* Generated by DjongLang transpiler (target: C11) */",
            "#include <stdio.h>",
            "#include <stdbool.h>",
            "",
        ]
        for s in program.statements:
            if isinstance(s, ast.StructDecl):
                lines.append(f"typedef struct {{")
                for f_name, f_type in s.fields:
                    lines.append(f"    {_c_type(f_type)} {f_name};")
                lines.append(f"}} {s.name};\n")
            elif isinstance(s, ast.FnDecl):
                ret = "int" if s.name == "main" else (_c_type(s.return_type) if s.return_type else "void")
                params = ", ".join(f"{_c_type(pt)} {pn}" for pn, pt in s.params) or "void"
                lines.append(f"{ret} {s.name}({params}) {{")
                lines.extend(_stmts_c(s.body, 1))
                if s.name == "main":
                    lines.append("    return 0;")
                lines.append("}\n")
        return "\n".join(lines) + "\n"

    if t == "js":
        runtime = [
            "// Generated by DjongLang transpiler (target: js)",
            "const Ok = (value) => ({ ok: true, value });",
            "const Err = (value) => ({ ok: false, value });",
            "const Some = (value) => ({ some: true, value });",
            "const None = { some: false, value: null };",
            "const is_ok = (r) => Boolean(r && r.ok === true);",
            "const is_err = (r) => Boolean(r && r.ok === false);",
            "const unwrap_or = (b, fb) => (b && (b.ok || b.some) ? b.value : fb);",
            "const range = (a, b) => Array.from({ length: b === undefined ? a : b - a }, (_, i) => (b === undefined ? i : a + i));",
            "",
        ]
        body = _stmts_js(program.statements)
        if has_main:
            body.append("main();")
        return "\n".join(runtime + body) + "\n"

    if t == "py":
        runtime = [
            "# Generated by DjongLang transpiler (target: py)",
            "Ok = lambda v: {'ok': True, 'value': v}",
            "Err = lambda e: {'ok': False, 'value': e}",
            "Some = lambda v: {'some': True, 'value': v}",
            "None_ = {'some': False, 'value': None}",
            "is_ok = lambda r: isinstance(r, dict) and r.get('ok') is True",
            "unwrap_or = lambda b, fb: b['value'] if isinstance(b, dict) and (b.get('ok') or b.get('some')) else fb",
            "",
        ]
        body = _stmts_py(program.statements)
        if has_main:
            body.append('if __name__ == "__main__":\n    main()')
        return "\n".join(runtime + body) + "\n"

    raise ValueError(f"Unsupported transpile target: {target!r}. Use 'js', 'py', or 'c'.")
