"""Calculator capabilities."""

import operator

from dobby.audio.speech import speak


def _safe_eval(expr):
    """
    Safely evaluate a simple arithmetic expression.
    Supports: +, -, *, / with integer and float operands.
    Does NOT use eval() — prevents code injection.
    """
    import ast

    # Parse the expression into an AST
    tree = ast.parse(expr, mode="eval")

    def _eval_node(node):
        if isinstance(node, ast.Expression):
            return _eval_node(node.body)
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError(f"Unsupported constant: {node.value}")
        elif isinstance(node, ast.BinOp):
            left = _eval_node(node.left)
            right = _eval_node(node.right)
            op_type = type(node.op)
            ops = {
                ast.Add: operator.add,
                ast.Sub: operator.sub,
                ast.Mult: operator.mul,
                ast.Div: operator.truediv,
                ast.FloorDiv: operator.floordiv,
                ast.Mod: operator.mod,
                ast.Pow: operator.pow,
            }
            if op_type not in ops:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")
            return ops[op_type](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = _eval_node(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            elif isinstance(node.op, ast.USub):
                return -operand
            raise ValueError("Unsupported unary operator")
        else:
            raise ValueError(f"Unsupported expression: {type(node).__name__}")

    return _eval_node(tree)


def evaluate_expression(expr):
    """Evaluate a math expression from voice input safely (no eval())."""
    expr = (
        expr.replace("plus", "+")
        .replace("minus", "-")
        .replace("times", "*")
        .replace("divided by", "/")
    )
    try:
        result = _safe_eval(expr)
        speak(f"The result is {result}")
    except Exception:
        speak("Sorry, I couldn't evaluate that expression.")
