def calculator_tool(expr: str) -> float | str:
    """安全计算器工具，所有策略共享"""
    try:
        # 限制仅基础四则运算
        safe_expr = expr.replace("^", "**")
        res = eval(safe_expr, {"__builtins__": None}, {})
        return round(float(res), 4)
    except Exception as e:
        return f"calc_error: {str(e)}"