**Languages:** **English** | [Bahasa Indonesia](./id/pattern-matching-and-safety.md)

# Pattern Matching & Safety

DjongLang avoids uncaught null-pointer and exception-driven control flow by providing Rust-inspired `Result` (`Ok`/`Err`) and `Option` (`Some`/`None`) containers, expressive `match` expressions, and a static `TypeChecker` invoked through `djonglang check`.

## `Result`: `Ok(v)` and `Err(e)`

Functions that can fail return `Ok(value)` on success or `Err(error)` on failure. Built-in I/O and parsing functions such as `read_file`, `write_file`, and `json_decode` also return `Result` values.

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

## `Option`: `Some(v)` and `None`

Use `Some(value)` when a value is present and `None` when it is absent. Inspect options with `is_some(opt)`, `is_none(opt)`, `unwrap_or`, or `match`.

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

## Safe Extraction with `unwrap_or`

`unwrap_or(container, fallback)` returns the inner value for `Ok(v)` or `Some(v)`, and returns `fallback` for `Err(e)` or `None`.

```djong
let ok_val = unwrap_or(safe_div(100, 4), 0)    // 25.0
let err_val = unwrap_or(safe_div(100, 0), -1)  // -1
let opt_val = unwrap_or(find_positive(-1), 42) // 42
```

## `match` Expressions

`match` evaluates a subject against ordered pattern arms and executes the first matching arm. `match` is an expression, so its result can be assigned to a variable or returned from a function.

### Supported Patterns

| Pattern | Matches | Binding |
| --- | --- | --- |
| `Ok(v)` | `Ok` variant of `Result` | Binds inner value to immutable `v` (or ignores if `_`) |
| `Err(e)` | `Err` variant of `Result` | Binds error payload to immutable `e` (or ignores if `_`) |
| `Some(v)` | `Some` variant of `Option` | Binds inner value to immutable `v` (or ignores if `_`) |
| `None` | `None` variant of `Option` | None |
| Literal | Exact `int`, `float`, `str`, or `bool` (`bool` is distinct from `int`) | None |
| `_` | Wildcard catch-all | None |

### Expression Arms and Returning Values

```djong
fn describe_code(code: int) -> str {
    return match code {
        200 => "OK",
        404 => "Not Found",
        _ => "Other",
    }
}
```

### Matching `Result` and `Option` with Block Arms

Arms can be single expressions or multi-statement `{ ... }` blocks. Bindings introduced by `Ok(val)`, `Err(msg)`, or `Some(n)` are scoped to their arm and immutable.

```djong
match safe_div(10, 0) {
    Ok(val) => print("Result:", val),
    Err(msg) => {
        let note = "handled: " + msg
        print("Error:", note)
    },
}

match find_positive(7) {
    Some(n) => print("Found:", n),
    None => print("Empty"),
}
```

## Static Analysis with `TypeChecker` (`djonglang check`)

Run the static checker before executing or building a program:

```bash
python -m djonglang.cli check examples/match_and_import.djong
```

`TypeChecker` performs a two-pass check over the parsed AST (including declarations brought in via relative `import` statements):

1. **Immutability checks**: Flags any reassignment to a `let` variable (requires `let mut`) and assignments to undeclared variables.
2. **Variable type consistency**: Verifies explicit type annotations against initializer expressions and prevents reassigning a `let mut` variable to a different type.
3. **Function arity and argument types**: Verifies call argument counts and checks annotated parameter types against inferred argument types.
4. **Return type verification**: Checks `return` expressions against the enclosing function's `-> type` annotation.
5. **Struct and field validation**: Rejects unknown struct names, unknown fields in struct literals or dot access, and mismatched field value types.
6. **Match arm checking**: Type-checks all `match` arms with scoped immutable pattern bindings and infers a unified return type when all arms agree.

When all checks pass, `djonglang check` exits with status `0`:

```text
[DjongLang] Syntax & Type Check OK: examples/match_and_import.djong
```

If any check fails, each diagnostic is printed with a `[DjongLang] Type/Safety Error:` prefix and the command exits with status `1`.
