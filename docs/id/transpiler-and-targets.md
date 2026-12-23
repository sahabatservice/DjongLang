**Bahasa:** [English](../transpiler-and-targets.md) | **Bahasa Indonesia**

# Transpiler & Target

DjongLang menyertakan transpiler multi-target tanpa dependensi eksternal (`djonglang build`) yang menerjemahkan AST `.djong` menjadi kode sumber mandiri JavaScript (Node.js), Python 3, atau ISO C11, ditambah playground browser untuk eksekusi sisi klien.

## Ringkasan Perintah Build

```bash
python -m djonglang.cli build <file.djong> --target <js|py|c> [-o <out_file>]
```

| Flag Target | Bahasa | Ekstensi Output Default | Runtime / Compiler |
| --- | --- | --- | --- |
| `--target js` | JavaScript (ES module) | `.mjs` | Node.js (`node`) |
| `--target py` | Python 3 | `.py` | Python 3 (`python` / `python3`) |
| `--target c` | ISO C11 | `.c` | `gcc` atau `clang` |

Jika `-o` / `--out` tidak diberikan, transpiler menulis file hasil di samping file sumber menggunakan ekstensi default target yang dipilih.

---

## Target JavaScript (`--target js`)

Transpile program `.djong` ke file `.mjs` Node.js mandiri:

```bash
python -m djonglang.cli build examples/hello.djong --target js -o dist/hello.mjs
node dist/hello.mjs
```

Pemetaan kode utama:

- `let` immutable menghasilkan `const`; `let mut` menghasilkan `let`.
- Operator `and`, `or`, `not`, `==`, `!=` diterjemahkan ke `&&`, `||`, `!`, `===`, `!==`.
- Fungsi bawaan `print`, `str`, dan `len` diterjemahkan ke `console.log(...)`, `String(...)`, dan `(...).length`.
- Helper runtime minimal (`Ok`, `Err`, `Some`, `None`, `is_ok`, `is_err`, `unwrap_or`, `range`) disisipkan otomatis di bagian atas file.
- Jika `fn main()` didefinisikan, pemanggilan `main();` ditambahkan di akhir file.

---

## Target Python 3 (`--target py`)

Transpile program `.djong` ke kode Python 3 standar:

```bash
python -m djonglang.cli build examples/structs_and_result.djong --target py -o dist/structs_and_result.py
python dist/structs_and_result.py
```

Pemetaan kode utama:

- Fungsi (`fn`) diterjemahkan menjadi deklarasi `def`; struct diterjemahkan menjadi dictionary Python dengan kunci string.
- Helper runtime inline (`Ok`, `Err`, `Some`, `None_`, `is_ok`, `unwrap_or`) disertakan di bagian atas modul.
- Jika `fn main()` didefinisikan, blok `if __name__ == "__main__": main()` ditambahkan di bagian bawah.

---

## Target ISO C11 (`--target c`)

Transpile program `.djong` numerik dan berbasis struct ke kode ISO C11 portabel, lalu kompilasi menjadi binary native:

```bash
python -m djonglang.cli build examples/fibonacci.djong --target c -o dist/fibonacci.c
```

### Kompilasi dengan `gcc`

```bash
gcc -std=c11 -O2 dist/fibonacci.c -o dist/fibonacci
./dist/fibonacci
```

### Kompilasi dengan `clang`

```bash
clang -std=c11 -O2 dist/fibonacci.c -o dist/fibonacci
./dist/fibonacci
```

### Pemetaan Tipe (DjongLang ke C11)

| Tipe DjongLang | Tipe C11 yang Dihasilkan |
| --- | --- |
| `int` | `long long` |
| `float` | `double` |
| `bool` | `bool` (`<stdbool.h>`) |
| `str` | `const char*` |
| `struct Name` | `typedef struct { ... } Name;` |

Detail tambahan untuk generasi kode C11:

- Deklarasi `let` immutable menghasilkan variabel lokal berkualifikasi `const`.
- `for i in range(a, b)` diterjemahkan ke `for (long long i = a; i < b; i++)`.
- `fn main()` diterjemahkan menjadi `int main(void)` yang mengembalikan `0`.
- `print(...)` satu argumen diterjemahkan ke `printf("%s\n", ...)` untuk literal string dan `printf("%lld\n", (long long)(...))` untuk ekspresi numerik.

---

## Playground Browser

Situs dokumentasi menyertakan [Playground Browser](../playground.html) (`playground.html`) mandiri yang menjalankan kode `.djong` langsung di browser tanpa server backend.

- Mentranspile sintaks `.djong` (`let`, `let mut`, `fn`, `for ... in`, `if`, `while`) ke JavaScript di sisi klien dengan tetap menjaga semantik `let` vs `let mut`.
- Menyediakan implementasi sisi browser untuk `print`, `str`, `len`, `Ok`, `Err`, `Some`, `None`, `is_ok`, `is_err`, `unwrap_or`, dan `range`.
- Menangkap seluruh keluaran `print(...)` serta pesan error runtime ke panel output.
