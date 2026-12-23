**Languages:** **English** | [Bahasa Indonesia](./id/modules-and-imports.md)

# Modules & Imports

DjongLang v0.2.0 supports splitting programs across multiple `.djong` files using the `import` statement. Imported modules share their top-level constants, `struct` definitions, and functions with the importing scope while protecting against circular dependencies and accidental execution of library entry points.

## Syntax

Place `import` statements at the top of a `.djong` file with a quoted relative path:

```djong
import "math_lib.djong"
```

Subdirectory paths work the same way:

```djong
import "lib/vectors.djong"
```

## Relative Path Resolution

When executing `import "<path>"`, DjongLang resolves the target file in the following order:

1. Relative to the directory containing the currently executing `.djong` file (`source_path.parent / path`).
2. Fallback relative to the current working directory (`cwd / path`) when running from the REPL or inline source without a file path.

If neither path exists, execution fails with `Import file not found: <path>`.

## Example: Library and Consumer

Create a helper module `examples/math_lib.djong`:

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
    print("Standalone self-test for math_lib")
}
```

Import and use it from `examples/match_and_import.djong`:

```djong
import "math_lib.djong"

fn main() {
    print("Math lib version:", MATH_VERSION)
    let v = Vec2 { x: 3, y: 4 }
    print("Norm squared:", square(v.x) + square(v.y))

    match safe_div(20, 4) {
        Ok(val) => print("OK:", val),
        Err(msg) => print("ERR:", msg),
    }
}
```

## Skipping Imported `main()`

When a file is loaded through `import`, the interpreter explicitly skips any top-level `fn main()` declared inside the imported module. This guarantees two properties:

- An imported module's `main()` never auto-executes during import.
- An imported module's `main()` never overwrites the entry file's own `main()` function.

Library authors can therefore keep a standalone `fn main()` inside a helper module for direct execution via `djonglang run examples/math_lib.djong` without affecting callers that import it.

## Circular and Duplicate Import Protection

The interpreter tracks both currently loading modules (`_loading_modules`) and already loaded modules (`_loaded_modules`) by resolved canonical path:

- **Duplicate imports**: If module `a.djong` and module `b.djong` both import `shared.djong`, `shared.djong` is evaluated once.
- **Circular imports**: If `a.djong` imports `b.djong` and `b.djong` imports `a.djong`, the second import is detected as already in progress and safely skipped instead of causing infinite recursion.

## Static Checking Across Imports

`djonglang check` also resolves relative `import` statements during its first declaration-collection pass (with duplicate/cycle tracking). Struct schemas and function signatures declared in imported modules are visible to `TypeChecker` when validating the importing file:

```bash
python -m djonglang.cli check examples/match_and_import.djong
```
