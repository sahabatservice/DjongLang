"""Abstract Syntax Tree (AST) node definitions for DjongLang."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Program:
    """Root AST node containing top-level program statements."""

    statements: list[Any]


@dataclass
class LetStmt:
    """Variable declaration statement (`let` or `let mut`)."""

    name: str
    mutable: bool
    type_ann: str | None
    value: Any


@dataclass
class AssignStmt:
    """Assignment statement updating a variable, index, or field target."""

    target: Any  # Identifier | IndexExpr | FieldExpr
    value: Any


@dataclass
class FnDecl:
    """Function declaration with parameters, optional return type, and body."""

    name: str
    params: list[tuple[str, str | None]]
    return_type: str | None
    body: list[Any]


@dataclass
class StructDecl:
    """Struct type declaration with named, optionally typed fields."""

    name: str
    fields: list[tuple[str, str | None]]


@dataclass
class ReturnStmt:
    """Return statement with an optional return value expression."""

    value: Any | None


@dataclass
class IfStmt:
    """Conditional statement with a condition, then-branch, and optional else-branch."""

    condition: Any
    then_branch: list[Any]
    else_branch: list[Any] = field(default_factory=list)


@dataclass
class WhileStmt:
    """While loop statement with a condition and body."""

    condition: Any
    body: list[Any]


@dataclass
class ForStmt:
    """For-in loop statement iterating over an iterable expression."""

    var_name: str
    iterable: Any
    body: list[Any]


@dataclass
class BreakStmt:
    """Loop break statement."""

    pass


@dataclass
class ContinueStmt:
    """Loop continue statement."""

    pass


@dataclass
class ExprStmt:
    """Statement wrapping a standalone expression."""

    expr: Any


@dataclass
class Literal:
    """Literal value expression (int, float, str, or bool)."""

    value: Any


@dataclass
class Identifier:
    """Variable or symbol reference expression."""

    name: str


@dataclass
class UnaryOp:
    """Unary operator expression (`-` or `not`)."""

    op: str
    operand: Any


@dataclass
class BinaryOp:
    """Binary operator expression combining left and right operands."""

    op: str
    left: Any
    right: Any


@dataclass
class CallExpr:
    """Function or callable invocation expression."""

    callee: Any
    args: list[Any]


@dataclass
class IndexExpr:
    """Subscript indexing expression (`obj[index]`)."""

    obj: Any
    index: Any


@dataclass
class FieldExpr:
    """Struct or map field access expression (`obj.field`)."""

    obj: Any
    field: str


@dataclass
class ListExpr:
    """List literal expression."""

    items: list[Any]


@dataclass
class MapExpr:
    """Map literal expression containing key-value pairs."""

    entries: list[tuple[Any, Any]]


@dataclass
class StructInitExpr:
    """Struct instantiation expression (`StructName { field: value, ... }`)."""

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
