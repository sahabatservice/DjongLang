**Bahasa:** [English](../modules-and-imports.md) | **Bahasa Indonesia**

# Modul & Import

DjongLang v0.2.0 mendukung pemecahan program ke beberapa file `.djong` menggunakan pernyataan `import`. Modul yang diimpor membagikan konstanta level atas, definisi `struct`, dan fungsi ke scope pengimpor sekaligus melindungi dari circular import dan eksekusi tidak sengaja fungsi `main()` milik pustaka.

## Sintaks

Letakkan pernyataan `import` di bagian atas file `.djong` dengan path relatif di dalam tanda kutip:

```djong
import "math_lib.djong"
```

Path di dalam subdirektori juga didukung:

```djong
import "lib/vectors.djong"
```

## Resolusi Path Relatif

Saat mengeksekusi `import "<path>"`, DjongLang mencari file target dengan urutan berikut:

1. Relatif terhadap direktori file `.djong` yang sedang dijalankan (`source_path.parent / path`).
2. Fallback relatif terhadap direktori kerja saat ini (`cwd / path`) ketika dijalankan dari REPL atau kode inline tanpa path file.

Jika kedua lokasi tidak ditemukan, eksekusi berhenti dengan error `Import file not found: <path>`.

## Contoh: Modul Pustaka dan Pemanggil

Buat modul pembantu `examples/math_lib.djong`:

```djong
let MATH_VERSION = "0.2.0"

struct Vec2 {
    x: int,
    y: int,
}

fn square(n: int) -> int {
    return n * n
}

fn safe_div(a: int, b: int) {
    if b == 0 {
        return Err("division by zero")
    }
    return Ok(a / b)
}

fn main() {
    print("Uji mandiri untuk math_lib")
}
```

Impor dan gunakan modul tersebut dari `examples/match_and_import.djong`:

```djong
import "math_lib.djong"

fn main() {
    print("Versi math lib:", MATH_VERSION)
    let v = Vec2 { x: 3, y: 4 }
    print("Norm kuadrat:", square(v.x) + square(v.y))

    match safe_div(20, 4) {
        Ok(val) => print("OK:", val),
        Err(msg) => print("ERR:", msg),
    }
}
```

## Mengabaikan `main()` pada Modul yang Diimpor

Ketika sebuah file dimuat melalui `import`, interpreter secara eksplisit melewati deklarasi `fn main()` level atas di dalam modul yang diimpor. Hal ini menjamin dua hal:

- `main()` milik modul yang diimpor tidak pernah dijalankan otomatis saat proses impor.
- `main()` milik modul yang diimpor tidak pernah menimpa `main()` milik file utama.

Dengan demikian, penulis pustaka dapat tetap menyertakan `fn main()` di dalam file modul untuk pengujian langsung via `djonglang run examples/math_lib.djong` tanpa memengaruhi file lain yang mengimpornya.

## Proteksi Circular dan Duplicate Import

Interpreter melacak modul yang sedang dimuat (`_loading_modules`) dan modul yang sudah selesai dimuat (`_loaded_modules`) berdasarkan path kanonis yang telah diresolusi:

- **Duplicate import**: Jika `a.djong` dan `b.djong` sama-sama mengimpor `shared.djong`, maka `shared.djong` hanya dievaluasi satu kali.
- **Circular import**: Jika `a.djong` mengimpor `b.djong` dan `b.djong` kembali mengimpor `a.djong`, impor kedua terdeteksi sedang berlangsung dan dilewati dengan aman tanpa menyebabkan rekursi tak hingga.

## Pemeriksaan Statis Lintas Import

`djonglang check` juga menyelesaikan pernyataan `import` relatif pada tahap pengumpulan deklarasi pertama (dengan pelacakan duplikat/siklus). Skema `struct` dan tanda tangan fungsi dari modul yang diimpor dapat divalidasi oleh `TypeChecker` pada file pengimpor:

```bash
python -m djonglang.cli check examples/match_and_import.djong
```
