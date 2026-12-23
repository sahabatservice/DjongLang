"""Abstract Syntax Tree (AST) node definitions for DjongLang."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Program:
    statements: list[Any]


@dataclass
class LetStmt:
    name: str
    mutable: bool
    type_ann: str | None
    value: Any


@dataclass
class AssignStmt:
    target: Any  # Identifier | IndexExpr | FieldExpr
    value: Any


@dataclass
class FnDecl:
    name: str
    params: list[tuple[str, str | None]]
    return_type: str | None
    body: list[Any]


@dataclass
class StructDecl:
    name: str
    fields: list[tuple[str, str | None]]


@dataclass
class ReturnStmt:
    value: Any | None


@dataclass
class IfStmt:
    condition: Any
    then_branch: list[Any]
    else_branch: list[Any] = field(default_factory=list)


@dataclass
class WhileStmt:
    condition: Any
    body: list[Any]


@dataclass
class ForStmt:
    var_name: str
    iterable: Any
    body: list[Any]


@dataclass
class BreakStmt:
    pass


@dataclass
class ContinueStmt:
    pass


@dataclass
class ExprStmt:
    expr: Any


@dataclass
class Literal:
    value: Any


@dataclass
class Identifier:
    name: str


@dataclass
class UnaryOp:
    op: str
    operand: Any


@dataclass
class BinaryOp:
    op: str
    left: Any
    right: Any


@dataclass
class CallExpr:
    callee: Any
    args: list[Any]


@dataclass
class IndexExpr:
    obj: Any
    index: Any


@dataclass
class FieldExpr:
    obj: Any
    field: str


@dataclass
class ListExpr:
    items: list[Any]


@dataclass
class MapExpr:
    entries: list[tuple[Any, Any]]


@dataclass
class StructInitExpr:
    struct_name: str
    fields: list[tuple[str, Any]]


@dataclass
class ImportStmt:
    """Module import statement: `import "relative.djong"`."""

    path: str


@dataclass
class MatchArm:
    """Single arm inside a `match` expression."""

    pattern_kind: str  # "ok" | "err" | "some" | "none" | "literal" | "wildcard"
    pattern_value: Any
    body: Any  # expression AST node or list[Any] when is_block is True
    is_block: bool = False


@dataclass
class MatchExpr:
    """Rust-style `match` expression/statement."""

    subject: Any
    arms: list[MatchArm]
