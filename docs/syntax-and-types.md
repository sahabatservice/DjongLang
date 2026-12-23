**Languages:** **English** | [Bahasa Indonesia](./id/syntax-and-types.md)

# Syntax & Types

DjongLang (v0.2.0) uses brace-delimited blocks, newline-terminated statements (semicolons are optional), and single-line comments starting with `//`. Variable bindings are immutable by default, while type annotations are optional for local bindings and supported on variables, function parameters, return types, and struct fields.

## Bindings: `let` vs `let mut`

Every variable declared with `let` is immutable. Attempting to reassign an immutable binding is rejected both statically by `djonglang check` and at runtime by the interpreter. Declare mutable state explicitly with `let mut`.

```djong
let app_name = "DjongLang"
let max_retries: int = 3

let mut attempts: int = 0
attempts = attempts + 1
```

Reassigning an immutable variable produces an error:

```djong
let limit = 10
limit = 20 // Error: Cannot reassign immutable variable 'limit'. Declare it with 'let mut limit = ...'.
```

## Primitive Types

| Type | Description | Example Literals |
| --- | --- | --- |
| `int` | Signed arbitrary-precision integer (64-bit `long long` in C11 target) | `0`, `42`, `-15` |
| `float` | IEEE 754 floating-point number (`double` in C11 target) | `3.14`, `-0.5` |
| `str` | UTF-8 string literal delimited by double quotes | `"Djong Nusantara"`, `""` |
| `bool` | Boolean truth value | `true`, `false` |

### Operators

- Arithmetic: `+`, `-`, `*`, `/`, `%`, unary `-`
- Comparison: `==`, `!=`, `<`, `<=`, `>`, `>=`
- Logical: `and`, `or`, `not`
- String concatenation: `+` concatenates strings when either operand is a `str` (or convert explicitly with `str(val)`).

## Collections: Lists and Maps

### Lists

Lists hold ordered elements accessed by zero-based index. Use `len()` for length and `push(list, item)` to append an item.

```djong
let ports = [80, 443, 8080]
print(ports[0])       // 80
print(len(ports))     // 3

push(ports, 8443)
ports[1] = 4443
print(ports)          // [80, 4443, 8080, 8443]
```

### Maps

Maps store key-value pairs using `{"key": value}` syntax. Keys can be read via bracket indexing (`m["key"]`) or dot field access (`m.key`), and enumerated with `keys(m)`.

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

## Functions (`fn`)

Functions are declared with `fn`, optional parameter type annotations, and an optional return type (`-> type`). Parameters are immutable inside the function body. If a top-level `fn main()` is defined, the interpreter invokes it automatically after top-level statements finish.

```djong
fn add(a: int, b: int) -> int {
    return a + b
}

fn greet(name: str) -> str {
    return "Hello, " + name + "!"
}

fn main() {
    print(greet("Crew"))
    print("Sum:", add(12, 30))
}
```

## Structs (`struct`)

Structs define named record types with typed fields. Instances are constructed with `StructName { field: expr, ... }` and fields are accessed or updated via dot notation.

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
    print("Updated capacity:", vessel.capacity)
}
```

## Control Flow

### `if` / `else`

Conditions do not require parentheses and bodies are enclosed in braces `{ ... }`.

```djong
let score = 85

if score >= 90 {
    print("Grade A")
} else {
    if score >= 75 {
        print("Grade B")
    } else {
        print("Grade C")
    }
}
```

### `while` Loops

```djong
let mut count = 0
while count < 5 {
    print("count =", count)
    count = count + 1
}
```

### `for ... in` Loops

`for` iterates over any list or `range(...)` sequence. The loop variable is immutable within each iteration.

```djong
for i in range(0, 5) {
    print("i =", i)
}

let items = ["alpha", "beta", "gamma"]
for item in items {
    print("item:", item)
}
```

### `break` and `continue`

Both `while` and `for` loops support `break` (exit loop immediately) and `continue` (skip to the next iteration).

```djong
for n in range(0, 10) {
    if n % 2 == 0 {
        continue
    }
    if n > 7 {
        break
    }
    print("odd:", n) // 1, 3, 5, 7
}
```
