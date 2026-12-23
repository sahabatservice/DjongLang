"""Unit tests for DjongLang lexer, parser, interpreter, immutability, structs, Result/Option, and transpiler."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from djonglang import __version__
from djonglang.cli import main as cli_main
from djonglang.formatter import format_source
from djonglang.interpreter import DjongRuntimeError, Interpreter
from djonglang.transpiler import transpile
from djonglang.typechecker import check_source


class TestDjongLang(unittest.TestCase):
    def _eval_lines(self, src: str) -> list[str]:
        out: list[str] = []
        Interpreter(stdout=out.append).run(src)
        return out

    def test_immutability_enforced_by_default(self) -> None:
        with self.assertRaises(DjongRuntimeError):
            self._eval_lines("let x = 10\nx = 20")

        lines = self._eval_lines("let mut x = 10\nx = x + 5\nprint(x)")
        self.assertEqual(lines, ["15"])

    def test_functions_recursion_and_loops(self) -> None:
        src = """
        fn fib(n: int) -> int {
            if n <= 1 { return n }
            return fib(n - 1) + fib(n - 2)
        }
        fn main() {
            let mut sum = 0
            for i in range(0, 7) {
                sum = sum + fib(i)
            }
            print(sum)
        }
        """
        self.assertEqual(self._eval_lines(src), ["20"])

    def test_structs_result_option_and_crypto(self) -> None:
        src = """
        struct Ship { name: str, speed: int }
        fn safe_div(a: int, b: int) {
            if b == 0 { return Err("zero") }
            return Ok(a / b)
        }
        fn main() {
            let s = Ship { name: "Pinisi", speed: 15 }
            print(s.name, s.speed)
            print(is_ok(safe_div(10, 2)), unwrap_or(safe_div(10, 0), -1))
            print(is_some(Some(42)), unwrap_or(None, 99))
            print(len(sha256("djong")))
        }
        """
        self.assertEqual(self._eval_lines(src), ["Pinisi 15", "true -1", "true 99", "64"])

    def test_transpile_to_js_and_python(self) -> None:
        src = Path("examples/hello.djong").read_text(encoding="utf-8")
        js_code = transpile(src, target="js")
        py_code = transpile(src, target="py")
        self.assertIn("function greet(name)", js_code)
        self.assertIn("def greet(name):", py_code)

        # If Node.js is installed, execute the transpiled JS and verify output
        if shutil.which("node"):
            with tempfile.TemporaryDirectory() as tmp:
                js_file = Path(tmp) / "hello.mjs"
                js_file.write_text(js_code, encoding="utf-8")
                r = subprocess.run(["node", str(js_file)], capture_output=True, text=True, check=True)
                self.assertIn("Halo, Djong Nusantara!", r.stdout)
                self.assertIn("Speed: 16 knots", r.stdout)

    def test_static_typechecker_and_c_transpiler(self) -> None:
        # Static checker catches immutability & type errors before runtime
        errs_imm = check_source("let x: int = 5\nx = 10")
        self.assertTrue(any("immutable" in e.message for e in errs_imm))

        errs_type = check_source('let x: int = "wrong"')
        self.assertTrue(any("declared as int" in e.message for e in errs_type))

        errs_ok = check_source(Path("examples/hello.djong").read_text(encoding="utf-8"))
        self.assertEqual(errs_ok, [])

        # C11 transpiler emits valid C struct, function, and main()
        c_code = transpile(Path("examples/fibonacci.djong").read_text(encoding="utf-8"), target="c")
        self.assertIn("#include <stdio.h>", c_code)
        self.assertIn("long long fib(long long n)", c_code)
        self.assertIn("int main(void)", c_code)

    def test_version_is_0_2_0(self) -> None:
        self.assertEqual(__version__, "0.2.0")

    def test_match_result_option_literals_and_wildcard(self) -> None:
        src = """
        fn safe_div(a: int, b: int) {
            if b == 0 { return Err("zero") }
            return Ok(a / b)
        }
        fn classify(x) {
            return match x {
                true => "bool-true",
                false => "bool-false",
                1 => "int-one",
                "hi" => "str-hi",
                _ => "other",
            }
        }
        fn main() {
            match safe_div(10, 2) {
                Ok(v) => print("OK:", v),
                Err(e) => print("ERR:", e),
                _ => print("other"),
            }
            match safe_div(10, 0) {
                Ok(v) => print("OK:", v),
                Err(e) => {
                    let msg = "failed:" + e
                    print(msg)
                },
            }
            match Some(42) {
                Some(n) => print("SOME:", n),
                None => print("NONE"),
            }
            match None {
                Some(n) => print("SOME:", n),
                None => print("NONE"),
            }
            print(classify(true), classify(1), classify("hi"), classify(99))
        }
        """
        self.assertEqual(
            self._eval_lines(src),
            [
                "OK: 5.0",
                "failed:zero",
                "SOME: 42",
                "NONE",
                "bool-true int-one str-hi other",
            ],
        )

    def test_import_relative_and_circular_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            # Module A and Module B import each other (circular)
            mod_a = tmp_dir / "a.djong"
            mod_b = tmp_dir / "b.djong"
            entry = tmp_dir / "entry.djong"

            mod_a.write_text(
                'import "b.djong"\n'
                "let FACTOR = 3\n"
                "struct Box { val: int }\n"
                "fn triple(x: int) -> int { return x * FACTOR }\n"
                'fn main() { print("SHOULD_NOT_RUN") }\n',
                encoding="utf-8",
            )
            mod_b.write_text(
                'import "a.djong"\n'
                "fn inc(x: int) -> int { return x + 1 }\n",
                encoding="utf-8",
            )
            entry.write_text(
                'import "a.djong"\n'
                "fn main() {\n"
                "    let b = Box { val: inc(4) }\n"
                "    print(triple(b.val))\n"
                "}\n",
                encoding="utf-8",
            )

            out: list[str] = []
            Interpreter(stdout=out.append).run(entry.read_text(encoding="utf-8"), source_path=entry)
            self.assertEqual(out, ["15"])

    def test_formatter_and_cli_fmt(self) -> None:
        messy = (
            'import "math_lib.djong"\n'
            "fn add(a:int,b:int)->int{let x=a+b*2\n"
            "match x{1=>print(1),_=>{print(x)}}}\n"
        )
        formatted = format_source(messy)
        expected = (
            'import "math_lib.djong"\n'
            "\n"
            "fn add(a: int, b: int) -> int {\n"
            "    let x = a + b * 2\n"
            "    match x {\n"
            "        1 => print(1),\n"
            "        _ => {\n"
            "            print(x)\n"
            "        },\n"
            "    }\n"
            "}\n"
        )
        self.assertEqual(formatted, expected)
        # Idempotency check
        self.assertEqual(format_source(formatted), formatted)

        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "sample.djong"
            sample.write_text(messy, encoding="utf-8")
            self.assertEqual(cli_main(["fmt", "--check", str(sample)]), 1)
            self.assertEqual(cli_main(["fmt", str(sample)]), 0)
            self.assertEqual(sample.read_text(encoding="utf-8"), expected)
            self.assertEqual(cli_main(["fmt", "--check", str(sample)]), 0)

    def test_security_import_traversal_recursion_limit_and_c_escaping(self) -> None:
        # 1. Import path traversal and null bytes blocked in both Interpreter and TypeChecker
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            secret = root / "secret.djong"
            secret.write_text('let SECRET = "top"\n', encoding="utf-8")
            sub = root / "app"
            sub.mkdir()
            entry = sub / "main.djong"
            entry.write_text('import "../secret.djong"\n', encoding="utf-8")

            with self.assertRaises(DjongRuntimeError):
                Interpreter().run(entry.read_text(encoding="utf-8"), source_path=entry)

            with self.assertRaises(DjongRuntimeError):
                Interpreter(base_dir=sub).run('import "a\x00b.djong"')

            diags = check_source(entry.read_text(encoding="utf-8"), source_path=entry)
            self.assertTrue(any("escapes project root" in d.message for d in diags))

        # 2. Infinite recursion raises DjongRuntimeError instead of Python RecursionError
        inf_src = """
        fn boom(n: int) -> int {
            return boom(n + 1)
        }
        fn main() {
            boom(0)
        }
        """
        with self.assertRaises(DjongRuntimeError) as ctx:
            Interpreter(max_call_depth=32).run(inf_src)
        self.assertIn("Maximum call depth", str(ctx.exception))

        # 3. C11 transpiler safely escapes quotes, backslashes, control chars, and trigraphs
        c_src = 'fn main() { print("hi\\"\\\\??=\\n") }\n'
        c_out = transpile(c_src, target="c")
        self.assertIn(r'printf("%s\n", "hi\"\\\?\?=\n")', c_out)


if __name__ == "__main__":
    unittest.main()
