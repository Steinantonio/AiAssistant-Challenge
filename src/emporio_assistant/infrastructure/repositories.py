"""Repositórios em memória, montados uma vez a partir dos dados tratados (Silver)."""

from collections.abc import Iterable, Mapping
from types import MappingProxyType

from ..domain.models import Category, Customer, Order, Product, Promotion


class InMemoryCatalogRepository:
    def __init__(
        self,
        categories: Iterable[Category],
        products: Iterable[Product],
        promotions: Iterable[Promotion],
    ) -> None:
        self._categories = tuple(categories)
        self._products = {product.product_id: product for product in products}
        self._promotions = tuple(promotions)

    def categories(self) -> tuple[Category, ...]:
        return self._categories

    def products(self) -> Mapping[int, Product]:
        # Visão somente leitura: quem consulta não altera o catálogo.
        return MappingProxyType(self._products)

    def promotions(self) -> tuple[Promotion, ...]:
        return self._promotions


class InMemoryOrderRepository:
    def __init__(self, customers: Iterable[Customer], orders: Iterable[Order]) -> None:
        self._customers = {customer.customer_id: customer for customer in customers}
        self._orders = tuple(sorted(orders, key=lambda order: order.order_id))

    def orders_for_customer(self, customer_id: int) -> tuple[Order, ...]:
        return tuple(order for order in self._orders if order.customer_id == customer_id)

    def customer(self, customer_id: int) -> Customer | None:
        return self._customers.get(customer_id)
