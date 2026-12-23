**Bahasa:** [English](../pattern-matching-and-safety.md) | **Bahasa Indonesia**

# Pattern Matching & Keamanan

DjongLang menghindari bug null-pointer dan alur kontrol berbasis exception tak tertangani dengan menyediakan kontainer `Result` (`Ok`/`Err`) dan `Option` (`Some`/`None`) bergaya Rust, ekspresi `match`, serta static `TypeChecker` yang dijalankan lewat `djonglang check`.

## `Result`: `Ok(v)` dan `Err(e)`

Fungsi yang berpotensi gagal mengembalikan `Ok(value)` saat berhasil atau `Err(error)` saat gagal. Fungsi bawaan I/O dan parsing seperti `read_file`, `write_file`, dan `json_decode` juga mengembalikan nilai `Result`.

```djong
fn safe_div(a: int, b: int) {
    if b == 0 {
        return Err("division by zero")
    }
    return Ok(a / b)
}

fn main() {
    let r1 = safe_div(20, 4)
    let r2 = safe_div(20, 0)
    print(is_ok(r1), is_err(r2)) // true true
}
```

## `Option`: `Some(v)` dan `None`

Gunakan `Some(value)` ketika nilai tersedia dan `None` ketika nilai tidak ada. Periksa nilai option dengan `is_some(opt)`, `is_none(opt)`, `unwrap_or`, atau `match`.

```djong
fn find_positive(n: int) {
    if n > 0 {
        return Some(n)
    }
    return None
}

fn main() {
    let found = find_positive(7)
    let missing = find_positive(-3)
    print(is_some(found), is_none(missing)) // true true
}
```

## Ekstraksi Aman dengan `unwrap_or`

`unwrap_or(container, fallback)` mengembalikan nilai di dalam `Ok(v)` atau `Some(v)`, dan mengembalikan `fallback` jika kontainer berupa `Err(e)` atau `None`.

```djong
let ok_val = unwrap_or(safe_div(100, 4), 0)    // 25.0
let err_val = unwrap_or(safe_div(100, 0), -1)  // -1
let opt_val = unwrap_or(find_positive(-1), 42) // 42
```

## Ekspresi `match`

`match` mencocokkan nilai subjek terhadap daftar lengan pola secara berurutan dan mengeksekusi lengan pertama yang cocok. `match` adalah sebuah ekspresi sehingga hasilnya dapat disimpan ke variabel atau dikembalikan dari fungsi.

### Pola yang Didukung

| Pola | Mencocokkan | Binding |
| --- | --- | --- |
| `Ok(v)` | Varian `Ok` dari `Result` | Mengikat nilai dalam ke variabel immutable `v` (atau abaikan dengan `_`) |
| `Err(e)` | Varian `Err` dari `Result` | Mengikat payload error ke variabel immutable `e` (atau abaikan dengan `_`) |
| `Some(v)` | Varian `Some` dari `Option` | Mengikat nilai dalam ke variabel immutable `v` (atau abaikan dengan `_`) |
| `None` | Varian `None` dari `Option` | Tidak ada |
| Literal | Nilai persis `int`, `float`, `str`, atau `bool` (`bool` dibedakan dari `int`) | Tidak ada |
| `_` | Wildcard penangkap semua kasus | Tidak ada |

### Lengan Ekspresi dan Nilai Kembalian

```djong
fn describe_code(code: int) -> str {
    return match code {
        200 => "OK",
        404 => "Not Found",
        _ => "Other",
    }
}
```

### Mencocokkan `Result` dan `Option` dengan Lengan Blok

Lengan `match` dapat berupa satu ekspresi atau blok multi-pernyataan `{ ... }`. Binding yang diperkenalkan oleh `Ok(val)`, `Err(msg)`, atau `Some(n)` hanya berlaku pada scope lengan tersebut dan bersifat immutable.

```djong
match safe_div(10, 0) {
    Ok(val) => print("Hasil:", val),
    Err(msg) => {
        let note = "ditangani: " + msg
        print("Error:", note)
    },
}

match find_positive(7) {
    Some(n) => print("Ditemukan:", n),
    None => print("Kosong"),
}
```

## Analisis Statis dengan `TypeChecker` (`djonglang check`)

Jalankan pemeriksaan statis sebelum mengeksekusi atau melakukan build program:

```bash
python -m djonglang.cli check examples/match_and_import.djong
```

`TypeChecker` menjalankan pemeriksaan dua tahap pada AST (termasuk deklarasi yang dimuat melalui pernyataan `import` relatif):

1. **Pemeriksaan immutability**: Menandai setiap percobaan pengubahan variabel `let` (memerlukan `let mut`) serta penugasan ke variabel yang belum dideklarasikan.
2. **Konsistensi tipe variabel**: Memverifikasi anotasi tipe eksplisit terhadap nilai inisialisasi dan mencegah pengubahan variabel `let mut` ke tipe berbeda.
3. **Jumlah dan tipe argumen fungsi**: Memverifikasi jumlah argumen pemanggilan fungsi dan mencocokkan tipe parameter beranotasi dengan tipe argumen yang diinferensi.
4. **Verifikasi tipe kembalian**: Memeriksa ekspresi `return` terhadap anotasi `-> type` milik fungsi.
5. **Validasi struct dan field**: Menolak nama struct yang tidak dikenal, field yang tidak ada pada inisialisasi atau akses titik, serta ketidakcocokan tipe field.
6. **Pemeriksaan lengan `match`**: Memeriksa seluruh lengan `match` dengan binding pola immutable ber-scope dan menyimpulkan tipe kembalian terpadu bila semua lengan cocok.

Jika semua pemeriksaan lolos, `djonglang check` keluar dengan status `0`:

```text
[DjongLang] Syntax & Type Check OK: examples/match_and_import.djong
```

Jika ditemukan kesalahan, setiap diagnostik dicetak dengan awalan `[DjongLang] Type/Safety Error:` dan perintah keluar dengan status `1`.
