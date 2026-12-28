from __future__ import annotations

import ast
import json
import operator
from typing import Any, Dict, List, Optional


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _check_result_size(value: Any) -> Any:
    if isinstance(value, (str, bytes, list, tuple, set, dict)) and len(value) > 10_000:
        raise ValueError("expression result exceeds the size limit")
    if isinstance(value, int) and value.bit_length() > 8_192:
        raise ValueError("integer result exceeds the size limit")
    return value


def _evaluate_expression(node: ast.AST, depth: int = 0) -> Any:
    if depth > 64:
        raise ValueError("expression exceeds the nesting limit")

    if isinstance(node, ast.Constant) and (
        node.value is None or isinstance(node.value, (bool, int, float, str, bytes))
    ):
        return _check_result_size(node.value)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        values = [_evaluate_expression(item, depth + 1) for item in node.elts]
        result = values
        if isinstance(node, ast.Tuple):
            result = tuple(values)
        elif isinstance(node, ast.Set):
            result = set(values)
        return _check_result_size(result)
    if isinstance(node, ast.Dict):
        result = {
            _evaluate_expression(key, depth + 1): _evaluate_expression(value, depth + 1)
            for key, value in zip(node.keys, node.values)
        }
        return _check_result_size(result)
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left = _evaluate_expression(node.left, depth + 1)
        right = _evaluate_expression(node.right, depth + 1)
        if isinstance(node.op, ast.Pow) and (
            not isinstance(right, int) or abs(right) > 1_024
        ):
            raise ValueError("exponent exceeds the supported range")
        if isinstance(node.op, ast.Mult):
            sequence, count = (left, right) if isinstance(right, int) else (right, left)
            if isinstance(sequence, (str, bytes, list, tuple)) and isinstance(count, int):
                if len(sequence) * max(0, count) > 10_000:
                    raise ValueError("expression result exceeds the size limit")
        return _check_result_size(_BINARY_OPERATORS[type(node.op)](left, right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        value = _evaluate_expression(node.operand, depth + 1)
        if not isinstance(value, (int, float)):
            raise ValueError("unary operators are supported only for numbers")
        return _check_result_size(_UNARY_OPERATORS[type(node.op)](value))

    raise ValueError(f"unsupported expression element: {type(node).__name__}")


class ToolCall:
    def __init__(self, name: str, arguments: Optional[Dict[str, Any]] = None):
        self.name = name
        self.arguments = arguments or {}

    def to_dict(self):
        return {"name": self.name, "arguments": self.arguments}


class ExecutionToolkit:
    """Ferramentas mínimas de execução e integração com APIs e shell."""

    def __init__(self):
        self.history: List[Dict[str, Any]] = []

    def execute_python_snippet(self, snippet: str) -> Any:
        if not isinstance(snippet, str):
            raise TypeError("snippet must be a string")
        if len(snippet) > 10_000:
            raise ValueError("snippet exceeds the size limit")
        expression = ast.parse(snippet, mode="eval")
        if sum(1 for _ in ast.walk(expression)) > 1_000:
            raise ValueError("expression exceeds the complexity limit")
        result = _evaluate_expression(expression.body)
        self.history.append({"tool": "execute_python_snippet", "result": result})
        return result

    def call_http_get(self, url: str, timeout: int = 10):
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=timeout) as response:
                payload = response.read().decode("utf-8", errors="replace")
                self.history.append({"tool": "call_http_get", "url": url, "status": "ok", "payload": payload})
                return payload
        except Exception as exc:  # pragma: no cover
            self.history.append({"tool": "call_http_get", "url": url, "status": "error", "exception": str(exc)})
            return {"error": str(exc)}

    def call_json_tool(self, tool_name: str, payload: Dict[str, Any]):
        self.history.append({"tool": tool_name, "payload": payload})
        return {"tool": tool_name, "payload": payload}

    def summarize_history(self):
        return json.dumps(self.history, default=str)
