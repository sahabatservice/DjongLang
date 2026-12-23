**Bahasa:** [English](../getting-started.md) | **Bahasa Indonesia**

# Memulai DjongLang v0.2.0 (`.djong`)

[![PyPI](https://img.shields.io/pypi/v/djonglang?style=flat-square&color=3775A9)](https://pypi.org/project/djonglang/)

`DjongLang` (v0.2.0) adalah bahasa pemrograman zero-dependency yang menggabungkan kemudahan baca ala Go/Python dengan keamanan ala Rust: binding `let` immutable secara default, `let mut` eksplisit, kontainer `Ok`/`Err` dan `Some`/`None`, ekspresi `match`, modul `import` relatif, `struct`, static type checker, formatter kode (`djonglang fmt`), serta transpiler multi-target (`js`, `py`, `c`).

## Instalasi

Pasang `djonglang` langsung dari [PyPI](https://pypi.org/project/djonglang/):

```bash
pip install djonglang
```

## Contoh Singkat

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

## Referensi CLI

| Perintah | Deskripsi | Contoh |
| --- | --- | --- |
| `djonglang run <file.djong>` | Jalankan program `.djong` | `python -m djonglang.cli run examples/hello.djong` |
| `djonglang check <file.djong>` | Jalankan static syntax, immutability & type checker | `python -m djonglang.cli check examples/match_and_import.djong` |
| `djonglang fmt <file.djong> [--check]` | Format file `.djong` atau verifikasi format kode | `python -m djonglang.cli fmt examples/hello.djong --check` |
| `djonglang build <file.djong> --target js` | Transpile `.djong` ke JavaScript (Node.js) | `python -m djonglang.cli build examples/hello.djong --target js` |
| `djonglang build <file.djong> --target py` | Transpile `.djong` ke Python 3 | `python -m djonglang.cli build examples/hello.djong --target py` |
| `djonglang build <file.djong> --target c` | Transpile `.djong` ke ISO C11 untuk native binary | `python -m djonglang.cli build examples/fibonacci.djong --target c` |
| `djonglang repl` | Buka REPL interaktif | `python -m djonglang.cli repl` |
| `djonglang info` | Tampilkan versi DjongLang dan diagnostik runtime host | `python -m djonglang.cli info` |
| `djonglang test` | Jalankan seluruh unit test | `python -m djonglang.cli test` |

## Bab Dokumentasi

- [Sintaks & Tipe Data](./syntax-and-types.md) — `let` vs `let mut`, tipe primitif, list, map, fungsi, struct, dan alur kontrol.
- [Pattern Matching & Keamanan](./pattern-matching-and-safety.md) — `Ok`/`Err`, `Some`/`None`, ekspresi `match`, dan static `TypeChecker`.
- [Modul & Import](./modules-and-imports.md) — `import` relatif, proteksi circular import, dan pengabaian `main()` yang diimpor.
- [Transpiler & Target](./transpiler-and-targets.md) — Target Node.js (`js`), Python 3 (`py`), ISO C11 (`c`), dan playground browser.
- [Pustaka Standar & CLI](./stdlib-and-cli.md) — Tabel lengkap fungsi bawaan, perintah CLI, dan instalasi ekstensi VS Code.

## Syntax Highlighting VS Code

Salin folder `editors/vscode-djonglang` ke `~/.vscode/extensions/djonglang-vscode` untuk mengaktifkan pewarnaan sintaks `.djong` di VS Code.

---

## Instalasi Berdasarkan Sistem Operasi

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
