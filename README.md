**Languages:** **English** | [Bahasa Indonesia](./README.id.md)

<div align="center">

<img src="./assets/djonglang-logo.svg" alt="DjongLang Logo" width="280" />

# DjongLang (`.djong`)

**Zero-Dependency, Immutable-by-Default Programming Language with Static Type Checker, Interpreter, REPL, and JS/Python/C11 Transpiler**

[![PyPI](https://img.shields.io/pypi/v/djonglang?style=flat-square&color=3775A9)](https://pypi.org/project/djonglang/)
[![CI](https://img.shields.io/github/actions/workflow/status/sahabatservice/DjongLang/ci.yml?branch=main&label=CI)](https://github.com/sahabatservice/DjongLang/actions/workflows/ci.yml)
[![Docs Pages](https://img.shields.io/github/actions/workflow/status/sahabatservice/DjongLang/pages.yml?branch=main&label=Docs%20Pages)](https://github.com/sahabatservice/DjongLang/actions/workflows/pages.yml)
[![Dependencies](https://img.shields.io/badge/Dependencies-0-16a34a)](./djonglang/)
[![License](https://img.shields.io/badge/License-MIT-2563eb)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab)](https://www.python.org/)

[PyPI](https://pypi.org/project/djonglang/) · [Docs](https://sahabatservice.github.io/DjongLang/) · [Playground](https://sahabatservice.github.io/DjongLang/playground.html) · [Examples](./examples/) · [Djong Ecosystem Portal](https://sahabatservice.github.io/)

</div>

---

## Overview & Philosophy

`DjongLang` (`.djong`) is a programming language and toolchain implemented with **0 external dependencies** on top of the Python 3 standard library.

Designed to combine Go/Python readability with Rust-inspired safety guarantees, `DjongLang` enforces **immutable-by-default bindings (`let`)** with explicit opt-in mutability (`let mut`), algebraic error and nullability handling via **`Result` (`Ok`/`Err`)** and **`Option` (`Some`/`None`)**, typed `struct` records, a **static syntax, immutability, and type checker**, and a **multi-target transpiler emitting JavaScript (Node.js), Python 3, and ISO C11** for native compilation.

---

## Quick Start

Save the following as `hello.djong` (or run `examples/structs_and_result.djong`):

```text
struct Ship {
    name: str,
    capacity: int,
}

fn divide(a: int, b: int) {
    if b == 0 {
        return Err("division by zero")
    }
    return Ok(a / b)
}

fn main() {
    let vessel = Ship { name: "Djong Agung", capacity: 600 }
    let mut knots = 12
    knots = knots + 4
    print("Vessel: " + vessel.name + " (" + str(knots) + " knots)")

    let r1 = divide(100, 4)
    let r2 = divide(100, 0)
    print("100 / 4 =", unwrap_or(r1, 0))
    print("100 / 0 fallback =", unwrap_or(r2, -1))
}
```

Execute, statically check, or transpile using the CLI:

```bash
python -m djonglang.cli run examples/hello.djong
python -m djonglang.cli check examples/structs_and_result.djong
python -m djonglang.cli build examples/hello.djong --target js
python -m djonglang.cli build examples/hello.djong --target py
python -m djonglang.cli build examples/fibonacci.djong --target c
python -m djonglang.cli repl
python -m djonglang.cli test
```

---

## Built-in Capabilities

| Category | Capabilities |
| --- | --- |
| **Language Safety** | Immutable-by-default `let` bindings, explicit `let mut`, `Result` (`Ok`/`Err`) and `Option` (`Some`/`None`) with `unwrap_or`, typed `struct` records |
| **Static Analysis (`check`)** | Static syntax, immutability, and type checker catching reassignment and type mismatches before execution |
| **Multi-Target Transpiler (`build`)** | Transpiles `.djong` source to **JavaScript (Node.js)** (`--target js`), **Python 3** (`--target py`), and **ISO C11** (`--target c`) for native binaries |
| **Execution & Tooling** | Tree-walking interpreter (`run`), interactive `repl`, built-in `test` runner, zero third-party packages |
| **Editor & Web Support** | Browser-based interactive playground (`playground.html`) and VS Code syntax highlighting (`editors/vscode-djonglang`) |
| **Ecosystem Benchmark Context (`ubuntu-latest`)** | Companion Djong server runtimes achieve **2,228,849 req/s** (DjongRS), **288,983 req/s** (DjongGO), and **239,673 req/s** (DjongNET) with 5 shared enterprise security controls (SSRF guard, `jti` token revocation & lockout, secret redaction, CSP nonce/HSTS, signed webhooks) |

---

## Installation (Windows / macOS / Linux)

### Package Manager (PyPI)

Install `djonglang` directly from [PyPI](https://pypi.org/project/djonglang/):

```bash
pip install djonglang
```

### From Source

**Windows (PowerShell):**

```powershell
winget install Python.Python.3.12
git clone https://github.com/sahabatservice/DjongLang.git
cd DjongLang
python -m djonglang.cli run examples/hello.djong
python -m djonglang.cli test
```

**macOS (Homebrew):**

```bash
brew install python@3.12
git clone https://github.com/sahabatservice/DjongLang.git
cd DjongLang
python3 -m djonglang.cli run examples/hello.djong
python3 -m djonglang.cli test
```

**Linux (Ubuntu / Debian):**

```bash
sudo apt-get update && sudo apt-get install -y python3 git
git clone https://github.com/sahabatservice/DjongLang.git
cd DjongLang
python3 -m djonglang.cli run examples/hello.djong
python3 -m djonglang.cli test
```

---

## Documentation & Examples

- **Hosted Documentation:** [sahabatservice.github.io/DjongLang](https://sahabatservice.github.io/DjongLang/)
- **Live Browser Playground:** [sahabatservice.github.io/DjongLang/playground.html](https://sahabatservice.github.io/DjongLang/playground.html)
- **Guide:** [Getting Started](./docs/getting-started.md)
- **Runnable Examples (`examples/`):**
  - [Hello World & Immutability](./examples/hello.djong)
  - [Structs & `Result` Error Handling](./examples/structs_and_result.djong)
  - [Fibonacci (C11 / JS / Python Transpile Target)](./examples/fibonacci.djong)

---

## Djong Ecosystem

Explore the full zero-dependency multi-language ecosystem at the **[Djong Ecosystem Portal](https://sahabatservice.github.io/)**:

| Project | Runtime | Summary | Links |
| --- | --- | --- | --- |
| **DjongJS** | Node.js 22+ | Full-stack reactive framework (Signals, Zero-API RPC, SQLite, MCP) | [Repo](https://github.com/sahabatservice/DjongJS) · [Docs](https://sahabatservice.github.io/DjongJS/) |
| **DjongPY** | Python 3.11+ | Full-stack framework with ASGI 3.0, SQLite, Auth, and MCP | [Repo](https://github.com/sahabatservice/DjongPY) · [Docs](https://sahabatservice.github.io/DjongPY/) |
| **DjongPHP** | PHP 8.1+ | Zero-Composer framework with PSR-4 autoloader, SQLite, and MCP | [Repo](https://github.com/sahabatservice/DjongPHP) · [Docs](https://sahabatservice.github.io/DjongPHP/) |
| **DjongNET** | .NET 9 | Zero-NuGet C# framework on .NET BCL (239,673 req/s) | [Repo](https://github.com/sahabatservice/DjongNET) · [Docs](https://sahabatservice.github.io/DjongNET/) |
| **DjongGO** | Go 1.22+ | Single-binary `http.Handler` framework on Go stdlib (288,983 req/s) | [Repo](https://github.com/sahabatservice/DjongGO) · [Docs](https://sahabatservice.github.io/DjongGO/) |
| **DjongRS** | Rust 1.70+ | Pure-`std` memory-safe framework with zero crates (2,228,849 req/s) | [Repo](https://github.com/sahabatservice/DjongRS) · [Docs](https://sahabatservice.github.io/DjongRS/) |
| **DjongLang** | Python 3.11+ | Immutable-by-default `.djong` language with JS/Python/C11 transpiler | [Repo](https://github.com/sahabatservice/DjongLang) · [Docs](https://sahabatservice.github.io/DjongLang/) |

---

## License

[MIT](./LICENSE)
