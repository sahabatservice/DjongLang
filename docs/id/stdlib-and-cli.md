**Bahasa:** [English](../stdlib-and-cli.md) | **Bahasa Indonesia**

# Pustaka Standar & CLI

DjongLang v0.2.0 hadir dengan pustaka standar bawaan (0 paket eksternal), CLI dengan 7 perintah (`djonglang`), serta ekstensi bahasa VS Code siap pakai.

## Fungsi Pustaka Standar Bawaan

Seluruh 26 fungsi dan nilai bawaan dimuat secara otomatis ke scope global immutable pada setiap program `.djong` dan sesi REPL.

### Inti, Matematika, dan Koleksi

| Fungsi | Tanda Tangan | Deskripsi |
| --- | --- | --- |
| `print` | `print(v1, v2, ...)` | Memformat dan mencetak nilai dipisahkan spasi ke stdout |
| `len` | `len(x) -> int` | Mengembalikan panjang string, list, atau map |
| `str` | `str(x) -> str` | Mengonversi nilai apa pun ke representasi string DjongLang (`true`/`false` untuk bool) |
| `int` | `int(x) -> int` | Mengonversi angka atau string numerik menjadi bilangan bulat |
| `float` | `float(x) -> float` | Mengonversi angka atau string numerik menjadi bilangan desimal |
| `abs` | `abs(x)` | Mengembalikan nilai absolut dari `int` atau `float` |
| `min` | `min(a, b)` | Mengembalikan nilai yang lebih kecil antara `a` dan `b` |
| `max` | `max(a, b)` | Mengembalikan nilai yang lebih besar antara `a` dan `b` |
| `range` | `range(stop)` atau `range(start, stop[, step]) -> list` | Menghasilkan list bilangan bulat untuk iterasi |
| `push` | `push(list, item) -> list` | Menambahkan `item` ke akhir `list` dan mengembalikan list tersebut |
| `keys` | `keys(map) -> list` | Mengembalikan list seluruh kunci di dalam `map` |
| `type_of` | `type_of(x) -> str` | Mengembalikan nama tipe struct untuk instance struct, atau nama tipe runtime |

### Keamanan `Result` dan `Option`

| Fungsi / Nilai | Tanda Tangan | Deskripsi |
| --- | --- | --- |
| `Ok` | `Ok(v)` | Membuat `Result` sukses berisi nilai `v` |
| `Err` | `Err(e)` | Membuat `Result` gagal berisi nilai error `e` |
| `Some` | `Some(v)` | Membuat `Option` berisi nilai `v` |
| `None` | `None` | Konstanta yang merepresentasikan `Option` kosong |
| `is_ok` | `is_ok(r) -> bool` | Mengembalikan `true` jika `r` adalah `Ok(...)` |
| `is_err` | `is_err(r) -> bool` | Mengembalikan `true` jika `r` adalah `Err(...)` |
| `is_some` | `is_some(o) -> bool` | Mengembalikan `true` jika `o` adalah `Some(...)` |
| `is_none` | `is_none(o) -> bool` | Mengembalikan `true` jika `o` adalah `None` |
| `unwrap_or` | `unwrap_or(box, fallback)` | Mengembalikan isi `Ok`/`Some`, atau `fallback` jika `Err`/`None` |

### JSON, Kriptografi, dan File I/O

| Fungsi | Tanda Tangan | Deskripsi |
| --- | --- | --- |
| `json_encode` | `json_encode(v) -> str` | Menserialisasi nilai DjongLang ke string JSON |
| `json_decode` | `json_decode(s) -> Result` | Mem-parsing string JSON dan mengembalikan `Ok(value)` atau `Err(msg)` |
| `sha256` | `sha256(s) -> str` | Menghitung hash SHA-256 heksadesimal huruf kecil dari `s` |
| `read_file` | `read_file(path) -> Result` | Membaca teks UTF-8 dari `path`, mengembalikan `Ok(content)` atau `Err(msg)` |
| `write_file` | `write_file(path, content) -> Result` | Menulis teks UTF-8 ke `path`, mengembalikan `Ok(true)` |

### Contoh Singkat Pustaka Standar

```djong
fn main() {
    let payload = json_encode({"lang": "DjongLang", "version": "0.2.0"})
    print("JSON:", payload)
    print("SHA-256:", sha256(payload))

    match json_decode(payload) {
        Ok(data) => print("Bahasa:", data["lang"]),
        Err(err) => print("Error decode:", err),
    }

    match read_file("examples/hello.djong") {
        Ok(text) => print("Karakter dibaca:", len(text)),
        Err(err) => print("Gagal baca:", err),
    }
}
```

---

## Perintah CLI

Jalankan CLI melalui `djonglang <perintah>` (setelah `pip install -e .`) atau langsung dengan `python -m djonglang.cli <perintah>` tanpa instalasi.

| Perintah | Penggunaan | Perilaku |
| --- | --- | --- |
| `run` | `djonglang run <file.djong>` | Mem-parsing dan menjalankan `<file.djong>`, menyelesaikan `import` relatif, dan memanggil `main()` jika ada |
| `repl` | `djonglang repl` | Membuka REPL interaktif DjongLang v0.2.0 (`exit` atau `quit` untuk keluar) |
| `check` | `djonglang check <file.djong>` | Menjalankan parser dan static `TypeChecker` lintas file dan impor; keluar `0` jika lolos atau `1` jika ada error |
| `fmt` | `djonglang fmt <file.djong> [--check]` | Memformat `<file.djong>` dengan indentasi dan spasi standar; `--check` memeriksa format tanpa mengubah file |
| `build` | `djonglang build <file.djong> [--target js\|py\|c] [-o out_file]` | Mentranspile `.djong` ke `.mjs` (default `js`), `.py`, atau `.c` |
| `info` | `djonglang info` | Mencetak versi DjongLang serta diagnostik Python host, OS, dan arsitektur |
| `test` | `djonglang test` | Menjalankan suite `unittest` bawaan pada direktori `tests/` |

---

## Instalasi Ekstensi VS Code

Repositori ini menyertakan tata bahasa TextMate dan konfigurasi bahasa untuk file `.djong` di direktori `editors/vscode-djonglang`.

### Windows (PowerShell)

```powershell
Copy-Item -Recurse -Force editors/vscode-djonglang "$HOME/.vscode/extensions/djonglang-vscode"
```

### macOS dan Linux

```bash
cp -r editors/vscode-djonglang ~/.vscode/extensions/djonglang-vscode
```

Muat ulang jendela VS Code (`Developer: Reload Window`) untuk mengaktifkan pewarnaan sintaks, toggle komentar (`//`), dan penutupan kurung otomatis untuk file `.djong`.
