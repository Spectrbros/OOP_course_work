from warehouse.warehouse import Warehouse
from product.product import Product


class WarehouseNetwork:
    def __init__(self):
        self._warehouses: dict[str, Warehouse] = {}

    def add_warehouse(self, name: str, warehouse: Warehouse) -> None:
        if name in self._warehouses:
            raise ValueError(f"Warehouse '{name}' is already registered")
        warehouse.rename(name)
        self._warehouses[name] = warehouse

    def get_warehouse(self, name: str) -> Warehouse:
        if name not in self._warehouses:
            raise KeyError(f"Warehouse '{name}' not found")
        return self._warehouses[name]

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(self._warehouses.keys())

    def find_product(self, product_id: int) -> tuple[str, Warehouse, Product]:
        for name, warehouse in self._warehouses.items():
            product = warehouse.find_by_id(product_id)
            if product is not None:
                return name, warehouse, product
        raise KeyError(f"Product #{product_id} not found")

    def contains_product(self, product_id: int) -> bool:
        for warehouse in self._warehouses.values():
            if warehouse.find_by_id(product_id) is not None:
                return True
        return False

    def add_product(self, product: Product, warehouse_name: str = "main") -> Product:
        if self.contains_product(product.id):
            raise ValueError(f"Product #{product.id} already exists in the warehouse network")
        self.get_warehouse(warehouse_name).add_product(product)
        return product

    def change_price(self, product_id: int, new_price: str) -> None:
        _, warehouse, _ = self.find_product(product_id)
        warehouse.change_price(product_id, new_price)

    def change_quantity(self, product_id: int, delta: int) -> None:
        _, warehouse, _ = self.find_product(product_id)
        warehouse.change_quantity(product_id, delta)

    def move_product(self, product_id: int, target_warehouse: str) -> None:
        _, source, _ = self.find_product(product_id)
        target = self.get_warehouse(target_warehouse)
        if source is target:
            raise ValueError(f"Product #{product_id} is already in warehouse '{target_warehouse}'")
        source.move_product(product_id, target)

    def remove_product(self, product_id: int) -> None:
        _, warehouse, _ = self.find_product(product_id)
        warehouse.remove_product(product_id)

    def reserved_quantity(self, product_id: int) -> int:
        _, warehouse, _ = self.find_product(product_id)
        return warehouse.reserved_quantity(product_id)

    def available_quantity(self, product_id: int) -> int:
        _, warehouse, _ = self.find_product(product_id)
        return warehouse.available_quantity(product_id)

    def list_products(self, warehouse_name: str = "all") -> list[tuple[str, Product]]:
        names = self.names if warehouse_name == "all" else (warehouse_name,)
        products = []
        for name in names:
            warehouse = self.get_warehouse(name)
            for product in warehouse:
                products.append((name, product))
        return products

    def locations(self, quantities: dict[int, int]) -> list[tuple[int, int, Warehouse, Product]]:
        locations = []
        for product_id, quantity in quantities.items():
            if quantity <= 0:
                raise ValueError("Quantity must be positive")
            _, warehouse, product = self.find_product(product_id)
            locations.append((product_id, quantity, warehouse, product))
        return locations

    def reserve_many(self, quantities: dict[int, int]) -> None:
        locations = self.locations(quantities)
        for product_id, quantity, warehouse, _ in locations:
            if quantity > warehouse.available_quantity(product_id):
                raise ValueError(f"Not enough available quantity for product #{product_id}")
        for product_id, quantity, warehouse, _ in locations:
            warehouse.reserve(product_id, quantity)

    def release_many(self, quantities: dict[int, int]) -> None:
        locations = self.locations(quantities)
        for product_id, quantity, warehouse, _ in locations:
            if quantity > warehouse.reserved_quantity(product_id):
                raise ValueError(f"Can't release {quantity} units of product #{product_id}")
        for product_id, quantity, warehouse, _ in locations:
            warehouse.release(product_id, quantity)

    def write_off_many(self, quantities: dict[int, int]) -> None:
        locations = self.locations(quantities)
        for product_id, quantity, warehouse, product in locations:
            if quantity > warehouse.reserved_quantity(product_id) or quantity > product.quantity:
                raise ValueError(f"Can't write off {quantity} units of product #{product_id}")
        for product_id, quantity, warehouse, _ in locations:
            warehouse.write_off_reserved(product_id, quantity)

    def summary(self) -> dict:
        result = {}
        for name, warehouse in self._warehouses.items():
            result[name] = {
                "products": warehouse.size,
                "units": warehouse.total_units,
                "reserved": warehouse.total_reserved,
                "max_size": warehouse.max_size,
            }
        return result