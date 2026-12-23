**Languages:** **English** | [Bahasa Indonesia](./id/transpiler-and-targets.md)

# Transpiler & Targets

DjongLang includes a zero-dependency multi-target transpiler (`djonglang build`) that translates `.djong` ASTs into standalone JavaScript (Node.js), Python 3, or ISO C11 source code, plus a browser playground for client-side execution.

## Build Command Overview

```bash
python -m djonglang.cli build <file.djong> --target <js|py|c> [-o <out_file>]
```

| Target Flag | Language | Default Output Extension | Runtime / Compiler |
| --- | --- | --- | --- |
| `--target js` | JavaScript (ES module) | `.mjs` | Node.js (`node`) |
| `--target py` | Python 3 | `.py` | Python 3 (`python` / `python3`) |
| `--target c` | ISO C11 | `.c` | `gcc` or `clang` |

If `-o` / `--out` is omitted, the transpiler writes beside the input file using the default extension for the selected target.

---

## JavaScript Target (`--target js`)

Transpile a `.djong` program to a self-contained Node.js `.mjs` file:

```bash
python -m djonglang.cli build examples/hello.djong --target js -o dist/hello.mjs
node dist/hello.mjs
```

Key code generation mappings:

- Immutable `let` emits `const`; mutable `let mut` emits `let`.
- Operators `and`, `or`, `not`, `==`, `!=` emit `&&`, `||`, `!`, `===`, `!==`.
- Built-ins `print`, `str`, and `len` lower to `console.log(...)`, `String(...)`, and `(...).length`.
- Minimal inline runtime helpers (`Ok`, `Err`, `Some`, `None`, `is_ok`, `is_err`, `unwrap_or`, `range`) are prepended automatically.
- If `fn main()` is defined, a trailing `main();` call is emitted.

---

## Python 3 Target (`--target py`)

Transpile a `.djong` program to standard Python 3:

```bash
python -m djonglang.cli build examples/structs_and_result.djong --target py -o dist/structs_and_result.py
python dist/structs_and_result.py
```

Key code generation mappings:

- Functions (`fn`) emit `def` declarations; structs lower to Python dictionaries with string keys.
- Inline runtime helpers (`Ok`, `Err`, `Some`, `None_`, `is_ok`, `unwrap_or`) are included at the top of the generated module.
- If `fn main()` is defined, an `if __name__ == "__main__": main()` entry guard is emitted.

---

## ISO C11 Target (`--target c`)

Transpile numeric and struct-oriented `.djong` programs to portable ISO C11 and compile to a native executable:

```bash
python -m djonglang.cli build examples/fibonacci.djong --target c -o dist/fibonacci.c
```

### Compiling with `gcc`

```bash
gcc -std=c11 -O2 dist/fibonacci.c -o dist/fibonacci
./dist/fibonacci
```

### Compiling with `clang`

```bash
clang -std=c11 -O2 dist/fibonacci.c -o dist/fibonacci
./dist/fibonacci
```

### Type Mapping (DjongLang to C11)

| DjongLang Type | Generated C11 Type |
| --- | --- |
| `int` | `long long` |
| `float` | `double` |
| `bool` | `bool` (`<stdbool.h>`) |
| `str` | `const char*` |
| `struct Name` | `typedef struct { ... } Name;` |

Additional C11 code generation details:

- Immutable `let` declarations emit `const`-qualified locals.
- `for i in range(a, b)` lowers to `for (long long i = a; i < b; i++)`.
- `fn main()` is emitted as `int main(void)` returning `0`.
- Single-argument `print(...)` lowers to `printf("%s\n", ...)` for string literals and `printf("%lld\n", (long long)(...))` for numeric expressions.

---

## Browser Playground

The documentation site ships a self-contained [Browser Playground](./playground.html) (`playground.html`) that runs `.djong` code directly in the browser without a backend server.

- Transpiles `.djong` syntax (`let`, `let mut`, `fn`, `for ... in`, `if`, `while`) to JavaScript client-side while preserving `let` vs `let mut` semantics.
- Provides browser-side implementations of `print`, `str`, `len`, `Ok`, `Err`, `Some`, `None`, `is_ok`, `is_err`, `unwrap_or`, and `range`.
- Captures all `print(...)` output into the output pane alongside runtime error messages.
