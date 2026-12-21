**Bahasa:** [English](./README.md) | **Bahasa Indonesia**

![DjongLang Logo](./assets/djonglang-logo.svg)

# DjongLang (`.djong`) v0.1.0

**Bahasa Pemrograman Zero-Dependency, Immutable-by-Default dengan Interpreter, REPL, dan Transpiler Multi-Target (JS & Python)**

`DjongLang` menggabungkan sintaks ringkas ala Go/Python dengan keamanan ala Rust (`let` immutable secara default, `let mut` eksplisit, `Ok`/`Err`, `Some`/`None`, dan `struct`) — dibangun dengan **0 external dependencies**.

## Penggunaan CLI

```bash
python -m djonglang.cli run examples/hello.djong
python -m djonglang.cli check examples/structs_and_result.djong
python -m djonglang.cli build examples/hello.djong --target js
python -m djonglang.cli repl
python -m djonglang.cli test
```

## Lisensi

MIT
