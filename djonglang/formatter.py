"""Canonical AST-based code formatter for DjongLang (.djong) source files."""

from __future__ import annotations

import json
from typing import Any

from djonglang import ast_nodes as ast
from djonglang.parser import parse_source

INDENT = "    "

_PRECEDENCE: dict[str, int] = {
    "or": 1,
    "and": 2,
    "==": 3,
    "!=": 3,
    "<": 4,
    "<=": 4,
    ">": 4,
    ">=": 4,
    "+": 5,
    "-": 5,
    "*": 6,
    "/": 6,
    "%": 6,
}

_RIGHT_PAREN_SAME_PREC = {"-", "/", "%"}


def _format_literal(value: Any) -> str:
    """Formats a literal value into canonical DjongLang syntax."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return json.dumps(value)
    return str(value)


def _format_pattern(arm: ast.MatchArm) -> str:
    """Formats a single match arm pattern."""
    kind = arm.pattern_kind
    if kind == "wildcard":
        return "_"
    if kind == "none":
        return "None"
    if kind == "ok":
        return f"Ok({arm.pattern_value})"
    if kind == "err":
        return f"Err({arm.pattern_value})"
    if kind == "some":
        return f"Some({arm.pattern_value})"
    if kind == "literal":
        return _format_literal(arm.pattern_value)
    return "_"


def _format_expr(node: Any, level: int = 0) -> str:
    """Formats an expression AST node with canonical operator spacing."""
    if isinstance(node, ast.Literal):
        return _format_literal(node.value)
    if isinstance(node, ast.Identifier):
        return node.name
    if isinstance(node, ast.UnaryOp):
        operand = _format_expr(node.operand, level)
        if isinstance(node.operand, ast.BinaryOp):
            operand = f"({operand})"
        if node.op == "not":
            return f"not {operand}"
        return f"-{operand}"
    if isinstance(node, ast.BinaryOp):
        prec = _PRECEDENCE.get(node.op, 0)
        left_str = _format_expr(node.left, level)
        if isinstance(node.left, ast.BinaryOp) and _PRECEDENCE.get(node.left.op, 0) < prec:
            left_str = f"({left_str})"
        right_str = _format_expr(node.right, level)
        if isinstance(node.right, ast.BinaryOp):
            r_prec = _PRECEDENCE.get(node.right.op, 0)
            if r_prec < prec or (r_prec == prec and node.op in _RIGHT_PAREN_SAME_PREC):
                right_str = f"({right_str})"
        return f"{left_str} {node.op} {right_str}"
    if isinstance(node, ast.CallExpr):
        callee = _format_expr(node.callee, level)
        args = ", ".join(_format_expr(a, level) for a in node.args)
        return f"{callee}({args})"
    if isinstance(node, ast.IndexExpr):
        return f"{_format_expr(node.obj, level)}[{_format_expr(node.index, level)}]"
    if isinstance(node, ast.FieldExpr):
        return f"{_format_expr(node.obj, level)}.{node.field}"
    if isinstance(node, ast.ListExpr):
        items = ", ".join(_format_expr(i, level) for i in node.items)
        return f"[{items}]"
    if isinstance(node, ast.MapExpr):
        if not node.entries:
            return "{}"
        entries = ", ".join(f"{_format_expr(k, level)}: {_format_expr(v, level)}" for k, v in node.entries)
        return f"{{ {entries} }}"
    if isinstance(node, ast.StructInitExpr):
        if not node.fields:
            return f"{node.struct_name} {{}}"
        fields = ", ".join(f"{k}: {_format_expr(v, level)}" for k, v in node.fields)
        return f"{node.struct_name} {{ {fields} }}"
    if isinstance(node, ast.MatchExpr):
        return _format_match(node, level)
    raise ValueError(f"Unsupported expression node in formatter: {node!r}")


def _format_match(node: ast.MatchExpr, level: int) -> str:
    """Formats a `match` expression with 4-space indented arms."""
    pad = INDENT * level
    arm_pad = INDENT * (level + 1)
    lines = [f"match {_format_expr(node.subject, level)} {{"]
    for arm in node.arms:
        pat = _format_pattern(arm)
        if arm.is_block:
            lines.append(f"{arm_pad}{pat} => {{")
            lines.extend(_format_stmts(arm.body, level + 2))
            lines.append(f"{arm_pad}}},")
        else:
            body_str = _format_expr(arm.body, level + 1)
            lines.append(f"{arm_pad}{pat} => {body_str},")
    lines.append(f"{pad}}}")
    return "\n".join(lines)


def _format_if(stmt: ast.IfStmt, level: int, *, is_elif: bool = False) -> list[str]:
    """Formats an `if` / `else if` / `else` chain."""
    pad = INDENT * level
    prefix = f"{pad}}} else if " if is_elif else f"{pad}if "
    lines = [f"{prefix}{_format_expr(stmt.condition, level)} {{"]
    lines.extend(_format_stmts(stmt.then_branch, level + 1))
    if stmt.else_branch:
        if len(stmt.else_branch) == 1 and isinstance(stmt.else_branch[0], ast.IfStmt):
            lines.extend(_format_if(stmt.else_branch[0], level, is_elif=True))
            return lines
        lines.append(f"{pad}}} else {{")
        lines.extend(_format_stmts(stmt.else_branch, level + 1))
    lines.append(f"{pad}}}")
    return lines


def _format_stmts(stmts: list[Any], level: int) -> list[str]:
    """Formats a list of statements at the given indentation level."""
    pad = INDENT * level
    lines: list[str] = []
    for idx, stmt in enumerate(stmts):
        if level == 0 and idx > 0:
            prev = stmts[idx - 1]
            # Add a blank line between top-level declarations or after imports
            if isinstance(stmt, (ast.FnDecl, ast.StructDecl)) or isinstance(prev, (ast.FnDecl, ast.StructDecl)):
                lines.append("")
            elif isinstance(prev, ast.ImportStmt) and not isinstance(stmt, ast.ImportStmt):
                lines.append("")

        if isinstance(stmt, ast.ImportStmt):
            lines.append(f"{pad}import {json.dumps(stmt.path)}")
        elif isinstance(stmt, ast.LetStmt):
            mut = "mut " if stmt.mutable else ""
            ann = f": {stmt.type_ann}" if stmt.type_ann else ""
            lines.append(f"{pad}let {mut}{stmt.name}{ann} = {_format_expr(stmt.value, level)}")
        elif isinstance(stmt, ast.AssignStmt):
            lines.append(f"{pad}{_format_expr(stmt.target, level)} = {_format_expr(stmt.value, level)}")
        elif isinstance(stmt, ast.FnDecl):
            params = ", ".join(f"{n}: {t}" if t else n for n, t in stmt.params)
            ret = f" -> {stmt.return_type}" if stmt.return_type else ""
            lines.append(f"{pad}fn {stmt.name}({params}){ret} {{")
            lines.extend(_format_stmts(stmt.body, level + 1))
            lines.append(f"{pad}}}")
        elif isinstance(stmt, ast.StructDecl):
            if not stmt.fields:
                lines.append(f"{pad}struct {stmt.name} {{}}")
            else:
                lines.append(f"{pad}struct {stmt.name} {{")
                field_pad = INDENT * (level + 1)
                for f_name, f_type in stmt.fields:
                    ann = f": {f_type}" if f_type else ""
                    lines.append(f"{field_pad}{f_name}{ann},")
                lines.append(f"{pad}}}")
        elif isinstance(stmt, ast.ReturnStmt):
            if stmt.value is None:
                lines.append(f"{pad}return")
            else:
                lines.append(f"{pad}return {_format_expr(stmt.value, level)}")
        elif isinstance(stmt, ast.IfStmt):
            lines.extend(_format_if(stmt, level))
        elif isinstance(stmt, ast.WhileStmt):
            lines.append(f"{pad}while {_format_expr(stmt.condition, level)} {{")
            lines.extend(_format_stmts(stmt.body, level + 1))
            lines.append(f"{pad}}}")
        elif isinstance(stmt, ast.ForStmt):
            lines.append(f"{pad}for {stmt.var_name} in {_format_expr(stmt.iterable, level)} {{")
            lines.extend(_format_stmts(stmt.body, level + 1))
            lines.append(f"{pad}}}")
        elif isinstance(stmt, ast.BreakStmt):
            lines.append(f"{pad}break")
        elif isinstance(stmt, ast.ContinueStmt):
            lines.append(f"{pad}continue")
        elif isinstance(stmt, ast.ExprStmt):
            lines.append(f"{pad}{_format_expr(stmt.expr, level)}")
        else:
            raise ValueError(f"Unsupported statement node in formatter: {stmt!r}")
    return lines


def format_source(source: str) -> str:
    """Parses DjongLang source and returns canonically formatted source text."""
    program = parse_source(source)
    lines = _format_stmts(program.statements, level=0)
    if not lines:
        return ""
    return "\n".join(lines) + "\n"
