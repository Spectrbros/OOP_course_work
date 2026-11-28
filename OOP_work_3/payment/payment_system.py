from decimal import Decimal

from customer.customer import Customer
from payment.money import round_money


class PaymentSystem:
    def __init__(self, initial_balance: str = "100000.00") -> None:
        self._initial_balance = round_money(initial_balance)
        if self._initial_balance < 0:
            raise ValueError("Initial balance can't be negative")
        self._balances: dict[int, Decimal] = {}

    @property
    def initial_balance(self) -> Decimal:
        return self._initial_balance

    def open_account(self, customer: Customer) -> None:
        if customer.id not in self._balances:
            self._balances[customer.id] = self._initial_balance

    def close_account(self, customer: Customer) -> None:
        self._balances.pop(customer.id, None)

    def balance(self, customer: Customer) -> Decimal:
        self.open_account(customer)
        return self._balances[customer.id]

    def top_up(self, customer: Customer, amount) -> None:
        amount = round_money(amount)
        if amount <= 0:
            raise ValueError("Top-up amount must be positive")
        self.open_account(customer)
        self._balances[customer.id] = round_money(self._balances[customer.id] + amount)

    def pay(self, customer: Customer, amount) -> None:
        amount = round_money(amount)
        balance = self.balance(customer)
        if balance < amount:
            raise ValueError(f"Insufficient funds: balance {balance:.2f} RUB, required {amount:.2f} RUB")
        self._balances[customer.id] = round_money(balance - amount)

    def refund(self, customer: Customer, amount) -> None:
        amount = round_money(amount)
        self.open_account(customer)
        self._balances[customer.id] = round_money(self._balances[customer.id] + amount)
