from decimal import Decimal, InvalidOperation

PAISE_PER_RUPEE = 100
MAX_RUPEES = Decimal("1000000000000")


def _to_decimal(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError("amount")
    try:
        return Decimal(str(value).strip())
    except InvalidOperation as error:
        raise ValueError("amount") from error


def parse_paise(value):
    """Turn an amount such as "100.00" into whole paise, or raise ValueError."""
    amount = _to_decimal(value)
    if not amount.is_finite() or not 0 < amount <= MAX_RUPEES:
        raise ValueError("amount")
    paise = amount * PAISE_PER_RUPEE
    if paise != paise.to_integral_value():
        raise ValueError("amount")
    return int(paise)


def format_paise(paise):
    """Render whole paise as a rupee string such as "34.00"."""
    rupees, rest = divmod(paise, PAISE_PER_RUPEE)
    return f"{rupees}.{rest:02d}"
