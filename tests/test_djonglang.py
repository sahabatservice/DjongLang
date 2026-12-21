"""Unit tests for DjongLang lexer, parser, interpreter, immutability, structs, Result/Option, and transpiler."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
