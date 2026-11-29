"""Pedidos do cliente de demonstração. O dono vem do servidor, nunca dos argumentos."""

from collections.abc import Mapping
from datetime import date
from typing import Any

from ...domain.models import Order, Product
from ...domain.pricing import money, order_warnings
from ...domain.withdrawal import compute_withdrawal
from ..context import TurnContext
from ..ports import CatalogRepository, OrderRepository


class LookupOrder:
    def __init__(self, orders: OrderRepository, catalog: CatalogRepository) -> None:
        self._orders = orders
        self._catalog = catalog

    def __call__(self, arguments: Mapping[str, Any], context: TurnContext) -> dict[str, Any]:
        owned = self._orders.orders_for_customer(context.customer.customer_id)
        wanted = arguments.get("order_id")
        if wanted is not None:
            owned = [order for order in owned if order.order_id == wanted]
        products = self._catalog.products()
        today = context.now.date()
        return {
            "orders": [_record(order, products, today) for order in owned],
            # Pedido alheio e pedido inexistente são indistinguíveis.
            "not_found": wanted is not None and not owned,
        }


def _iso(value: date | None) -> str | None:
    return None if value is None else value.isoformat()


def _record(order: Order, products: Mapping[int, Product], today: date) -> dict[str, Any]:
    withdrawal = compute_withdrawal(order, today)
    return {
        "order_id": order.order_id,
        "status": order.status.value,
        "purchase_channel": order.purchase_channel.value,
        "order_date": order.order_date.isoformat(),
        "estimated_delivery": _iso(order.estimated_delivery),
        "delivered_at": _iso(order.delivered_at),
        "withdrawal": {
            "status": withdrawal.status.value,
            "deadline": _iso(withdrawal.deadline),
            "days_since_delivery": withdrawal.days_since_delivery,
        },
        "tracking_code": order.tracking_code,
        "payment_method": order.payment_method,
        "total_brl": float(money(order.total_brl)),
        "items": [
            {"product_id": item.product_id, "name": products[item.product_id].name, "quantity": item.quantity}
            for item in order.items
        ],
        "data_warnings": list(order_warnings(order, products)),
        "source_ref": f"order:{order.order_id}",
    }
