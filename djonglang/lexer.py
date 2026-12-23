"""Tokenizer (Lexer) for DjongLang (.djong) source files."""

from __future__ import annotations

from dataclasses import dataclass

KEYWORDS = {
    "let": "LET",
    "mut": "MUT",
    "fn": "FN",
    "struct": "STRUCT",
    "return": "RETURN",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "for": "FOR",
    "in": "IN",
    "break": "BREAK",
    "continue": "CONTINUE",
    "true": "TRUE",
    "false": "FALSE",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
    "match": "MATCH",
    "import": "IMPORT",
}

TWO_CHAR = {
    "==": "EQ",
    "!=": "NEQ",
    "<=": "LTE",
    ">=": "GTE",
    "->": "ARROW",
    "=>": "FAT_ARROW",
    "&&": "AND",
    "||": "OR",
}

ONE_CHAR = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "%": "PERCENT",
    "=": "ASSIGN",
    "<": "LT",
    ">": "GT",
    "!": "NOT",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
    "[": "LBRACKET",
    "]": "RBRACKET",
    ",": "COMMA",
    ":": "COLON",
    ";": "SEMI",
    ".": "DOT",
}


class LexerError(SyntaxError):
    """Raised when the lexer encounters invalid syntax."""


@dataclass(frozen=True)
class Token:
    """Single lexical token with 1-based line and column metadata."""

    kind: str
    value: str
    line: int
    col: int


def tokenize(source: str) -> list[Token]:
    """Converts DjongLang source text into a list of tokens ending with EOF."""
    tokens: list[Token] = []
    i = 0
    n = len(source)
    line = 1
    col = 1

    while i < n:
        ch = source[i]

        # Skip whitespace
        if ch in " \t\r":
            i += 1
            col += 1
            continue
        if ch == "\n":
            i += 1
            line += 1
            col = 1
            continue

        # Line comment: // ...
        if ch == "/" and i + 1 < n and source[i + 1] == "/":
            while i < n and source[i] != "\n":
                i += 1
            continue

        # Block comment: /* ... */
        if ch == "/" and i + 1 < n and source[i + 1] == "*":
            i += 2
            col += 2
            while i + 1 < n and not (source[i] == "*" and source[i + 1] == "/"):
                if source[i] == "\n":
                    line += 1
                    col = 1
                else:
                    col += 1
                i += 1
            i += 2
            col += 2
            continue

        # String literal
        if ch == '"':
            start_line, start_col = line, col
            i += 1
            col += 1
            chars: list[str] = []
            while i < n and source[i] != '"':
                if source[i] == "\\" and i + 1 < n:
                    nxt = source[i + 1]
                    escapes = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\"}
                    chars.append(escapes.get(nxt, nxt))
                    i += 2
                    col += 2
                else:
                    if source[i] == "\n":
                        line += 1
                        col = 1
                    else:
                        col += 1
                    chars.append(source[i])
                    i += 1
            if i >= n:
                raise LexerError(f"Unterminated string literal at line {start_line}, col {start_col}")
            i += 1
            col += 1
            tokens.append(Token("STRING", "".join(chars), start_line, start_col))
            continue

        # Numbers (int or float)
        if ch.isdigit():
            start_col = col
            start = i
            is_float = False
            while i < n and (source[i].isdigit() or (source[i] == "." and not is_float and i + 1 < n and source[i + 1].isdigit())):
                if source[i] == ".":
                    is_float = True
                i += 1
                col += 1
            tokens.append(Token("FLOAT" if is_float else "INT", source[start:i], line, start_col))
            continue

        # Identifiers and keywords
        if ch.isalpha() or ch == "_":
            start_col = col
            start = i
            while i < n and (source[i].isalnum() or source[i] == "_"):
                i += 1
                col += 1
            word = source[start:i]
            tokens.append(Token(KEYWORDS.get(word, "IDENT"), word, line, start_col))
            continue

        # Two-character operators
        if i + 1 < n and source[i : i + 2] in TWO_CHAR:
            pair = source[i : i + 2]
            tokens.append(Token(TWO_CHAR[pair], pair, line, col))
            i += 2
            col += 2
            continue

        # Single-character tokens
        if ch in ONE_CHAR:
            tokens.append(Token(ONE_CHAR[ch], ch, line, col))
            i += 1
            col += 1
            continue

        raise LexerError(f"Unexpected character {ch!r} at line {line}, col {col}")

    tokens.append(Token("EOF", "", line, col))
    return tokens
