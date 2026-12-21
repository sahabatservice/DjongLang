**Languages:** **English** | [Bahasa Indonesia](./README.id.md)

![DjongLang Logo](./assets/djonglang-logo.svg)

# DjongLang (`.djong`) v0.1.0

**Zero-Dependency, Immutable-by-Default Programming Language with Interpreter, REPL, and Multi-Target Transpiler (JS & Python)**

`DjongLang` combines the ergonomic readability of Go/Python with Rust-inspired safety (`let` immutable by default, explicit `let mut`, `Ok`/`Err`, `Some`/`None`, and `struct` records) — implemented with **0 external dependencies**.

## Example (`examples/hello.djong`)

```text
fn greet(name: str) -> str {
    return "Halo, " + name + "!"
}

fn main() {
    let vessel = "Djong Nusantara"
    let mut knots = 12
    knots = knots + 4
    print(greet(vessel))
    print("Speed: " + str(knots) + " knots")
}
```

## CLI Usage

```bash
python -m djonglang.cli run examples/hello.djong
python -m djonglang.cli check examples/structs_and_result.djong
python -m djonglang.cli build examples/hello.djong --target js
python -m djonglang.cli repl
python -m djonglang.cli test
```

## License

MIT
