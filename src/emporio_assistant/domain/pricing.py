"""Disponibilidade, preços e consistência de pedidos (manual §3, §3.1 e §6.2)."""

import re
from collections.abc import Mapping
from decimal import ROUND_HALF_UP, Decimal

from .models import Availability, Order, Product, ProductStatus

CENT = Decimal("0.01")
PIX_DISCOUNT_PERCENT = Decimal("5")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def availability(product: Product) -> Availability:
    """O status do arquivo prevalece sobre o estoque."""
    if product.status is ProductStatus.DISCONTINUED:
        return Availability.DISCONTINUED
    if product.status is ProductStatus.COMING_SOON:
        return Availability.COMING_SOON
    return Availability.AVAILABLE if product.stock_quantity > 0 else Availability.OUT_OF_STOCK


def discounted_price(price: Decimal, percent: Decimal) -> Decimal:
    return money(price * (Decimal(100) - percent) / Decimal(100))


def pix_price(price: Decimal) -> Decimal:
    """Vale somente sobre preço de tabela, nunca sobre preço promocional."""
    return discounted_price(price, PIX_DISCOUNT_PERCENT)


def installment_count(payment_method: str) -> int | None:
    match = re.fullmatch(r"credit_(\d{1,2})x", payment_method)
    return int(match.group(1)) if match else None


def installment_minimum(installments: int) -> Decimal:
    """Faixas da §3.1."""
    if installments <= 3:
        return Decimal(50)
    return Decimal(80) if installments <= 6 else Decimal(100)


def installment_within_minimum(total: Decimal, installments: int) -> bool:
    return total / installments >= installment_minimum(installments)


def expected_order_total(order: Order, products: Mapping[int, Product]) -> Decimal:
    gross = sum((products[item.product_id].price_brl * item.quantity for item in order.items), Decimal(0))
    return pix_price(gross) if order.payment_method == "pix" else money(gross)


def order_warnings(order: Order, products: Mapping[int, Product]) -> tuple[str, ...]:
    warnings = []
    if money(order.total_brl) != expected_order_total(order, products):
        warnings.append("total_differs_from_items")
    if any(products[item.product_id].status is ProductStatus.COMING_SOON for item in order.items):
        warnings.append("item_not_on_sale")
    return tuple(warnings)
