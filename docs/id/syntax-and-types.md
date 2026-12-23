**Bahasa:** [English](../syntax-and-types.md) | **Bahasa Indonesia**

# Sintaks & Tipe Data

DjongLang (v0.2.0) menggunakan blok kurung kurawal `{ ... }`, pernyataan yang diakhiri baris baru (titik koma bersifat opsional), serta komentar satu baris dengan `//`. Binding variabel bersifat immutable secara default, sementara anotasi tipe bersifat opsional pada binding lokal dan didukung pada variabel, parameter fungsi, tipe kembalian, serta field struct.

## Binding: `let` vs `let mut`

Setiap variabel yang dideklarasikan dengan `let` bersifat immutable. Percobaan mengubah nilai binding immutable akan ditolak baik secara statis oleh `djonglang check` maupun saat runtime oleh interpreter. Deklarasikan state yang dapat berubah secara eksplisit menggunakan `let mut`.

```djong
let app_name = "DjongLang"
let max_retries: int = 3

let mut attempts: int = 0
attempts = attempts + 1
```

Mengubah nilai variabel immutable menghasilkan error:

```djong
let limit = 10
limit = 20 // Error: Cannot reassign immutable variable 'limit'. Declare it with 'let mut limit = ...'.
```

## Tipe Primitif

| Tipe | Deskripsi | Contoh Literal |
| --- | --- | --- |
| `int` | Bilangan bulat bertanda (`long long` 64-bit pada target C11) | `0`, `42`, `-15` |
| `float` | Bilangan desimal IEEE 754 (`double` pada target C11) | `3.14`, `-0.5` |
| `str` | String UTF-8 yang diapit tanda kutip ganda | `"Djong Nusantara"`, `""` |
| `bool` | Nilai kebenaran boolean | `true`, `false` |

### Operator

- Aritmatika: `+`, `-`, `*`, `/`, `%`, unary `-`
- Perbandingan: `==`, `!=`, `<`, `<=`, `>`, `>=`
- Logika: `and`, `or`, `not`
- Penggabungan string: `+` menggabungkan string jika salah satu operand bertipe `str` (atau konversi eksplisit dengan `str(val)`).

## Koleksi: List dan Map

### List

List menyimpan elemen berurutan yang diakses dengan indeks berbasis nol. Gunakan `len()` untuk panjang list dan `push(list, item)` untuk menambahkan elemen.

```djong
let ports = [80, 443, 8080]
print(ports[0])       // 80
print(len(ports))     // 3

push(ports, 8443)
ports[1] = 4443
print(ports)          // [80, 4443, 8080, 8443]
```

### Map

Map menyimpan pasangan kunci-nilai dengan sintaks `{"key": value}`. Nilai dapat dibaca menggunakan indeks kurung siku (`m["key"]`) atau akses titik (`m.key`), dan daftar kuncinya diambil dengan `keys(m)`.

```djong
let config = {
    "host": "127.0.0.1",
    "port": 8080,
}

print(config["host"]) // 127.0.0.1
print(config.port)    // 8080
config["port"] = 9090
print(keys(config))   // ['host', 'port']
```

## Fungsi (`fn`)

Fungsi dideklarasikan dengan `fn`, anotasi tipe parameter opsional, dan tipe kembalian opsional (`-> type`). Parameter bersifat immutable di dalam tubuh fungsi. Jika `fn main()` didefinisikan pada level atas, interpreter akan memanggilnya secara otomatis setelah pernyataan level atas selesai dieksekusi.

```djong
fn add(a: int, b: int) -> int {
    return a + b
}

fn greet(name: str) -> str {
    return "Halo, " + name + "!"
}

fn main() {
    print(greet("Kru"))
    print("Jumlah:", add(12, 30))
}
```

## Struct (`struct`)

Struct mendefinisikan tipe rekaman bernama dengan field bertipe. Instance dibuat dengan sintaks `NamaStruct { field: expr, ... }` dan field diakses atau diperbarui melalui notasi titik.

```djong
struct Ship {
    name: str,
    capacity: int,
}

fn main() {
    let vessel = Ship { name: "Djong Agung", capacity: 600 }
    print(vessel.name, vessel.capacity)
    print(type_of(vessel)) // Ship

    vessel.capacity = 650
    print("Kapasitas baru:", vessel.capacity)
}
```

## Alur Kontrol

### `if` / `else`

Kondisi tidak memerlukan tanda kurung dan blok kode diapit kurung kurawal `{ ... }`.

```djong
let score = 85

if score >= 90 {
    print("Nilai A")
} else {
    if score >= 75 {
        print("Nilai B")
    } else {
        print("Nilai C")
    }
}
```

### Perulangan `while`

```djong
let mut count = 0
while count < 5 {
    print("count =", count)
    count = count + 1
}
```

### Perulangan `for ... in`

`for` mengiterasi list atau deret `range(...)`. Variabel iterasi bersifat immutable di dalam setiap putaran.

```djong
for i in range(0, 5) {
    print("i =", i)
}

let items = ["alpha", "beta", "gamma"]
for item in items {
    print("item:", item)
}
```

### `break` dan `continue`

Perulangan `while` dan `for` mendukung `break` (keluar dari perulangan) dan `continue` (lanjut ke iterasi berikutnya).

```djong
for n in range(0, 10) {
    if n % 2 == 0 {
        continue
    }
    if n > 7 {
        break
    }
    print("ganjil:", n) // 1, 3, 5, 7
}
```
