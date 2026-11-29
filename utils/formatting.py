def comma(x: float, decimals: int = 2) -> str:
    """Formats a number with a decimal comma: comma(0.852, 3) -> '0,852'."""
    return f"{x:.{decimals}f}".replace(".", ",")
