from handler.handler import Handler
from command.concrete_commands import AddProductCommand, ChangePriceCommand, ChangeQuantityCommand, MoveProductCommand, RemoveProductCommand
from command.concrete_commands import CreateOrderCommand, CancelOrderCommand, ConfirmPaymentCommand, ShipOrderCommand, ConfirmDeliveryCommand
from command.concrete_commands import TopUpCommand, ShowStatisticsCommand, ShowSettingsCommand, ShowProductsCommand, ShowOrdersCommand, HelpCommand
from command.concrete_commands import SetLoggerCommand, SetFormatCommand
from command.parser import parse_int, parse_positive_int, parse_float, parse_money, parse_product_line, parse_options
from command.parser import parse_delivery, parse_region, parse_product_type, parse_discount


class AddProductHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "add" or tokens[1].lower() != "product":
            return None
        if len(tokens) not in (7, 8):
            raise ValueError("Usage: add product <type> \"<name>\" <price> <quantity> <weight> [warehouse=<name>]")
        product_type = parse_product_type(tokens[2])
        name = tokens[3]
        price = parse_money(tokens[4])
        quantity = parse_int(tokens[5], "Quantity")
        if quantity < 0:
            raise ValueError("Quantity can't be negative")
        weight = parse_float(tokens[6], "Weight")
        warehouse = "main"
        if len(tokens) == 8:
            options = parse_options(tokens[7:], ("warehouse",))
            warehouse = options["warehouse"].lower()
        return AddProductCommand(self._facade, product_type, name, price, quantity, weight, warehouse)


class ChangePriceHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "change" or tokens[1].lower() != "price":
            return None
        if len(tokens) != 4:
            raise ValueError("Usage: change price <productId> <newPrice>")
        product_id = parse_positive_int(tokens[2], "Product ID")
        price = parse_money(tokens[3])
        return ChangePriceCommand(self._facade, product_id, price)


class ChangeQuantityHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "change" or tokens[1].lower() != "quantity":
            return None
        if len(tokens) != 4:
            raise ValueError("Usage: change quantity <productId> <delta>")
        product_id = parse_positive_int(tokens[2], "Product ID")
        delta = parse_int(tokens[3], "Quantity delta")
        return ChangeQuantityCommand(self._facade, product_id, delta)


class MoveProductHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "move" or tokens[1].lower() != "product":
            return None
        if len(tokens) != 4:
            raise ValueError("Usage: move product <productId> <warehouse>")
        product_id = parse_positive_int(tokens[2], "Product ID")
        warehouse = tokens[3].lower()
        return MoveProductCommand(self._facade, product_id, warehouse)


class RemoveProductHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "remove" or tokens[1].lower() != "product":
            return None
        if len(tokens) != 3:
            raise ValueError("Usage: remove product <productId>")
        product_id = parse_positive_int(tokens[2], "Product ID")
        return RemoveProductCommand(self._facade, product_id)


class CreateOrderHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "create" or tokens[1].lower() != "order":
            return None
        if len(tokens) < 8:
            raise ValueError("Usage: create order \"<customer>\" <age> <phone> <productId>:<quantity> ... <delivery> <region> [discount=<...>]")
        customer_name = tokens[2]
        age = parse_int(tokens[3], "Age")
        phone = parse_int(tokens[4], "Phone")
        lines = []
        index = 5
        while index < len(tokens) and ":" in tokens[index]:
            lines.append(parse_product_line(tokens[index]))
            index += 1
        if len(lines) == 0:
            raise ValueError("Order must contain at least one product line")
        if index >= len(tokens):
            raise ValueError("Delivery type is missing")
        delivery = parse_delivery(tokens[index])
        index += 1
        if index >= len(tokens):
            raise ValueError("Delivery region is missing")
        region = parse_region(tokens[index])
        index += 1
        options = parse_options(tokens[index:], ("discount",)) if index < len(tokens) else {}
        discount = parse_discount(options.get("discount", "none"))
        return CreateOrderCommand(self._facade, customer_name, age, phone, lines, delivery, region, discount)


class CancelOrderHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "cancel" or tokens[1].lower() != "order":
            return None
        if len(tokens) != 3:
            raise ValueError("Usage: cancel order <orderId>")
        order_id = parse_positive_int(tokens[2], "Order ID")
        return CancelOrderCommand(self._facade, order_id)


class ConfirmPaymentHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "confirm" or tokens[1].lower() != "payment":
            return None
        if len(tokens) != 3:
            raise ValueError("Usage: confirm payment <orderId>")
        order_id = parse_positive_int(tokens[2], "Order ID")
        return ConfirmPaymentCommand(self._facade, order_id)


class ShipOrderHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "ship" or tokens[1].lower() != "order":
            return None
        if len(tokens) != 3:
            raise ValueError("Usage: ship order <orderId>")
        order_id = parse_positive_int(tokens[2], "Order ID")
        return ShipOrderCommand(self._facade, order_id)


class ConfirmDeliveryHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "confirm" or tokens[1].lower() != "delivery":
            return None
        if len(tokens) != 3:
            raise ValueError("Usage: confirm delivery <orderId>")
        order_id = parse_positive_int(tokens[2], "Order ID")
        return ConfirmDeliveryCommand(self._facade, order_id)


class TopUpHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "top" or tokens[1].lower() != "up":
            return None
        if len(tokens) != 4:
            raise ValueError("Usage: top up \"<customer>\" <amount>")
        customer_name = tokens[2]
        amount = parse_money(tokens[3], "Top-up amount")
        return TopUpCommand(self._facade, customer_name, amount)


class ShowStatisticsHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "show" or tokens[1].lower() != "statistics":
            return None
        if len(tokens) != 2:
            raise ValueError("Usage: show statistics")
        return ShowStatisticsCommand(self._facade)


class ShowSettingsHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "show" or tokens[1].lower() != "settings":
            return None
        if len(tokens) != 2:
            raise ValueError("Usage: show settings")
        return ShowSettingsCommand(self._facade)


class ShowProductsHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "show" or tokens[1].lower() != "products":
            return None
        if len(tokens) not in (2, 3):
            raise ValueError("Usage: show products [warehouse|all]")
        warehouse = "all"
        if len(tokens) == 3:
            warehouse = tokens[2].lower()
        return ShowProductsCommand(self._facade, warehouse)


class ShowOrdersHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 2 or tokens[0].lower() != "show" or tokens[1].lower() != "orders":
            return None
        if len(tokens) != 2:
            raise ValueError("Usage: show orders")
        return ShowOrdersCommand(self._facade)


class SetLoggerHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 1 or tokens[0].lower() != "set_logger":
            return None
        if len(tokens) not in (2, 3):
            raise ValueError("Usage: set_logger <console|file|null> [filename]")
        name = tokens[1].lower()
        filename = tokens[2] if len(tokens) == 3 else None
        return SetLoggerCommand(self._facade, name, filename)


class SetFormatHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) < 1 or tokens[0].lower() != "set_format":
            return None
        if len(tokens) != 2:
            raise ValueError("Usage: set_format <text|json|csv>")
        return SetFormatCommand(self._facade, tokens[1].lower())


class HelpHandler(Handler):
    def __init__(self, facade):
        super().__init__()
        self._facade = facade

    def process(self, tokens):
        if len(tokens) == 0 or tokens[0].lower() != "help":
            return None
        if len(tokens) != 1:
            raise ValueError("Usage: help")
        return HelpCommand(self._facade)
