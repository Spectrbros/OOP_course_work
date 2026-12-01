from command.command import Command


class AddProductCommand(Command):
    def __init__(self, facade, product_type, name, price, quantity, weight, warehouse):
        super().__init__(facade)
        self._product_type = product_type
        self._name = name
        self._price = price
        self._quantity = quantity
        self._weight = weight
        self._warehouse = warehouse

    def run(self) -> str:
        product = self._facade.add_product(self._product_type, self._name, self._price, self._quantity, self._weight, self._warehouse)
        return (f"Product #{product.id} created in warehouse '{self._warehouse}': "
                f"{product.type} | {product.name} | price: {product.price:.2f} RUB | "
                f"quantity: {product.quantity} | weight: {product.weight} kg")


class ChangePriceCommand(Command):
    def __init__(self, facade, product_id, price):
        super().__init__(facade)
        self._product_id = product_id
        self._price = price

    def run(self) -> str:
        self._facade.change_price(self._product_id, self._price)
        product = self._facade.get_product(self._product_id)
        return f"Product #{product.id} price changed to {product.price:.2f} RUB"


class ChangeQuantityCommand(Command):
    def __init__(self, facade, product_id, delta):
        super().__init__(facade)
        self._product_id = product_id
        self._delta = delta

    def run(self) -> str:
        self._facade.change_quantity(self._product_id, self._delta)
        product = self._facade.get_product(self._product_id)
        return f"Product #{product.id} quantity changed to {product.quantity}"


class MoveProductCommand(Command):
    def __init__(self, facade, product_id, warehouse):
        super().__init__(facade)
        self._product_id = product_id
        self._warehouse = warehouse

    def run(self) -> str:
        self._facade.move_product(self._product_id, self._warehouse)
        return f"Product #{self._product_id} moved to warehouse '{self._warehouse}'"


class RemoveProductCommand(Command):
    def __init__(self, facade, product_id):
        super().__init__(facade)
        self._product_id = product_id

    def run(self) -> str:
        product = self._facade.get_product(self._product_id)
        self._facade.remove_product(self._product_id)
        return f"Product #{self._product_id} ({product.name}) removed"


class CreateOrderCommand(Command):
    def __init__(self, facade, customer_name, age, phone, lines, delivery, region, discount):
        super().__init__(facade)
        self._customer_name = customer_name
        self._age = age
        self._phone = phone
        self._lines = lines
        self._delivery = delivery
        self._region = region
        self._discount = discount

    def run(self) -> str:
        order = self._facade.create_order(self._customer_name, self._age, self._phone, self._lines, self._delivery, self._region, self._discount)
        return f"Order #{order.id} created.\n{order}"


class CancelOrderCommand(Command):
    def __init__(self, facade, order_id):
        super().__init__(facade)
        self._order_id = order_id

    def run(self) -> str:
        self._facade.cancel_order(self._order_id)
        order = self._facade.get_order(self._order_id)
        if order.paid_amount is None:
            return f"Order #{order.id} cancelled"
        return f"Order #{order.id} cancelled. Paid amount {order.paid_amount:.2f} RUB refunded"


class ConfirmPaymentCommand(Command):
    def __init__(self, facade, order_id):
        super().__init__(facade)
        self._order_id = order_id

    def run(self) -> str:
        self._facade.confirm_payment(self._order_id)
        order = self._facade.get_order(self._order_id)
        return f"Order #{order.id} paid. Paid amount: {order.paid_amount:.2f} RUB"


class ShipOrderCommand(Command):
    def __init__(self, facade, order_id):
        super().__init__(facade)
        self._order_id = order_id

    def run(self) -> str:
        self._facade.ship_order(self._order_id)
        return f"Order #{self._order_id} shipped"


class ConfirmDeliveryCommand(Command):
    def __init__(self, facade, order_id):
        super().__init__(facade)
        self._order_id = order_id

    def run(self) -> str:
        self._facade.confirm_delivery(self._order_id)
        return f"Order #{self._order_id} delivered"


class TopUpCommand(Command):
    def __init__(self, facade, customer_name, amount):
        super().__init__(facade)
        self._customer_name = customer_name
        self._amount = amount

    def run(self) -> str:
        self._facade.top_up(self._customer_name, self._amount)
        balance = self._facade.get_balance(self._customer_name)
        return f"Customer '{self._customer_name}' balance topped up. New balance: {balance:.2f} RUB"


class ShowStatisticsCommand(Command):
    def run(self) -> str:
        return self._facade.show_statistics()


class ShowSettingsCommand(Command):
    def run(self) -> str:
        return self._facade.show_settings()


class ShowProductsCommand(Command):
    def __init__(self, facade, warehouse):
        super().__init__(facade)
        self._warehouse = warehouse

    def run(self) -> str:
        return self._facade.show_products(self._warehouse)


class ShowOrdersCommand(Command):
    def run(self) -> str:
        return self._facade.show_orders()


class SetLoggerCommand(Command):
    def __init__(self, facade, name, filename):
        super().__init__(facade)
        self._name = name
        self._filename = filename

    def run(self) -> str:
        return self._facade.set_logger(self._name, self._filename)


class SetFormatCommand(Command):
    def __init__(self, facade, name):
        super().__init__(facade)
        self._name = name

    def run(self) -> str:
        return self._facade.set_format(self._name)


class HelpCommand(Command):
    def run(self) -> str:
        return self._facade.show_help()
