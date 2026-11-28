from decimal import Decimal, ROUND_HALF_UP


MONEY_STEP = Decimal("0.01")


def round_money(value) -> Decimal:
    return Decimal(str(value)).quantize(MONEY_STEP, rounding=ROUND_HALF_UP)
