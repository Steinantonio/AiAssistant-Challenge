"""Portas que a infraestrutura implementa."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from ..domain.models import Category, Customer, Order, Product, Promotion


class DataUnavailable(Exception):
    """Uma fonte essencial não carregou ou é inválida."""


@dataclass(frozen=True)
class PolicyPassage:
    section_id: str
    title: str
    page: int
    text: str
    source_version: str


@dataclass(frozen=True)
class PolicyConflict:
    conflict_id: str
    section_ids: tuple[str, ...]
    note: str


@dataclass(frozen=True)
class PolicySearchResult:
    passages: tuple[PolicyPassage, ...]
    conflicts: tuple[PolicyConflict, ...] = ()


class CatalogRepository(Protocol):
    def categories(self) -> Sequence[Category]: ...

    def products(self) -> Mapping[int, Product]: ...

    def promotions(self) -> Sequence[Promotion]: ...


class OrderRepository(Protocol):
    def orders_for_customer(self, customer_id: int) -> Sequence[Order]: ...

    def customer(self, customer_id: int) -> Customer | None: ...


class PolicyIndex(Protocol):
    def search(self, query: str, max_results: int) -> PolicySearchResult: ...


class Clock(Protocol):
    def now(self) -> datetime:
        """Data e hora com fuso ``America/Campo_Grande``."""
        ...
