from delivery.courier_delivery import CourierDelivery
from delivery.pickup_delivery import PickupDelivery
from delivery.post_delivery import PostDelivery
from delivery.delivery_proxy import DeliveryProxy


class DeliveryService:
    _DELIVERY_TYPES = {
        "courier": CourierDelivery,
        "post": PostDelivery,
        "pickup": PickupDelivery,
    }

    @classmethod
    def create_delivery(cls, delivery_type: str) -> DeliveryProxy:
        key = delivery_type.lower()
        if key not in cls._DELIVERY_TYPES:
            raise ValueError(f"Unknown delivery type: {delivery_type}")
        return DeliveryProxy(cls._DELIVERY_TYPES[key]())

    @classmethod
    def types(cls) -> tuple[str, ...]:
        return tuple(cls._DELIVERY_TYPES.keys())
