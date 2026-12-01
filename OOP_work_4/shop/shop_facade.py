from shop.shop_mediator import ShopMediator
from warehouse.warehouse_network import WarehouseNetwork
from manager.order_manager import OrderManager
from payment.payment_system import PaymentSystem
from delivery.delivery_service import DeliveryService
from command.command import CommandResult
from command.parser import REGION_KEYS, tokenize
from product.product_type import ProductType
from discount.discount_service import DiscountService
from product.concrete_factories import SmartphoneFactory, LaptopFactory, TShirtFactory, JacketFactory, MilkFactory
from product.concrete_factories import BreadFactory, BookFactory, MugFactory, HeadphonesFactory
from handler.concrete_handlers import AddProductHandler, ChangePriceHandler, ChangeQuantityHandler, MoveProductHandler, RemoveProductHandler
from handler.concrete_handlers import CreateOrderHandler, CancelOrderHandler, ConfirmPaymentHandler, ShipOrderHandler, ConfirmDeliveryHandler
from handler.concrete_handlers import TopUpHandler, ShowStatisticsHandler, ShowSettingsHandler, ShowProductsHandler, ShowOrdersHandler, HelpHandler
from handler.concrete_handlers import SetLoggerHandler, SetFormatHandler
from logging_service.error_handler import ErrorHandler
from logging_service.formatters import TextFormatter
from logging_service.log_event import LogEvent, LogLevel, LogSource
from logging_service.logger import ILogger
from logging_service.loggers import NullLogger
from logging_service.logging_proxy import LoggingProxy


PRODUCT_FACTORIES = {
    ProductType.SMARTPHONE: SmartphoneFactory,
    ProductType.LAPTOP: LaptopFactory,
    ProductType.TSHIRT: TShirtFactory,
    ProductType.JACKET: JacketFactory,
    ProductType.MILK: MilkFactory,
    ProductType.BREAD: BreadFactory,
    ProductType.BOOK: BookFactory,
    ProductType.MUG: MugFactory,
    ProductType.HEADPHONES: HeadphonesFactory,
}


class ShopFacade:
    def __init__(self, network: WarehouseNetwork, mediator: ShopMediator, order_manager: OrderManager, payment_system: PaymentSystem, logger: ILogger | None = None) -> None:
        self._network = network
        self._mediator = mediator
        self._order_manager = order_manager
        self._payment_system = payment_system
        if isinstance(logger, LoggingProxy):
            self._logger = logger
        else:
            self._logger = LoggingProxy(logger if logger is not None else NullLogger(), TextFormatter())
        self._error_handler = ErrorHandler(self._logger)
        self._chain = None
        self.build_chain()

    def build_chain(self) -> None:
        handlers = [
            HelpHandler(self),
            SetLoggerHandler(self),
            SetFormatHandler(self),
            AddProductHandler(self),
            ChangePriceHandler(self),
            ChangeQuantityHandler(self),
            MoveProductHandler(self),
            RemoveProductHandler(self),
            CreateOrderHandler(self),
            CancelOrderHandler(self),
            ConfirmPaymentHandler(self),
            ShipOrderHandler(self),
            ConfirmDeliveryHandler(self),
            TopUpHandler(self),
            ShowStatisticsHandler(self),
            ShowSettingsHandler(self),
            ShowProductsHandler(self),
            ShowOrdersHandler(self),
        ]
        self._chain = handlers[0]
        for index in range(1, len(handlers)):
            handlers[index - 1].set_next(handlers[index])

    def execute_command(self, line: str) -> CommandResult:
        text = line.strip()
        if text == "":
            return CommandResult(False, "Empty command")
        try:
            tokens = tokenize(text)
        except ValueError as error:
            self._logger.log(LogEvent.now(LogLevel.INFO, LogSource.USER, text))
            self._error_handler.report(error)
            return CommandResult(False, str(error))
        if tokens[0].lower() not in ("set_logger", "set_format"):
            self._logger.log(LogEvent.now(LogLevel.INFO, LogSource.USER, text))
        try:
            command = self._chain.handle(tokens)
        except ValueError as error:
            self._error_handler.report(error)
            return CommandResult(False, str(error))
        if command is None:
            message = f"Unknown command: {tokens[0]}"
            self._error_handler.report(message)
            return CommandResult(False, message)
        result = command.execute()
        if not result.success:
            self._error_handler.report(result.message)
        return result

    def set_logger(self, logger, filename: str | None = None) -> str:
        try:
            self._logger.set_logger(logger, filename)
        except (OSError, ValueError) as error:
            raise ValueError(f"Can't set logger: {error}")
        name = logger if isinstance(logger, str) else logger.name
        return f"Logger set to {name}"

    def set_format(self, formatter) -> str:
        self._logger.set_formatter(formatter)
        name = formatter if isinstance(formatter, str) else type(formatter).__name__
        return f"Log format set to {name}"

    def close_logging(self) -> None:
        self._logger.close()

    def add_product(self, product_type: ProductType, name: str, price: str, quantity: int, weight: float, warehouse: str = "main"):
        if name.strip() == "":
            raise ValueError("Product name can't be empty")
        if product_type not in PRODUCT_FACTORIES:
            raise ValueError(f"Unknown product type: {product_type}")
        target = self._network.get_warehouse(warehouse)
        existing = target.find_similar(product_type.value, name, price, weight)
        if existing is not None:
            raise ValueError(f"Product with the same parameters already exists: ID {existing.id}. Use change quantity {existing.id} <delta>")
        product = PRODUCT_FACTORIES[product_type]().create_product(name, weight, quantity, price)
        return self._network.add_product(product, warehouse)

    def change_price(self, product_id: int, price: str) -> None:
        self._network.change_price(product_id, price)

    def change_quantity(self, product_id: int, delta: int) -> None:
        self._network.change_quantity(product_id, delta)

    def move_product(self, product_id: int, warehouse: str) -> None:
        self._mediator.move_product(product_id, warehouse)

    def remove_product(self, product_id: int) -> None:
        self._mediator.remove_product(product_id)

    def create_order(self, customer_name: str, age: int, phone: int, lines: list[tuple[int, int]], delivery_type: str, region_key: str, discount_key: str):
        if customer_name.strip() == "":
            raise ValueError("Customer name can't be empty")
        region = REGION_KEYS[region_key.lower()]
        return self._mediator.create_order(customer_name, age, phone, lines, delivery_type, region, discount_key)

    def cancel_order(self, order_id: int) -> None:
        self._mediator.cancel_order(order_id)

    def confirm_payment(self, order_id: int) -> None:
        self._mediator.confirm_payment(order_id)

    def ship_order(self, order_id: int) -> None:
        self._mediator.ship_order(order_id)

    def confirm_delivery(self, order_id: int) -> None:
        self._mediator.confirm_delivery(order_id)

    def top_up(self, customer_name: str, amount) -> None:
        self._mediator.top_up(customer_name, amount)

    def get_product(self, product_id: int):
        _, _, product = self._network.find_product(product_id)
        return product

    def get_order(self, order_id: int):
        return self._order_manager.get_order(order_id)

    def get_balance(self, customer_name: str):
        customer = self._mediator.get_customer(customer_name)
        return self._payment_system.balance(customer)

    def show_products(self, warehouse: str = "all") -> str:
        products = self._network.list_products(warehouse)
        names = self._network.names if warehouse == "all" else (warehouse,)
        for name in names:
            self._logger.log(LogEvent.now(LogLevel.INFO, LogSource.WAREHOUSE, f"Stock: {self._network.get_warehouse(name)}"))
        if len(products) == 0:
            return "There are no products."
        lines = []
        for warehouse_name, product in products:
            reserved = self._network.reserved_quantity(product.id)
            available = self._network.available_quantity(product.id)
            lines.append(f"[{warehouse_name}] ID: {product.id} | {product.type} | {product.name} | "
                         f"price: {product.price:.2f} RUB | stock: {product.quantity} | "
                         f"reserved: {reserved} | available: {available}")
        return "\n".join(lines)

    def show_orders(self) -> str:
        return self._mediator.list_orders()

    def show_statistics(self) -> str:
        statistics = self._mediator.get_statistics()
        lines = [
            "Statistics:",
            f"Orders: {statistics['orders']}",
            f"Pending orders: {statistics['pending_orders']}",
            f"Paid orders: {statistics['paid_orders']}",
            f"Shipped orders: {statistics['shipped_orders']}",
            f"Delivered orders: {statistics['delivered_orders']}",
            f"Cancelled orders: {statistics['cancelled_orders']}",
            f"Active orders: {statistics['active_orders']}",
            f"Turnover: {statistics['turnover']:.2f} RUB",
            f"Refunded total: {statistics['refunded_total']:.2f} RUB",
            f"Customers: {statistics['customers']}",
            "Customer balances:",
        ]
        if len(statistics["balances"]) == 0:
            lines.append("  None")
        for name, balance in statistics["balances"].items():
            lines.append(f"  {name}: {balance:.2f} RUB")
        lines.append("Warehouses:")
        for name, data in statistics["warehouses"].items():
            lines.append(f"  {name}: products={data['products']}, units={data['units']}, reserved={data['reserved']}, max_size={data['max_size']}")
        return "\n".join(lines)

    def show_settings(self) -> str:
        warehouses = []
        for name in self._network.names:
            warehouses.append(f"{name} (max {self._network.get_warehouse(name).max_size})")
        lines = [
            "Settings:",
            f"Warehouses: {', '.join(warehouses)}",
            "Reservation mode: reserve on order creation, write off on shipping, release on cancellation",
            "Money: RUB, 2 decimal places, ROUND_HALF_UP",
            "Weight: kilograms, up to 3 decimal places",
            "Quantity: integer >= 0",
            f"Starting balance: {self._payment_system.initial_balance:.2f} RUB",
            f"Manager limits: customer active orders {self._order_manager.customer_max_active_orders}, total active orders {self._order_manager.max_active_orders}",
            f"Logging: {self._logger}",
            f"Delivery types: {', '.join(DeliveryService.types())}",
            f"Discounts: {', '.join(DiscountService.names())}",
            "Order statuses: Pending -> Paid -> Shipped -> Delivered; Pending/Paid -> Cancelled",
        ]
        return "\n".join(lines)

    def show_help(self) -> str:
        product_types = " | ".join(product_type.value for product_type in ProductType)
        delivery_types = " | ".join(DeliveryService.types())
        regions = " | ".join(REGION_KEYS.keys())
        warehouses = "|".join(self._network.names)
        discounts = " | ".join(DiscountService.names())
        return f"""
Available commands:

Products:
  add product <type> "<name>" <price> <quantity> <weight> [warehouse=<{warehouses}>]
      type: {product_types}
  change price <productId> <newPrice>
  change quantity <productId> <delta>
  move product <productId> <{warehouses}>
  remove product <productId>
  show products [{warehouses}|all]

Orders:
  create order "<customer>" <age> <phone> <productId>:<quantity> ... <delivery> <region> [discount=<...>]
      delivery: {delivery_types}
      region: {regions}
      discount: {discounts} (percent:N and cashback:N accept a value)
  confirm payment <orderId>
  ship order <orderId>
  confirm delivery <orderId>
  cancel order <orderId>
  top up "<customer>" <amount>
  show orders

Logging:
  set_logger <console|file|null> [filename]
  set_format <text|json|csv>

Information:
  show statistics
  show settings
  help

Units: prices are in RUB, weights are in kg, quantities are in pieces.
""".strip()
