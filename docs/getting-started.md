**Languages:** **English** | [Bahasa Indonesia](./id/getting-started.md)

# Getting Started with DjongLang v0.2.0 (`.djong`)

[![PyPI](https://img.shields.io/pypi/v/djonglang?style=flat-square&color=3775A9)](https://pypi.org/project/djonglang/)

`DjongLang` (v0.2.0) is a zero-dependency programming language combining Go/Python readability with Rust-inspired safety: immutable-by-default `let` bindings, explicit `let mut`, `Ok`/`Err` and `Some`/`None` containers, `match` expressions, relative `import` modules, `struct` records, a static type checker, a source formatter (`djonglang fmt`), and a multi-target transpiler (`js`, `py`, `c`).

## Installation

Install `djonglang` directly from [PyPI](https://pypi.org/project/djonglang/):

```bash
pip install djonglang
```

## Quick Example

```djong
import "math_lib.djong"

fn main() {
    let vessel = "Djong Nusantara"
    let mut knots = 12
    knots = knots + 4
    print("Vessel:", vessel, "Speed:", knots)

    match safe_div(20, 4) {
        Ok(val) => print("Quotient:", val),
        Err(msg) => print("Error:", msg),
    }
}
```

## CLI Reference

| Command | Description | Example |
| --- | --- | --- |
| `djonglang run <file.djong>` | Execute a `.djong` program | `python -m djonglang.cli run examples/hello.djong` |
| `djonglang check <file.djong>` | Run static syntax, immutability, and type checker | `python -m djonglang.cli check examples/match_and_import.djong` |
| `djonglang fmt <file.djong> [--check]` | Format a `.djong` source file in place or verify formatting | `python -m djonglang.cli fmt examples/hello.djong --check` |
| `djonglang build <file.djong> --target js` | Transpile `.djong` to JavaScript (Node.js) | `python -m djonglang.cli build examples/hello.djong --target js` |
| `djonglang build <file.djong> --target py` | Transpile `.djong` to Python 3 | `python -m djonglang.cli build examples/hello.djong --target py` |
| `djonglang build <file.djong> --target c` | Transpile `.djong` to ISO C11 for native binaries | `python -m djonglang.cli build examples/fibonacci.djong --target c` |
| `djonglang repl` | Launch interactive REPL | `python -m djonglang.cli repl` |
| `djonglang info` | Print DjongLang version and host runtime diagnostics | `python -m djonglang.cli info` |
| `djonglang test` | Run unit test suite | `python -m djonglang.cli test` |

## Documentation Chapters

- [Syntax & Types](./syntax-and-types.md) — `let` vs `let mut`, primitives, lists, maps, functions, structs, and control flow.
- [Pattern Matching & Safety](./pattern-matching-and-safety.md) — `Ok`/`Err`, `Some`/`None`, `match` expressions, and static `TypeChecker`.
- [Modules & Imports](./modules-and-imports.md) — Relative `import`, circular import protection, and skipping imported `main()`.
- [Transpiler & Targets](./transpiler-and-targets.md) — Targeting Node.js (`js`), Python 3 (`py`), ISO C11 (`c`), and the browser playground.
- [Standard Library & CLI](./stdlib-and-cli.md) — Complete built-in function table, CLI commands, and VS Code extension setup.

## VS Code Syntax Highlighting

Copy `editors/vscode-djonglang` into `~/.vscode/extensions/djonglang-vscode` to enable `.djong` syntax highlighting and bracket auto-closing in VS Code.

---

## Installation by Operating System

### Windows (PowerShell)

```powershell
winget install Python.Python.3.12
git clone https://github.com/sahabatservice/DjongLang.git
cd DjongLang
python -m djonglang.cli run examples/hello.djong
python -m djonglang.cli test
```

### macOS (Homebrew)

```bash
brew install python@3.12
git clone https://github.com/sahabatservice/DjongLang.git
cd DjongLang
python3 -m djonglang.cli run examples/hello.djong
python3 -m djonglang.cli test
```

### Linux (Ubuntu / Debian)

```bash
sudo apt-get update && sudo apt-get install -y python3 git
git clone https://github.com/sahabatservice/DjongLang.git
cd DjongLang
python3 -m djonglang.cli run examples/hello.djong
python3 -m djonglang.cli test
```
