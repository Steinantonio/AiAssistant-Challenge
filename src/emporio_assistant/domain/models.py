"""Registros do domínio. Dinheiro é sempre ``Decimal``."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import StrEnum


class ProductStatus(StrEnum):
    ACTIVE = "active"
    DISCONTINUED = "discontinued"
    COMING_SOON = "coming_soon"


class Availability(StrEnum):
    AVAILABLE = "available"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"
    COMING_SOON = "coming_soon"


class OrderStatus(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PurchaseChannel(StrEnum):
    ONLINE = "online"
    STORE = "store"


@dataclass(frozen=True)
class Category:
    category_id: int
    name: str
    description: str | None = None


@dataclass(frozen=True)
class Product:
    product_id: int
    name: str
    category_id: int
    price_brl: Decimal
    stock_quantity: int
    status: ProductStatus
    description: str | None
    specs: Mapping[str, str] = field(default_factory=dict)
    data_warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class Promotion:
    promotion_id: int
    product_id: int
    discount_percent: Decimal
    description: str
    is_active: bool


@dataclass(frozen=True)
class Customer:
    """Só o nome: e-mail, telefone, endereço e cidade não entram no sistema."""

    customer_id: int
    name: str

    @property
    def first_name(self) -> str:
        return self.name.split()[0]


@dataclass(frozen=True)
class OrderItem:
    product_id: int
    quantity: int


@dataclass(frozen=True)
class Order:
    order_id: int
    customer_id: int
    order_date: date
    status: OrderStatus
    total_brl: Decimal
    payment_method: str
    tracking_code: str | None
    estimated_delivery: date | None
    purchase_channel: PurchaseChannel
    delivered_at: date | None
    items: tuple[OrderItem, ...]
