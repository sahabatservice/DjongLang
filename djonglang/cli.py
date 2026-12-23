"""DjongLang CLI (`djonglang`) — run, repl, check, build (transpile), info, and test."""

from __future__ import annotations

import platform
import subprocess
import sys
from pathlib import Path

from djonglang import __version__
from djonglang.formatter import format_source
from djonglang.interpreter import Interpreter
from djonglang.parser import parse_source
from djonglang.transpiler import transpile
from djonglang.typechecker import check_source


def _cmd_run(args: list[str]) -> int:
    """Execute a DjongLang source file from CLI arguments."""
    if not args:
        print("Usage: djonglang run <file.djong>")
        return 1
    path = Path(args[0])
    if not path.is_file():
        print(f"[DjongLang] File not found: {path}")
        return 1
    Interpreter().run(path.read_text(encoding="utf-8"), source_path=path)
    return 0


def _cmd_fmt(args: list[str]) -> int:
    """Format a DjongLang source file in place or verify formatting with `--check`."""
    check_only = False
    file_args: list[str] = []
    for arg in args:
        if arg == "--check":
            check_only = True
        else:
            file_args.append(arg)
    if not file_args:
        print("Usage: djonglang fmt <file.djong> [--check]")
        return 1
    path = Path(file_args[0])
    if not path.is_file():
        print(f"[DjongLang] File not found: {path}")
        return 1
    original = path.read_text(encoding="utf-8")
    formatted = format_source(original)
    if check_only:
        if original == formatted:
            print(f"[DjongLang] Formatted OK: {path}")
            return 0
        print(f"[DjongLang] Needs formatting: {path}")
        return 1
    path.write_text(formatted, encoding="utf-8")
    print(f"[DjongLang] Formatted: {path}")
    return 0


def _cmd_check(args: list[str]) -> int:
    """Parse and statically type-check a DjongLang source file."""
    if not args:
        print("Usage: djonglang check <file.djong>")
        return 1
    path = Path(args[0])
    diagnostics = check_source(path.read_text(encoding="utf-8"), source_path=path)
    if diagnostics:
        for d in diagnostics:
            print(f"[DjongLang] Type/Safety Error: {d.message}")
        return 1
    print(f"[DjongLang] Syntax & Type Check OK: {path}")
    return 0


def _cmd_build(args: list[str]) -> int:
    """Transpile a DjongLang source file to the requested target language."""
    if not args:
        print("Usage: djonglang build <file.djong> [--target js|py] [-o out_file]")
        return 1
    src = Path(args[0])
    target = "js"
    out_path: Path | None = None
    i = 1
    while i < len(args):
        if args[i] == "--target" and i + 1 < len(args):
            target = args[i + 1]
            i += 2
        elif args[i] in ("-o", "--out") and i + 1 < len(args):
            out_path = Path(args[i + 1])
            i += 2
        else:
            i += 1
    compiled = transpile(src.read_text(encoding="utf-8"), target=target)
    if out_path is None:
        ext = {"js": ".mjs", "py": ".py", "c": ".c"}.get(target.lower(), ".out")
        out_path = src.with_suffix(ext)
    out_path.write_text(compiled, encoding="utf-8")
    print(f"[DjongLang] Built {out_path} (target={target})")
    return 0


def _cmd_repl() -> int:
    """Start an interactive DjongLang read-eval-print loop."""
    print(f"DjongLang v{__version__} REPL (type 'exit' to quit)")
    interp = Interpreter()
    while True:
        try:
            line = input("djong> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if line in ("exit", "quit"):
            return 0
        if not line:
            continue
        try:
            res = interp.run(line)
            if res is not None:
                print(res)
        except Exception as exc:
            print(f"Error: {exc}")


def main(argv: list[str] | None = None) -> int:
    """Entry point for the `djonglang` command-line interface."""
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(
            f"DjongLang v{__version__} — Zero-dependency programming language (.djong)\n\n"
            "Commands:\n"
            "  run <file.djong>                 Execute a .djong source file\n"
            "  repl                             Start interactive DjongLang REPL\n"
            "  check <file.djong>               Parse and validate syntax\n"
            "  fmt <file.djong> [--check]       Format a .djong source file\n"
            "  build <file.djong> --target js   Transpile .djong to JavaScript or Python\n"
            "  info                             Print runtime diagnostics\n"
            "  test                             Run unittest suite\n"
        )
        return 0

    cmd, rest = args[0], args[1:]
    if cmd == "run":
        return _cmd_run(rest)
    if cmd == "repl":
        return _cmd_repl()
    if cmd == "check":
        return _cmd_check(rest)
    if cmd == "fmt":
        return _cmd_fmt(rest)
    if cmd == "build":
        return _cmd_build(rest)
    if cmd == "info":
        print(f"DjongLang v{__version__}")
        print(f"Host: Python {sys.version.split()[0]} on {platform.system()} ({platform.machine()})")
        return 0
    if cmd == "test":
        return subprocess.call([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])

    print(f"[DjongLang] Unknown command: {cmd}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
