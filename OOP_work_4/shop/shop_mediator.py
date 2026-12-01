from decimal import Decimal

from customer.customer import Customer
from manager.order_manager import OrderManager
from warehouse.warehouse_network import WarehouseNetwork
from payment.payment_system import PaymentSystem
from delivery.delivery_service import DeliveryService
from delivery.delivery_proxy import DeliveryProxy
from order.order_status import OrderStatus
from discount.discount_service import DiscountService


class ShopMediator:
    def __init__(self, network: WarehouseNetwork, order_manager: OrderManager, payment_system: PaymentSystem) -> None:
        self._network = network
        self._order_manager = order_manager
        self._payment_system = payment_system
        self._customers: dict[str, Customer] = {}
        self._deliveries: dict[int, DeliveryProxy] = {}
        self._reservations: dict[int, dict[int, int]] = {}

    def get_customer(self, name: str) -> Customer:
        if name not in self._customers:
            raise KeyError(f"Customer '{name}' not found")
        return self._customers[name]

    def get_or_create_customer(self, name: str, age: int, phone: int) -> tuple[Customer, bool]:
        if name in self._customers:
            customer = self._customers[name]
            if customer.age != age or customer.phone_number != phone:
                raise ValueError(f"Customer '{name}' already exists with different age or phone")
            return customer, False
        customer = Customer(name, age, phone)
        self._customers[name] = customer
        self._payment_system.open_account(customer)
        return customer, True

    def remove_customer(self, customer: Customer) -> None:
        if self._customers.get(customer.name) is customer:
            self._customers.pop(customer.name)
            self._payment_system.close_account(customer)

    def aggregate_lines(self, lines: list[tuple[int, int]]) -> dict[int, int]:
        quantities = {}
        for product_id, quantity in lines:
            quantities[product_id] = quantities.get(product_id, 0) + quantity
        return quantities

    def create_order(self, customer_name: str, age: int, phone: int, lines: list[tuple[int, int]], delivery_type: str, region, discount_key: str):
        quantities = self.aggregate_lines(lines)
        products = {}
        for product_id in quantities:
            _, _, product = self._network.find_product(product_id)
            products[product_id] = product
        customer, created = self.get_or_create_customer(customer_name, age, phone)
        order = None
        reserved = False
        try:
            self._order_manager.check_limits(customer)
            self._network.reserve_many(quantities)
            reserved = True
            product_list = [products[product_id] for product_id in quantities]
            quantity_list = [quantities[product_id] for product_id in quantities]
            order = self._order_manager.create_order(customer, region, product_list, quantity_list)
            delivery = DeliveryService.create_delivery(delivery_type)
            order.set_delivery(delivery)
            discount = DiscountService.create(discount_key)
            if discount is not None:
                order.apply_discount(discount)
            if not delivery.is_available(order):
                raise ValueError(f"Delivery for order #{order.id} is unavailable")
            self._deliveries[order.id] = delivery
            self._reservations[order.id] = dict(quantities)
            return order
        except Exception:
            if order is not None:
                order.reverse_cashback()
                self._order_manager.rollback_creation(order.id)
            if reserved:
                self._network.release_many(quantities)
            if created:
                self.remove_customer(customer)
            raise

    def confirm_payment(self, order_id: int) -> None:
        order = self._order_manager.get_order(order_id)
        if order.status != OrderStatus.PENDING:
            raise ValueError("Only an order in Pending status can be paid")
        self._payment_system.pay(order.customer, order.total_price)
        self._order_manager.confirm_payment(order_id)

    def ship_order(self, order_id: int) -> None:
        order = self._order_manager.get_order(order_id)
        if order.status != OrderStatus.PAID:
            raise ValueError("Only a paid order can be shipped")
        delivery = self._deliveries.get(order_id)
        if delivery is None:
            delivery = order.delivery
        if delivery is None or not delivery.is_available(order):
            raise ValueError(f"Delivery for order #{order_id} is unavailable")
        reserved = self._reservations.get(order_id, {})
        if reserved:
            self._network.write_off_many(reserved)
        self._order_manager.ship_order(order_id)
        self._reservations.pop(order_id, None)

    def confirm_delivery(self, order_id: int) -> None:
        self._order_manager.confirm_delivery(order_id)

    def cancel_order(self, order_id: int) -> None:
        order = self._order_manager.get_order(order_id)
        old_status = order.status
        if not old_status.can_transition_to(OrderStatus.CANCELLED):
            raise ValueError(f"Order #{order.id} cannot be cancelled from status {order.status.value}")
        reserved = self._reservations.get(order_id, {})
        if reserved:
            self._network.release_many(reserved)
        self._order_manager.cancel_order(order_id)
        if old_status is OrderStatus.PAID:
            self._payment_system.refund(order.customer, order.paid_amount)
        order.reverse_cashback()
        self._reservations.pop(order_id, None)

    def top_up(self, customer_name: str, amount) -> None:
        customer = self.get_customer(customer_name)
        self._payment_system.top_up(customer, amount)

    def check_product_is_free(self, product_id: int) -> None:
        active_orders = self._order_manager.active_orders_using_product(product_id)
        if len(active_orders) > 0:
            raise ValueError(f"Product #{product_id} is used by active orders: {active_orders}")

    def move_product(self, product_id: int, target_warehouse: str) -> None:
        self.check_product_is_free(product_id)
        self._network.move_product(product_id, target_warehouse)

    def remove_product(self, product_id: int) -> None:
        self.check_product_is_free(product_id)
        self._network.remove_product(product_id)

    def list_orders(self) -> str:
        return self._order_manager.list_orders()

    def get_customer_balances(self) -> dict[str, Decimal]:
        balances = {}
        for name, customer in self._customers.items():
            balances[name] = self._payment_system.balance(customer)
        return balances

    def get_statistics(self) -> dict:
        statistics = self._order_manager.get_statistics()
        statistics["balances"] = self.get_customer_balances()
        statistics["warehouses"] = self._network.summary()
        return statistics
