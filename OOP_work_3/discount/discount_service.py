from decimal import InvalidOperation

from discount.percent_discount import PercentDiscount
from discount.cashback_discount import CashbackDiscount
from discount.free_delivery_discount import FreeDeliveryDiscount
from discount.gift_discount import GiftDiscount


class DiscountService:
    DISCOUNTS = {
        "percent": PercentDiscount,
        "cashback": CashbackDiscount,
        "free_delivery": FreeDeliveryDiscount,
        "gift": GiftDiscount,
    }
    PARAMETERIZED = ("percent", "cashback")

    @classmethod
    def names(cls) -> tuple[str, ...]:
        return ("none",) + tuple(cls.DISCOUNTS.keys())

    @classmethod
    def create(cls, key: str):
        key = key.lower()
        if key in ("", "none"):
            return None
        name, separator, value = key.partition(":")
        if name not in cls.DISCOUNTS:
            raise ValueError(f"Unknown discount: {key}")
        if separator and name not in cls.PARAMETERIZED:
            raise ValueError(f"Discount {name} doesn't accept a value")
        if separator:
            try:
                return cls.DISCOUNTS[name](value)
            except InvalidOperation:
                raise ValueError(f"{name} value must be a decimal number")
        return cls.DISCOUNTS[name]()
