"""Recursive-descent parser converting DjongLang tokens into an AST."""

from __future__ import annotations

from typing import Any

from djonglang import ast_nodes as ast
from djonglang.lexer import Token, tokenize


class ParseError(SyntaxError):
    """Raised when the token stream does not match DjongLang grammar."""


class Parser:
    """Zero-dependency recursive-descent parser for `.djong` source."""

    def __init__(self, tokens: list[Token]) -> None:
        """Initialize the parser with a token stream starting at index 0."""
        self.tokens = tokens
        self.pos = 0

    def _peek(self, offset: int = 0) -> Token:
        """Return the token at `pos + offset`, clamped to the last token."""
        idx = min(self.pos + offset, len(self.tokens) - 1)
        return self.tokens[idx]

    def _advance(self) -> Token:
        """Consume and return the current token."""
        tok = self._peek()
        self.pos += 1
        return tok

    def _match(self, *kinds: str) -> Token | None:
        """Consume and return the current token if its kind matches any of `kinds`."""
        if self._peek().kind in kinds:
            return self._advance()
        return None

    def _expect(self, kind: str) -> Token:
        """Consume a token of the required `kind` or raise `ParseError`."""
        tok = self._peek()
        if tok.kind != kind:
            raise ParseError(f"Expected {kind}, got {tok.kind} ({tok.value!r}) at line {tok.line}, col {tok.col}")
        return self._advance()

    def _skip_semis(self) -> None:
        """Skip any consecutive semicolon tokens."""
        while self._match("SEMI"):
            pass

    def parse(self) -> ast.Program:
        """Parse the full token stream into a `Program` AST node."""
        stmts: list[Any] = []
        self._skip_semis()
        while self._peek().kind != "EOF":
            stmts.append(self._stmt())
            self._skip_semis()
        return ast.Program(stmts)

    def _block(self) -> list[Any]:
        """Parse a brace-delimited block of statements."""
        self._expect("LBRACE")
        stmts: list[Any] = []
        self._skip_semis()
        while self._peek().kind not in ("RBRACE", "EOF"):
            stmts.append(self._stmt())
            self._skip_semis()
        self._expect("RBRACE")
        return stmts

    def _stmt(self) -> Any:
        """Parse a single statement or expression statement."""
        kind = self._peek().kind
        if kind == "IMPORT":
            return self._import_stmt()
        if kind == "LET":
            return self._let_stmt()
        if kind == "FN":
            return self._fn_decl()
        if kind == "STRUCT":
            return self._struct_decl()
        if kind == "RETURN":
            return self._return_stmt()
        if kind == "IF":
            return self._if_stmt()
        if kind == "WHILE":
            return self._while_stmt()
        if kind == "FOR":
            return self._for_stmt()
        if kind == "BREAK":
            self._advance()
            return ast.BreakStmt()
        if kind == "CONTINUE":
            self._advance()
            return ast.ContinueStmt()

        expr = self._expr()
        if self._match("ASSIGN"):
            val = self._expr()
            return ast.AssignStmt(expr, val)
        return ast.ExprStmt(expr)

    def _import_stmt(self) -> ast.ImportStmt:
        """Parse an `import "path"` statement."""
        self._expect("IMPORT")
        path = self._expect("STRING").value
        return ast.ImportStmt(path=path)

    def _let_stmt(self) -> ast.LetStmt:
        """Parse a `let` or `let mut` variable binding statement."""
        self._expect("LET")
        mutable = self._match("MUT") is not None
        name = self._expect("IDENT").value
        type_ann = None
        if self._match("COLON"):
            type_ann = self._expect("IDENT").value
        self._expect("ASSIGN")
        value = self._expr()
        return ast.LetStmt(name=name, mutable=mutable, type_ann=type_ann, value=value)

    def _fn_decl(self) -> ast.FnDecl:
        """Parse a function declaration (`fn name(...) -> Type { ... }`)."""
        self._expect("FN")
        name = self._expect("IDENT").value
        self._expect("LPAREN")
        params: list[tuple[str, str | None]] = []
        if self._peek().kind != "RPAREN":
            while True:
                p_name = self._expect("IDENT").value
                p_type = None
                if self._match("COLON"):
                    p_type = self._expect("IDENT").value
                params.append((p_name, p_type))
                if not self._match("COMMA"):
                    break
        self._expect("RPAREN")
        ret_type = None
        if self._match("ARROW"):
            ret_type = self._expect("IDENT").value
        body = self._block()
        return ast.FnDecl(name=name, params=params, return_type=ret_type, body=body)

    def _struct_decl(self) -> ast.StructDecl:
        """Parse a `struct` type declaration and its field definitions."""
        self._expect("STRUCT")
        name = self._expect("IDENT").value
        self._expect("LBRACE")
        fields: list[tuple[str, str | None]] = []
        while self._peek().kind not in ("RBRACE", "EOF"):
            f_name = self._expect("IDENT").value
            f_type = None
            if self._match("COLON"):
                f_type = self._expect("IDENT").value
            fields.append((f_name, f_type))
            self._match("COMMA")
            self._match("SEMI")
        self._expect("RBRACE")
        return ast.StructDecl(name=name, fields=fields)

    def _return_stmt(self) -> ast.ReturnStmt:
        """Parse a `return` statement with an optional expression."""
        self._expect("RETURN")
        if self._peek().kind in ("RBRACE", "SEMI", "EOF"):
            return ast.ReturnStmt(None)
        return ast.ReturnStmt(self._expr())

    def _if_stmt(self) -> ast.IfStmt:
        """Parse an `if` statement with optional `else` or `else if` branches."""
        self._expect("IF")
        cond = self._expr()
        then_branch = self._block()
        else_branch: list[Any] = []
        if self._match("ELSE"):
            if self._peek().kind == "IF":
                else_branch = [self._if_stmt()]
            else:
                else_branch = self._block()
        return ast.IfStmt(cond, then_branch, else_branch)

    def _while_stmt(self) -> ast.WhileStmt:
        """Parse a `while` loop statement."""
        self._expect("WHILE")
        cond = self._expr()
        body = self._block()
        return ast.WhileStmt(cond, body)

    def _for_stmt(self) -> ast.ForStmt:
        """Parse a `for var in iterable` loop statement."""
        self._expect("FOR")
        var_name = self._expect("IDENT").value
        self._expect("IN")
        iterable = self._expr()
        body = self._block()
        return ast.ForStmt(var_name, iterable, body)

    # --- Expressions (precedence climbing) ---
    def _expr(self) -> Any:
        """Parse a top-level expression."""
        return self._or_expr()

    def _or_expr(self) -> Any:
        """Parse logical `or` expressions."""
        left = self._and_expr()
        while self._match("OR"):
            left = ast.BinaryOp("or", left, self._and_expr())
        return left

    def _and_expr(self) -> Any:
        """Parse logical `and` expressions."""
        left = self._equality()
        while self._match("AND"):
            left = ast.BinaryOp("and", left, self._equality())
        return left

    def _equality(self) -> Any:
        """Parse equality (`==`, `!=`) expressions."""
        left = self._comparison()
        while tok := self._match("EQ", "NEQ"):
            left = ast.BinaryOp(tok.value, left, self._comparison())
        return left

    def _comparison(self) -> Any:
        """Parse relational comparison (`<`, `<=`, `>`, `>=`) expressions."""
        left = self._term()
        while tok := self._match("LT", "LTE", "GT", "GTE"):
            left = ast.BinaryOp(tok.value, left, self._term())
        return left

    def _term(self) -> Any:
        """Parse additive (`+`, `-`) expressions."""
        left = self._factor()
        while tok := self._match("PLUS", "MINUS"):
            left = ast.BinaryOp(tok.value, left, self._factor())
        return left

    def _factor(self) -> Any:
        """Parse multiplicative (`*`, `/`, `%`) expressions."""
        left = self._unary()
        while tok := self._match("STAR", "SLASH", "PERCENT"):
            left = ast.BinaryOp(tok.value, left, self._unary())
        return left

    def _unary(self) -> Any:
        """Parse unary prefix (`-`, `not`) expressions."""
        if tok := self._match("MINUS", "NOT"):
            return ast.UnaryOp("not" if tok.kind == "NOT" else "-", self._unary())
        return self._postfix()

    def _postfix(self) -> Any:
        """Parse postfix call, indexing, and field-access expressions."""
        expr = self._primary()
        while True:
            if self._match("LPAREN"):
                args: list[Any] = []
                if self._peek().kind != "RPAREN":
                    while True:
                        args.append(self._expr())
                        if not self._match("COMMA"):
                            break
                self._expect("RPAREN")
                expr = ast.CallExpr(expr, args)
            elif self._match("LBRACKET"):
                idx = self._expr()
                self._expect("RBRACKET")
                expr = ast.IndexExpr(expr, idx)
            elif self._match("DOT"):
                field_name = self._expect("IDENT").value
                expr = ast.FieldExpr(expr, field_name)
            else:
                break
        return expr

    def _primary(self) -> Any:
        """Parse a primary expression such as a literal, identifier, collection, or match."""
        tok = self._peek()
        if tok.kind == "MATCH":
            return self._match_expr()
        if tok.kind == "INT":
            self._advance()
            return ast.Literal(int(tok.value))
        if tok.kind == "FLOAT":
            self._advance()
            return ast.Literal(float(tok.value))
        if tok.kind == "STRING":
            self._advance()
            return ast.Literal(tok.value)
        if tok.kind == "TRUE":
            self._advance()
            return ast.Literal(True)
        if tok.kind == "FALSE":
            self._advance()
            return ast.Literal(False)
        if tok.kind == "LPAREN":
            self._advance()
            inner = self._expr()
            self._expect("RPAREN")
            return inner
        if tok.kind == "LBRACKET":
            self._advance()
            items: list[Any] = []
            if self._peek().kind != "RBRACKET":
                while True:
                    items.append(self._expr())
                    if not self._match("COMMA"):
                        break
            self._expect("RBRACKET")
            return ast.ListExpr(items)
        if tok.kind == "LBRACE":
            self._advance()
            entries: list[tuple[Any, Any]] = []
            if self._peek().kind != "RBRACE":
                while True:
                    key = self._expr()
                    self._expect("COLON")
                    val = self._expr()
                    entries.append((key, val))
                    if not self._match("COMMA"):
                        break
            self._expect("RBRACE")
            return ast.MapExpr(entries)
        if tok.kind == "IDENT":
            name = self._advance().value
            # Struct literal: Ship { name: "Pinisi", speed: 12 }
            if self._peek().kind == "LBRACE" and name[0].isupper() and self._peek(1).kind == "IDENT" and self._peek(2).kind == "COLON":
                self._advance()  # {
                fields: list[tuple[str, Any]] = []
                while self._peek().kind not in ("RBRACE", "EOF"):
                    f_name = self._expect("IDENT").value
                    self._expect("COLON")
                    f_val = self._expr()
                    fields.append((f_name, f_val))
                    self._match("COMMA")
                self._expect("RBRACE")
                return ast.StructInitExpr(name, fields)
            return ast.Identifier(name)

        raise ParseError(f"Unexpected token {tok.kind} ({tok.value!r}) at line {tok.line}, col {tok.col}")

    def _match_expr(self) -> ast.MatchExpr:
        """Parses a Rust-style `match subject { pattern => body, ... }` expression."""
        self._expect("MATCH")
        subject = self._expr()
        self._expect("LBRACE")
        arms: list[ast.MatchArm] = []
        self._skip_semis()
        while self._peek().kind not in ("RBRACE", "EOF"):
            pattern_kind, pattern_value = self._match_pattern()
            self._expect("FAT_ARROW")
            if self._peek().kind == "LBRACE":
                body: Any = self._block()
                is_block = True
            else:
                body = self._expr()
                is_block = False
            arms.append(
                ast.MatchArm(
                    pattern_kind=pattern_kind,
                    pattern_value=pattern_value,
                    body=body,
                    is_block=is_block,
                )
            )
            self._match("COMMA")
            self._skip_semis()
        self._expect("RBRACE")
        return ast.MatchExpr(subject=subject, arms=arms)

    def _match_pattern(self) -> tuple[str, Any]:
        """Parses a single match arm pattern: Ok(id), Err(id), Some(id), None, literal, or `_`."""
        tok = self._peek()
        if tok.kind == "IDENT":
            if tok.value == "_":
                self._advance()
                return ("wildcard", None)
            if tok.value == "None":
                self._advance()
                return ("none", None)
            if tok.value in ("Ok", "Err", "Some") and self._peek(1).kind == "LPAREN":
                tag = self._advance().value.lower()
                self._expect("LPAREN")
                binding = self._expect("IDENT").value
                self._expect("RPAREN")
                return (tag, binding)
            raise ParseError(
                f"Unsupported match pattern {tok.value!r} at line {tok.line}, col {tok.col}"
            )
        if tok.kind == "INT":
            self._advance()
            return ("literal", int(tok.value))
        if tok.kind == "FLOAT":
            self._advance()
            return ("literal", float(tok.value))
        if tok.kind == "MINUS" and self._peek(1).kind in ("INT", "FLOAT"):
            self._advance()
            num_tok = self._advance()
            val: int | float = float(num_tok.value) if num_tok.kind == "FLOAT" else int(num_tok.value)
            return ("literal", -val)
        if tok.kind == "STRING":
            self._advance()
            return ("literal", tok.value)
        if tok.kind == "TRUE":
            self._advance()
            return ("literal", True)
        if tok.kind == "FALSE":
            self._advance()
            return ("literal", False)
        raise ParseError(
            f"Unexpected token in match pattern: {tok.kind} ({tok.value!r}) at line {tok.line}, col {tok.col}"
        )


def parse_source(source: str) -> ast.Program:
    """Tokenizes and parses a DjongLang source string into an AST."""
    return Parser(tokenize(source)).parse()
