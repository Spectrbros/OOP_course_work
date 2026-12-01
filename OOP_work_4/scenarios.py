from product.product import Product
from product.product_type import ProductType
from product.concrete_factories import SmartphoneFactory, LaptopFactory, MilkFactory
from warehouse.warehouse import Warehouse
from warehouse.warehouse_network import WarehouseNetwork
from manager.order_manager import OrderManager
from customer.customer import Customer
from order.order import Order
from delivery.courier_delivery import CourierDelivery
from delivery.delivery_proxy import DeliveryProxy
from delivery.delivery_region import DeliveryRegion
from discount.percent_discount import PercentDiscount
from discount.cashback_discount import CashbackDiscount
from payment.payment_system import PaymentSystem
from shop.shop_mediator import ShopMediator
from shop.shop_facade import ShopFacade
from logging_service.formatters import TextFormatter
from logging_service.log_event import read_json_log
from logging_service.loggers import FileLogger, NullLogger
from logging_service.logging_proxy import LoggingProxy


GREEN = "\033[92m"
RESET = "\033[0m"


def build_shop():
    logger = LoggingProxy(NullLogger(), TextFormatter())
    network = WarehouseNetwork()
    network.add_warehouse("main", Warehouse(100, logger))
    network.add_warehouse("secondary", Warehouse(100, logger))
    manager = OrderManager(logger=logger)
    payment_system = PaymentSystem("100000.00")
    mediator = ShopMediator(network, manager, payment_system)
    return ShopFacade(network, mediator, manager, payment_system, logger)


def reset_counters():
    Product.reset_counter()
    Order.reset_counter()
    Customer.reset_counter()


def print_result(result):
    if result.success:
        print(f"OK: {result.message}")
    else:
        print(f"ERROR: {result.message}")


def scenario_work_1():
    reset_counters()
    print("\n=== Demo 1: warehouse, factories and iterator ===")
    main_warehouse = Warehouse(5)
    second_warehouse = Warehouse(5)
    smartphone = SmartphoneFactory().create_product("Study smartphone", 0.3, 3, "1000.00")
    laptop = LaptopFactory().create_product("Study laptop", 2.5, 2, "50000.00")
    milk = MilkFactory().create_product("Milk", 0.9, 10, "80.00")
    main_warehouse.add_product(smartphone)
    main_warehouse.add_product(laptop)
    main_warehouse.add_product(milk)
    print(main_warehouse.short_info())
    print("Iterator:")
    for product in main_warehouse:
        print(product.short_info())
    main_warehouse.change_price(smartphone.id, "1200.00")
    main_warehouse.change_quantity(laptop.id, -1)
    print("After price and quantity changes:")
    print(main_warehouse.short_info())
    copy_warehouse = main_warehouse.copy()
    copy_warehouse.change_price(smartphone.id, "1500.00")
    print(f"Original price: {main_warehouse.find_by_id(smartphone.id).price:.2f} RUB")
    print(f"Copy price: {copy_warehouse.find_by_id(smartphone.id).price:.2f} RUB")
    main_warehouse.move_product(milk.id, second_warehouse)
    print("After moving milk to the second warehouse:")
    print("Main warehouse:")
    print(main_warehouse.short_info())
    print("Second warehouse:")
    print(second_warehouse.short_info())
    main_warehouse.remove_product(laptop.id)
    print("After removing the laptop:")
    print(main_warehouse.short_info())


def scenario_work_2():
    reset_counters()
    print("\n=== Demo 2: orders, discounts, observer and delivery proxy ===")
    main_warehouse = Warehouse(10)
    manager = OrderManager()
    customer = Customer("Alice", 30, 123456)
    smartphone = SmartphoneFactory().create_product("Phone", 0.3, 5, "1000.00")
    laptop = LaptopFactory().create_product("Laptop", 2.5, 3, "50000.00")
    main_warehouse.add_product(smartphone)
    main_warehouse.add_product(laptop)
    order = manager.create_order(customer, DeliveryRegion.MOSCOW, [smartphone, laptop], [2, 1])
    order.set_delivery(DeliveryProxy(CourierDelivery()))
    order.apply_discount(PercentDiscount("10"))
    order.apply_discount(CashbackDiscount("5"))
    print(order)
    print(f"Customer cashback: {customer.cashback_amount:.2f} RUB")
    print(manager.get_statistics())
    manager.confirm_payment(order.id)
    manager.ship_order(order.id)
    manager.confirm_delivery(order.id)
    print(order)
    print(manager.get_statistics())
    try:
        manager.confirm_payment(order.id)
    except ValueError as error:
        print(f"Expected error: {error}")


def scenario_work_3():
    reset_counters()
    print("\n=== Demo 3: integration through facade, commands and chain ===")
    facade = build_shop()
    facade.add_product(ProductType.SMARTPHONE, "Study phone", "1000.00", 3, 0.3)
    facade.add_product(ProductType.LAPTOP, "Study laptop", "50000.00", 2, 2.5)
    facade.add_product(ProductType.MUG, "Study mug", "500.00", 10, 0.4)
    print_result(facade.execute_command('add product book "Study book" 700.00 5 0.4'))
    print_result(facade.execute_command("show products"))

    print("\nDuplicate product check:")
    print_result(facade.execute_command('add product smartphone "Study phone" 1000.00 1 0.3'))

    print("\nCreate an order for 2 phones and try a second order for 2 more:")
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 1:2 courier moscow discount=percent:10'))
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 1:2 courier moscow'))
    print_result(facade.execute_command("move product 1 secondary"))
    print_result(facade.execute_command("show products"))

    print("\nChange the catalog price and pay the first order:")
    print_result(facade.execute_command("change price 1 1500.00"))
    print_result(facade.execute_command("show orders"))
    print_result(facade.execute_command("confirm payment 1"))
    print_result(facade.execute_command("show orders"))
    print_result(facade.execute_command("confirm payment 1"))

    print("\nShip and deliver the first order:")
    print_result(facade.execute_command("ship order 1"))
    print_result(facade.execute_command("confirm delivery 1"))

    print("\nCreate and cancel the second order:")
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 1:1 courier moscow'))
    print_result(facade.execute_command("cancel order 2"))
    print_result(facade.execute_command("cancel order 2"))
    print_result(facade.execute_command("show products"))

    print("\nMulti-line order with an insufficient second line:")
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 3:1 2:100 courier moscow'))
    print_result(facade.execute_command("show products"))

    print("\nInsufficient funds and top up:")
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 2:2 courier moscow'))
    print_result(facade.execute_command("confirm payment 3"))
    print_result(facade.execute_command('top up "Buyer" 100000.00'))
    print_result(facade.execute_command("confirm payment 3"))
    print_result(facade.execute_command("ship order 3"))
    print_result(facade.execute_command("confirm delivery 3"))

    print("\nUnavailable delivery:")
    facade.add_product(ProductType.LAPTOP, "Heavy laptop", "1000.00", 3, 8.0)
    print_result(facade.execute_command("show products"))
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 5:2 courier chelyabinsk'))

    print("\nInput errors:")
    print_result(facade.execute_command("unknown command"))
    print_result(facade.execute_command('add product smartphone "No weight" 100.00 1'))
    print_result(facade.execute_command("confirm payment 999"))

    print("\nProduct management commands:")
    print_result(facade.execute_command("change quantity 4 2"))
    print_result(facade.execute_command("move product 4 secondary"))
    print_result(facade.execute_command("show products"))
    print_result(facade.execute_command("remove product 4"))
    print_result(facade.execute_command("show products"))

    print("\nShipping refusal and paid cancellation:")
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 3:1 courier moscow'))
    print_result(facade.execute_command("confirm payment 5"))
    order = facade.get_order(5)
    order.delivery.is_available = lambda current_order: False
    print_result(facade.execute_command("ship order 5"))
    print_result(facade.execute_command("show orders"))
    print_result(facade.execute_command("cancel order 5"))
    print_result(facade.execute_command("show products"))

    print("\nFinal statistics and settings:")
    print_result(facade.execute_command("show statistics"))
    print_result(facade.execute_command("show settings"))


def scenario_work_4():
    reset_counters()
    print("\n=== Work 4, scenario 1: console logger, text format ===")
    facade = build_shop()
    print_result(facade.execute_command("set_logger console"))
    print_result(facade.execute_command("set_format text"))
    print_result(facade.execute_command('add product smartphone "Smartphone" 100.00 2 0.3'))
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 1:1 courier moscow discount=percent:10'))
    facade.close_logging()

    reset_counters()
    print("\n=== Work 4, scenario 2: file logger, JSON format ===")
    facade = build_shop()
    facade.execute_command('add product laptop "Laptop" 999.99 3 2.5')
    open("logs.json", "w", encoding="utf-8").close()
    print_result(facade.execute_command("set_format json"))
    with FileLogger("logs.json") as file_logger:
        facade.set_logger(file_logger)
        print_result(facade.execute_command("change price 1 850.00"))
        print_result(facade.execute_command("set_logger file missing_folder/logs.json"))
    print("Log file contents:")
    for event in read_json_log("logs.json"):
        print(event)
    facade.close_logging()

    reset_counters()
    print("\n=== Work 4, scenario 3: errors and null logger ===")
    facade = build_shop()
    print_result(facade.execute_command("set_logger console"))
    print_result(facade.execute_command("set_format text"))
    print_result(facade.execute_command('add product smartphone "Phone" 1000.00 1 0.3'))
    print_result(facade.execute_command('create order "Buyer" 25 79990001234 1:1 courier moscow'))
    print_result(facade.execute_command("ship order 1"))
    print_result(facade.execute_command("set_logger null"))
    print_result(facade.execute_command("cancel order 1"))
    print_result(facade.execute_command("set_logger console"))
    print_result(facade.execute_command("show orders"))
    facade.close_logging()

    reset_counters()
    print("\n=== Work 4, scenario 4: format switching ===")
    facade = build_shop()
    print_result(facade.execute_command("set_logger console"))
    print_result(facade.execute_command("set_format text"))
    print_result(facade.execute_command('add product t-shirt "TShirt" 500.00 25 0.2'))
    print_result(facade.execute_command('add product milk "Milk" 80.00 10 0.9'))
    print_result(facade.execute_command('add product smartphone "Smartphone" 1000.00 1 0.3'))
    print_result(facade.execute_command("set_format csv"))
    print_result(facade.execute_command("show products main"))
    print_result(facade.execute_command("set_format text"))
    print_result(facade.execute_command("show products main"))
    facade.close_logging()


def run_all_scenarios() -> None:
    scenario_work_1()
    scenario_work_2()
    scenario_work_3()


def run_work_4_scenarios() -> None:
    scenario_work_4()


def run_interactive() -> None:
    facade = build_shop()
    print("Shop interactive mode. Type 'help' for commands and 'exit' to return to the menu.")
    try:
        while True:
            try:
                line = input(f"{GREEN}shop>{RESET} ")
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if line.strip().lower() == "exit":
                break
            result = facade.execute_command(line)
            if result.success:
                print(result.message)
            else:
                print(f"ERROR: {result.message}")
    finally:
        facade.close_logging()
