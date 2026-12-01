from __future__ import annotations

from typing import TYPE_CHECKING

from discount.discount import Discount
from logging_service.log_event import LogEvent, LogLevel, LogSource

if TYPE_CHECKING:
    from order.order import Order


class FreeDeliveryDiscount(Discount):
    @property
    def name(self) -> str:
        return "Free delivery"

    def apply(self, order: Order) -> None:
        previous_cost = order.delivery_cost
        order.apply_free_delivery_discount()
        order.logger.log(LogEvent.now(LogLevel.INFO, LogSource.DISCOUNT, f"{self.name}: canceled {previous_cost:.2f} RUB"))