import math
import re
from typing import Dict, Any

ALLOWED_CHARS = re.compile(r"^[0-9+\-*/().,% \t\n]+$")

def calculate(expression: str) -> Dict[str, Any]:
    """
    Safely evaluate basic mathematical expressions (e.g., budget subtotals, quantity * price, discounts).
    """
    expr_clean = expression.strip().replace(",", "")
    if not ALLOWED_CHARS.match(expr_clean):
        return {"error": "Invalid characters in mathematical expression", "result": None}

    try:
        # Safe eval using limited globals/locals
        safe_dict = {
            "abs": abs,
            "round": round,
            "min": min,
            "max": max,
            "sum": sum,
            "math": math
        }
        val = eval(expr_clean, {"__builtins__": None}, safe_dict)
        return {"expression": expression, "result": float(val) if isinstance(val, (int, float)) else str(val)}
    except Exception as e:
        return {"error": f"Math evaluation error: {str(e)}", "result": None}

CALCULATOR_SPEC = {
    "name": "calculator",
    "description": "Performs exact numerical calculations, currency/cost conversions, subtotal sums, discounts, and quantity multiplication.",
    "parameters": {
        "type": "object",
        "properties": {
            "expression": {"type": "string", "description": "Mathematical expression to evaluate (e.g. '12 * 450.50 * 0.95')"}
        },
        "required": ["expression"]
    }
}
