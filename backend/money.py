from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")
MAX_VALUE = Decimal("99999999.99")


def decimal_amount(value):
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("Enter a valid number") from None
    if not amount.is_finite() or not 0 <= amount <= MAX_VALUE:
        raise ValueError("Enter a non-negative number under 100 million")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)
