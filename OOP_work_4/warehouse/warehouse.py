from product.product import Product, Price
from payment.money import round_money
from logging_service.log_event import LogEvent, LogLevel, LogSource
from logging_service.logger import ILogger
from logging_service.loggers import NullLogger
import copy


class WarehouseIterator:
    def __init__(self, products):
        self._products = products
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._products):
            raise StopIteration
        product = self._products[self._index]
        self._index += 1
        return product


class Warehouse:
    def __init__(self, max_size: int, logger: ILogger | None = None, name: str = "warehouse"):
        if max_size <= 0:
            raise ValueError("Warehouse size must be greater than zero")
        self._products = []
        self._max_size = max_size
        self._current_size = 0
        self._reserved: dict[int, int] = {}
        self._logger = logger if logger is not None else NullLogger()
        self._name = name

    def __deepcopy__(self, memo):
        cls = type(self)
        new = cls.__new__(cls)
        memo[id(self)] = new
        new._max_size = self._max_size
        new._current_size = self._current_size
        new._products = [product.clone() for product in self._products]
        new._reserved = {}
        new._logger = self._logger
        new._name = self._name
        for product in new._products:
            product._warehouse = new
        return new

    def __iter__(self):
        return WarehouseIterator(self._products)

    def copy(self) -> 'Warehouse':
        return copy.deepcopy(self)

    @property
    def size(self) -> int:
        return self._current_size

    @property
    def max_size(self) -> int:
        return self._max_size

    @property
    def name(self) -> str:
        return self._name

    def rename(self, name: str) -> None:
        self._name = name

    def log(self, source: str, message: str, level: LogLevel = LogLevel.INFO) -> None:
        self._logger.log(LogEvent.now(level, source, message))

    @property
    def products(self) -> list:
        return self._products

    @property
    def total_units(self) -> int:
        return sum(product.quantity for product in self._products)

    @property
    def total_reserved(self) -> int:
        return sum(self._reserved.values())

    def add_product(self, product: Product):
        if self._current_size >= self._max_size:
            raise ValueError("Warehouse is full")
        if self.find_by_id(product.id) is not None:
            raise ValueError(f"Product with ID {product.id} already exists in the warehouse")
        existing = self.find_similar(product.type, product.name, product.price, product.weight)
        if existing is not None:
            raise ValueError(f"Product with the same parameters already exists: ID {existing.id}. Use change quantity {existing.id} <delta>")
        self._products.append(product)
        product._warehouse = self
        self._current_size += 1
        self.log(LogSource.WAREHOUSE, f"warehouse {self._name}: received {product.quantity} units: {product}")

    def remove_by_id(self, id: int) -> bool:
        if id < 1:
            raise ValueError("Product ID can't be less than 1")
        if self.reserved_quantity(id) > 0:
            raise ValueError(f"Product with ID {id} is reserved by an active order")
        for index, product in enumerate(self._products):
            if product.id == id:
                del self._products[index]
                self._current_size -= 1
                self._reserved.pop(id, None)
                product._warehouse = None
                self.log(LogSource.WAREHOUSE, f"warehouse {self._name}: wrote off product: {product}")
                return True
        return False

    def remove_by_index(self, index: int) -> bool:
        if 0 <= index < len(self._products):
            product = self._products[index]
            if self.reserved_quantity(product.id) > 0:
                raise ValueError(f"Product with ID {product.id} is reserved by an active order")
            del self._products[index]
            self._current_size -= 1
            self._reserved.pop(product.id, None)
            product._warehouse = None
            self.log(LogSource.WAREHOUSE, f"warehouse {self._name}: wrote off product: {product}")
            return True
        else:
            raise IndexError("Index out of range")

    def find_by_id(self, product_id: int) -> Product | None:
        if product_id < 1:
            raise ValueError("Product ID doesn't exist")
        for product in self._products:
            if product.id == product_id:
                return product
        return None

    def find_by_category(self, category: str) -> list:
        one_category_list = []
        for product in self._products:
            if product.category == category:
                one_category_list.append(product)
        return one_category_list

    def find_by_price(self, price: Price) -> list:
        one_price_list = []
        for product in self._products:
            if product.price == price.value:
                one_price_list.append(product)
        return one_price_list

    def find_similar(self, product_type: str, name: str, price, weight: float) -> Product | None:
        price_value = round_money(price)
        for product in self._products:
            if product.type == product_type and product.name == name and product.price == price_value and product.weight == weight:
                return product
        return None

    def reserved_quantity(self, product_id: int) -> int:
        return self._reserved.get(product_id, 0)

    def available_quantity(self, product_id: int) -> int:
        product = self.find_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} wasn't found in the warehouse")
        return product.quantity - self.reserved_quantity(product_id)

    def reserve(self, product_id: int, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Reserved quantity must be positive")
        available = self.available_quantity(product_id)
        if quantity > available:
            raise ValueError(f"Not enough available quantity for product #{product_id}: requested {quantity}, available {available}")
        self._reserved[product_id] = self.reserved_quantity(product_id) + quantity

    def release(self, product_id: int, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Released quantity must be positive")
        reserved = self.reserved_quantity(product_id)
        if quantity > reserved:
            raise ValueError(f"Can't release {quantity} units of product #{product_id}: only {reserved} reserved")
        new_reserved = reserved - quantity
        if new_reserved == 0:
            self._reserved.pop(product_id, None)
        else:
            self._reserved[product_id] = new_reserved

    def write_off_reserved(self, product_id: int, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Written off quantity must be positive")
        reserved = self.reserved_quantity(product_id)
        if quantity > reserved:
            raise ValueError(f"Can't write off {quantity} units of product #{product_id}: only {reserved} reserved")
        product = self.find_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} wasn't found in the warehouse")
        if quantity > product.quantity:
            raise ValueError(f"Not enough stock for product #{product_id}: requested {quantity}, stock {product.quantity}")
        product.change_quantity(-quantity)
        new_reserved = reserved - quantity
        if new_reserved == 0:
            self._reserved.pop(product_id, None)
        else:
            self._reserved[product_id] = new_reserved
        self.log(LogSource.WAREHOUSE, f"warehouse {self._name}: shipped {quantity} units of {product.name}")

    def change_price(self, product_id: int, new_price: str, changed_by: str = "admin") -> None:
        product = self.find_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} wasn't found in the warehouse")
        price = Price(new_price)
        if product.price == price.value:
            raise ValueError(f"Product #{product_id} already has price {price.value:.2f} RUB")
        old_price = product.price
        product.set_price(price)
        self.log(LogSource.PRICE, f"price change: {product.name}: {old_price:.2f} -> {price.value:.2f} (user: {changed_by})")

    def change_quantity(self, product_id: int, delta: int) -> None:
        product = self.find_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} wasn't found in the warehouse")
        if delta == 0:
            raise ValueError("Quantity delta can't be zero")
        if delta < 0 and product.quantity + delta < self.reserved_quantity(product_id):
            raise ValueError(f"Can't reduce product #{product_id} below the reserved quantity {self.reserved_quantity(product_id)}")
        product.change_quantity(delta)
        self.log(LogSource.WAREHOUSE, f"warehouse {self._name}: stock of {product.name} changed to {product.quantity}")

    def remove_product(self, product_id: int) -> None:
        product = self.find_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} wasn't found in the warehouse")
        self.remove_by_id(product_id)

    def move_product(self, product_id: int, other_warehouse: "Warehouse") -> None:
        product = self.find_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} wasn't found in the warehouse")
        if self.reserved_quantity(product_id) > 0:
            raise ValueError(f"Product with ID {product_id} is reserved by an active order and can't be moved")
        product.transfer_to(other_warehouse)
        self.log(LogSource.WAREHOUSE, f"warehouse {self._name}: moved {product.name} to warehouse {other_warehouse.name}")

    def __str__(self) -> str:
        if len(self._products) == 0:
            stock = "empty"
        else:
            stock = ", ".join(f"{product.name}={product.quantity}" for product in self._products)
        return f"Warehouse {self._name}: {stock} (capacity {self._current_size}/{self._max_size})"

    def short_info(self) -> str:
        if len(self._products) == 0:
            return "Warehouse is empty."
        lines = []
        for product in self._products:
            lines.append(product.short_info())
        return "\n".join(lines)
