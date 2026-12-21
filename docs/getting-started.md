**Languages:** **English** | [Bahasa Indonesia](./id/getting-started.md)

# Getting Started with DjongLang (`.djong`)

`DjongLang` is a zero-dependency programming language combining Go/Python readability with Rust-inspired safety (`let` immutable by default, explicit `let mut`, `Ok`/`Err`, `Some`/`None`, and `struct` records).

## CLI Reference

| Command | Description | Example |
| --- | --- | --- |
| `djonglang run <file.djong>` | Execute a `.djong` program | `python -m djonglang.cli run examples/hello.djong` |
| `djonglang check <file.djong>` | Run static syntax, immutability, and type checker | `python -m djonglang.cli check examples/hello.djong` |
| `djonglang build <file.djong> --target js` | Transpile `.djong` to JavaScript (Node.js) | `python -m djonglang.cli build examples/hello.djong --target js` |
| `djonglang build <file.djong> --target py` | Transpile `.djong` to Python 3 | `python -m djonglang.cli build examples/hello.djong --target py` |
| `djonglang build <file.djong> --target c` | Transpile `.djong` to ISO C11 for native binaries | `python -m djonglang.cli build examples/fibonacci.djong --target c` |
| `djonglang repl` | Launch interactive REPL | `python -m djonglang.cli repl` |
| `djonglang test` | Run unit test suite | `python -m djonglang.cli test` |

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
