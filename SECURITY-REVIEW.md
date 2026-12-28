# Security review

## Finding

- **Severity:** High
- **Location:** `agi_core/tools/execution_toolkit.py`
- **Issue:** The original implementation passed caller-provided text to `eval()` with the full Python built-ins, allowing arbitrary code execution in the host process. Impact depends on an application passing untrusted input to this method.
- **Remediation:** Replaced unrestricted evaluation with an AST-based evaluator limited to literals and arithmetic operators, with expression-depth, complexity, input-size, and result-size bounds. Unsupported constructs (including imports, function calls, and attribute access) are rejected.
- **Residual risk:** This is a bounded expression calculator, not a Python sandbox. Callers must not treat it as a general-purpose code execution interface.
