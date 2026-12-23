**Bahasa:** [English](./README.md) | **Bahasa Indonesia**

<div align="center">

<img src="./assets/djonglang-logo.svg" alt="Logo DjongLang" width="280" />

# DjongLang (`.djong`)

**Bahasa Pemrograman Tanpa Dependensi Eksternal, Immutable-by-Default dengan Static Type Checker, Interpreter, REPL, dan Transpiler JS/Python/C11**

[![PyPI](https://img.shields.io/pypi/v/djonglang?style=flat-square&color=3775A9)](https://pypi.org/project/djonglang/)
[![CI](https://img.shields.io/github/actions/workflow/status/sahabatservice/DjongLang/ci.yml?branch=main&label=CI)](https://github.com/sahabatservice/DjongLang/actions/workflows/ci.yml)
[![Docs Pages](https://img.shields.io/github/actions/workflow/status/sahabatservice/DjongLang/pages.yml?branch=main&label=Docs%20Pages)](https://github.com/sahabatservice/DjongLang/actions/workflows/pages.yml)
[![Dependencies](https://img.shields.io/badge/Dependencies-0-16a34a)](./djonglang/)
[![License](https://img.shields.io/badge/License-MIT-2563eb)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab)](https://www.python.org/)

[PyPI](https://pypi.org/project/djonglang/) · [Dokumentasi](https://sahabatservice.github.io/DjongLang/id/) · [Playground](https://sahabatservice.github.io/DjongLang/playground.html) · [Contoh](./examples/) · [Portal Ekosistem Djong](https://sahabatservice.github.io/)

</div>

---

## Ringkasan & Filosofi

`DjongLang` (`.djong`) adalah bahasa pemrograman dan toolchain yang diimplementasikan dengan **0 dependensi eksternal** di atas pustaka standar Python 3.

Dirancang untuk memadukan keterbacaan sintaks Go/Python dengan jaminan keamanan ala Rust, `DjongLang` menerapkan **variabel immutable secara default (`let`)** dengan mutabilitas eksplisit (`let mut`), penanganan galat dan nilai kosong melalui **`Result` (`Ok`/`Err`)** dan **`Option` (`Some`/`None`)**, tipe `struct`, **pemeriksa sintaks, immutabilitas, dan tipe statis (`check`)**, serta **transpiler multi-target ke JavaScript (Node.js), Python 3, dan ISO C11** untuk kompilasi binary native.

---

## Mulai Cepat

Simpan contoh berikut sebagai `hello.djong` (atau jalankan `examples/structs_and_result.djong`):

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

Jalankan, periksa secara statis, atau transpile menggunakan CLI:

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

## Kemampuan Bawaan

| Kategori | Kemampuan |
| --- | --- |
| **Keamanan Bahasa** | Binding `let` immutable secara default, `let mut` eksplisit, `Result` (`Ok`/`Err`) dan `Option` (`Some`/`None`) dengan `unwrap_or`, record `struct` bertipe |
| **Analisis Statis (`check`)** | Pemeriksa sintaks, immutabilitas, dan tipe statis untuk mendeteksi mutasi ilegal dan ketidakcocokan tipe sebelum eksekusi |
| **Transpiler Multi-Target (`build`)** | Mengonversi sumber `.djong` ke **JavaScript (Node.js)** (`--target js`), **Python 3** (`--target py`), dan **ISO C11** (`--target c`) untuk binary native |
| **Eksekusi & Perkakas** | Interpreter (`run`), `repl` interaktif, runner `test` bawaan, tanpa paket pihak ketiga |
| **Editor & Web** | Playground interaktif berbasis browser (`playground.html`) dan ekstensi syntax highlighting VS Code (`editors/vscode-djonglang`) |
| **Konteks Benchmark Ekosistem (`ubuntu-latest`)** | Runtime server pendamping Djong mencapai **2.228.849 req/s** (DjongRS), **288.983 req/s** (DjongGO), dan **239.673 req/s** (DjongNET) dengan 5 kontrol keamanan enterprise bersama (proteksi SSRF, pencabutan token `jti` & lockout, redaksi rahasia, CSP nonce/HSTS, webhook bertanda tangan) |

---

## Instalasi (Windows / macOS / Linux)

### Package Manager (PyPI)

Pasang `djonglang` langsung dari [PyPI](https://pypi.org/project/djonglang/):

```bash
pip install djonglang
```

### Dari Source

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

## Dokumentasi & Contoh

- **Dokumentasi Online:** [sahabatservice.github.io/DjongLang/id](https://sahabatservice.github.io/DjongLang/id/)
- **Playground Browser:** [sahabatservice.github.io/DjongLang/playground.html](https://sahabatservice.github.io/DjongLang/playground.html)
- **Panduan:** [Memulai DjongLang](./docs/id/getting-started.md)
- **Contoh Siap Jalan (`examples/`):**
  - [Hello World & Immutabilitas](./examples/hello.djong)
  - [Struct & Penanganan Galat `Result`](./examples/structs_and_result.djong)
  - [Fibonacci (Target Transpile C11 / JS / Python)](./examples/fibonacci.djong)

---

## Ekosistem Djong

Jelajahi seluruh ekosistem multi-bahasa tanpa dependensi eksternal di **[Portal Ekosistem Djong](https://sahabatservice.github.io/)**:

| Proyek | Runtime | Ringkasan | Tautan |
| --- | --- | --- | --- |
| **DjongJS** | Node.js 22+ | Framework reaktif full-stack (Signals, Zero-API RPC, SQLite, MCP) | [Repo](https://github.com/sahabatservice/DjongJS) · [Docs](https://sahabatservice.github.io/DjongJS/id/) |
| **DjongPY** | Python 3.11+ | Framework full-stack dengan ASGI 3.0, SQLite, Auth, dan MCP | [Repo](https://github.com/sahabatservice/DjongPY) · [Docs](https://sahabatservice.github.io/DjongPY/id/) |
| **DjongPHP** | PHP 8.1+ | Framework tanpa Composer dengan autoloader PSR-4, SQLite, dan MCP | [Repo](https://github.com/sahabatservice/DjongPHP) · [Docs](https://sahabatservice.github.io/DjongPHP/id/) |
| **DjongNET** | .NET 9 | Framework C# tanpa NuGet di atas .NET BCL (239.673 req/s) | [Repo](https://github.com/sahabatservice/DjongNET) · [Docs](https://sahabatservice.github.io/DjongNET/id/) |
| **DjongGO** | Go 1.22+ | Framework single-binary `http.Handler` di atas stdlib Go (288.983 req/s) | [Repo](https://github.com/sahabatservice/DjongGO) · [Docs](https://sahabatservice.github.io/DjongGO/id/) |
| **DjongRS** | Rust 1.70+ | Framework Rust aman memori murni `std` tanpa crate (2.228.849 req/s) | [Repo](https://github.com/sahabatservice/DjongRS) · [Docs](https://sahabatservice.github.io/DjongRS/id/) |
| **DjongLang** | Python 3.11+ | Bahasa `.djong` immutable-by-default dengan transpiler JS/Python/C11 | [Repo](https://github.com/sahabatservice/DjongLang) · [Docs](https://sahabatservice.github.io/DjongLang/id/) |

---

## Lisensi

[MIT](./LICENSE)
