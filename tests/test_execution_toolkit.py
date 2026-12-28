import importlib.util
from pathlib import Path
import unittest


_MODULE_PATH = Path(__file__).parents[1] / "agi_core" / "tools" / "execution_toolkit.py"
_SPEC = importlib.util.spec_from_file_location("execution_toolkit", _MODULE_PATH)
_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)
ExecutionToolkit = _MODULE.ExecutionToolkit


class ExecutionToolkitTests(unittest.TestCase):
    def test_evaluates_safe_expressions(self):
        toolkit = ExecutionToolkit()

        self.assertEqual(toolkit.execute_python_snippet("(2 + 3) * 4"), 20)
        self.assertEqual(toolkit.execute_python_snippet("[1, 2, 3]"), [1, 2, 3])

    def test_rejects_arbitrary_code_and_does_not_record_it(self):
        toolkit = ExecutionToolkit()

        with self.assertRaisesRegex(ValueError, "unsupported expression"):
            toolkit.execute_python_snippet("__import__('os').getcwd()")

        self.assertEqual(toolkit.history, [])

    def test_rejects_excessive_results(self):
        toolkit = ExecutionToolkit()

        with self.assertRaisesRegex(ValueError, "size limit"):
            toolkit.execute_python_snippet("'x' * 10001")

        with self.assertRaisesRegex(ValueError, "exponent exceeds"):
            toolkit.execute_python_snippet("2 ** 1025")

    def test_rejects_oversized_snippets(self):
        toolkit = ExecutionToolkit()

        with self.assertRaisesRegex(ValueError, "snippet exceeds"):
            toolkit.execute_python_snippet(" " * 10001)


if __name__ == "__main__":
    unittest.main()
