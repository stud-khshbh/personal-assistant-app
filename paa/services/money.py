from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from paa.errors import ValidationError

TWO_PLACES = Decimal("0.01")


def money(value) -> Decimal:
    """Exact money value with 2 decimals (FR23)."""
    return Decimal(str(value)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def parse_amount(value, field: str = "amount") -> Decimal:
    try:
        number = Decimal(str(value).strip())
        if not number.is_finite():
            raise InvalidOperation
    except InvalidOperation:
        raise ValidationError(field, "Amount must be a number")
    return money(number)
