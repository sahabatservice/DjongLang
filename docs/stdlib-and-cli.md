**Languages:** **English** | [Bahasa Indonesia](./id/stdlib-and-cli.md)

# Standard Library & CLI

DjongLang v0.2.0 ships with a built-in standard library (zero external packages), a 7-command CLI (`djonglang`), and a ready-to-install VS Code language extension.

## Built-in Standard Library Functions

All 26 built-ins are preloaded into the global immutable scope of every `.djong` program and REPL session.

### Core, Math, and Collections

| Function | Signature | Description |
| --- | --- | --- |
| `print` | `print(v1, v2, ...)` | Formats and writes space-separated values to stdout |
| `len` | `len(x) -> int` | Returns the length of a string, list, or map |
| `str` | `str(x) -> str` | Converts any value to its DjongLang string representation (`true`/`false` for bools) |
| `int` | `int(x) -> int` | Converts a numeric value or numeric string to an integer |
| `float` | `float(x) -> float` | Converts a numeric value or numeric string to a floating-point number |
| `abs` | `abs(x)` | Returns the absolute value of an `int` or `float` |
| `min` | `min(a, b)` | Returns the smaller of `a` and `b` |
| `max` | `max(a, b)` | Returns the larger of `a` and `b` |
| `range` | `range(stop)` or `range(start, stop[, step]) -> list` | Generates a list of integers for iteration |
| `push` | `push(list, item) -> list` | Appends `item` to `list` in place and returns the list |
| `keys` | `keys(map) -> list` | Returns a list of all keys in `map` |
| `type_of` | `type_of(x) -> str` | Returns the struct type name for struct instances, or the runtime type name |

### `Result` and `Option` Safety

| Function / Value | Signature | Description |
| --- | --- | --- |
| `Ok` | `Ok(v)` | Constructs a successful `Result` containing `v` |
| `Err` | `Err(e)` | Constructs a failed `Result` containing error value `e` |
| `Some` | `Some(v)` | Constructs a present `Option` containing `v` |
| `None` | `None` | Constant representing an empty `Option` |
| `is_ok` | `is_ok(r) -> bool` | Returns `true` if `r` is `Ok(...)` |
| `is_err` | `is_err(r) -> bool` | Returns `true` if `r` is `Err(...)` |
| `is_some` | `is_some(o) -> bool` | Returns `true` if `o` is `Some(...)` |
| `is_none` | `is_none(o) -> bool` | Returns `true` if `o` is `None` |
| `unwrap_or` | `unwrap_or(box, fallback)` | Returns inner value of `Ok`/`Some`, otherwise returns `fallback` |

### JSON, Cryptography, and File I/O

| Function | Signature | Description |
| --- | --- | --- |
| `json_encode` | `json_encode(v) -> str` | Serializes a DjongLang value to a JSON string |
| `json_decode` | `json_decode(s) -> Result` | Parses a JSON string and returns `Ok(value)` or `Err(msg)` |
| `sha256` | `sha256(s) -> str` | Computes the lowercase hexadecimal SHA-256 digest of `s` |
| `read_file` | `read_file(path) -> Result` | Reads UTF-8 text from `path`, returning `Ok(content)` or `Err(msg)` |
| `write_file` | `write_file(path, content) -> Result` | Writes UTF-8 text to `path`, returning `Ok(true)` |

### Quick Stdlib Example

```djong
fn main() {
    let payload = json_encode({"lang": "DjongLang", "version": "0.2.0"})
    print("JSON:", payload)
    print("SHA-256:", sha256(payload))

    match json_decode(payload) {
        Ok(data) => print("Decoded lang:", data["lang"]),
        Err(err) => print("Decode error:", err),
    }

    match read_file("examples/hello.djong") {
        Ok(text) => print("Bytes read:", len(text)),
        Err(err) => print("Read failed:", err),
    }
}
```

---

## CLI Commands

Invoke the CLI via `djonglang <command>` (after `pip install -e .`) or directly with `python -m djonglang.cli <command>` without installation.

| Command | Usage | Behavior |
| --- | --- | --- |
| `run` | `djonglang run <file.djong>` | Parses and executes `<file.djong>`, resolving relative `import` statements and invoking `main()` if defined |
| `repl` | `djonglang repl` | Starts an interactive DjongLang v0.2.0 REPL (`exit` or `quit` to leave) |
| `check` | `djonglang check <file.djong>` | Runs the parser and static `TypeChecker` across the file and its imports; exits `0` on success or `1` on diagnostics |
| `fmt` | `djonglang fmt <file.djong> [--check]` | Formats `<file.djong>` in place with canonical indentation and spacing; `--check` verifies formatting without modifying the file |
| `build` | `djonglang build <file.djong> [--target js\|py\|c] [-o out_file]` | Transpiles `.djong` to `.mjs` (default `js`), `.py`, or `.c` |
| `info` | `djonglang info` | Prints the DjongLang version and host Python / OS / architecture diagnostics |
| `test` | `djonglang test` | Runs the built-in `unittest` suite under `tests/` |

---

## VS Code Extension Installation

The repository includes a TextMate grammar and language configuration for `.djong` files in `editors/vscode-djonglang`.

### Windows (PowerShell)

```powershell
Copy-Item -Recurse -Force editors/vscode-djonglang "$HOME/.vscode/extensions/djonglang-vscode"
```

### macOS and Linux

```bash
cp -r editors/vscode-djonglang ~/.vscode/extensions/djonglang-vscode
```

Reload VS Code (`Developer: Reload Window`) to enable syntax highlighting, comment toggling (`//`), and bracket auto-closing for `.djong` files.
