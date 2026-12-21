"""Multi-target transpiler converting DjongLang AST to JavaScript (Node.js), Python, or C."""

from __future__ import annotations

import json
from typing import Any

from djonglang import ast_nodes as ast
from djonglang.parser import parse_source


def _expr_js(node: Any) -> str:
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


def transpile(source: str, target: str = "js") -> str:
    """Transpiles DjongLang source code to `js` (Node.js) or `py` (Python 3)."""
    program = parse_source(source)
    t = target.lower()
    has_main = any(isinstance(s, ast.FnDecl) and s.name == "main" for s in program.statements)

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

    raise ValueError(f"Unsupported transpile target: {target!r}. Use 'js' or 'py'.")
