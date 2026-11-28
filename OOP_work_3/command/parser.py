import shlex
from decimal import Decimal, InvalidOperation

from delivery.delivery_region import DeliveryRegion
from delivery.delivery_service import DeliveryService
from discount.discount_service import DiscountService
from product.product_type import ProductType
from payment.money import round_money


REGION_KEYS = {region.name.lower(): region for region in DeliveryRegion}
REGION_KEYS["spb"] = DeliveryRegion.SAINT_PETERSBURG
REGION_KEYS["rostov"] = DeliveryRegion.ROSTOV_ON_DON


def tokenize(line: str) -> list[str]:
    try:
        return shlex.split(line)
    except ValueError as error:
        raise ValueError(f"Invalid input: {error}")


def parse_int(token: str, name: str) -> int:
    try:
        return int(token)
    except ValueError:
        raise ValueError(f"{name} must be an integer")


def parse_positive_int(token: str, name: str) -> int:
    value = parse_int(token, name)
    if value < 1:
        raise ValueError(f"{name} must be positive")
    return value


def parse_float(token: str, name: str) -> float:
    try:
        value = float(token)
    except ValueError:
        raise ValueError(f"{name} must be a number")
    if value < 0:
        raise ValueError(f"{name} can't be negative")
    return value


def parse_money(token: str, name: str = "Price") -> str:
    try:
        value = Decimal(token)
    except InvalidOperation:
        raise ValueError(f"{name} must be a decimal number")
    if value < 0:
        raise ValueError(f"{name} can't be negative")
    return f"{round_money(value):.2f}"


def parse_product_line(token: str) -> tuple[int, int]:
    parts = token.split(":")
    if len(parts) != 2:
        raise ValueError("Order line must have the form <productId>:<quantity>")
    product_id = parse_positive_int(parts[0], "Product ID")
    quantity = parse_positive_int(parts[1], "Quantity")
    return product_id, quantity


def parse_options(tokens: list[str], allowed_keys: tuple[str, ...]) -> dict[str, str]:
    options = {}
    for token in tokens:
        if "=" not in token:
            raise ValueError(f"Option must have the form key=value: {token}")
        key, value = token.split("=", 1)
        key = key.lower()
        if key not in allowed_keys:
            raise ValueError(f"Unknown option: {key}")
        options[key] = value
    return options


def parse_delivery(token: str) -> str:
    key = token.lower()
    if key not in DeliveryService.types():
        raise ValueError(f"Unknown delivery type: {token}")
    return key


def parse_region(token: str) -> str:
    key = token.lower()
    if key not in REGION_KEYS:
        raise ValueError(f"Unknown delivery region: {token}")
    return key


def parse_product_type(token: str) -> ProductType:
    try:
        return ProductType(token.lower())
    except ValueError:
        raise ValueError(f"Unknown product type: {token}")


def parse_discount(token: str) -> str:
    key = token.lower()
    DiscountService.create(key)
    return key
