**Bahasa:** [English](../getting-started.md) | **Bahasa Indonesia**

# Memulai DjongLang (`.djong`)

`DjongLang` adalah bahasa pemrograman zero-dependency yang menggabungkan kemudahan baca ala Go/Python dengan keamanan ala Rust (`let` immutable secara default, `let mut` eksplisit, `Ok`/`Err`, `Some`/`None`, dan `struct`).

## Referensi CLI

| Perintah | Deskripsi | Contoh |
| --- | --- | --- |
| `djonglang run <file.djong>` | Jalankan program `.djong` | `python -m djonglang.cli run examples/hello.djong` |
| `djonglang check <file.djong>` | Jalankan static syntax, immutability & type checker | `python -m djonglang.cli check examples/hello.djong` |
| `djonglang build <file.djong> --target js` | Transpile `.djong` ke JavaScript (Node.js) | `python -m djonglang.cli build examples/hello.djong --target js` |
| `djonglang build <file.djong> --target py` | Transpile `.djong` ke Python 3 | `python -m djonglang.cli build examples/hello.djong --target py` |
| `djonglang build <file.djong> --target c` | Transpile `.djong` ke ISO C11 untuk native binary | `python -m djonglang.cli build examples/fibonacci.djong --target c` |
| `djonglang repl` | Buka REPL interaktif | `python -m djonglang.cli repl` |
| `djonglang test` | Jalankan seluruh unit test | `python -m djonglang.cli test` |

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
