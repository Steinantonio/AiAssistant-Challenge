"""Dados mínimos em memória para testar tools e orquestração sem arquivos."""

import json
from datetime import date
from decimal import Decimal

from emporio_assistant.application.answer_message import AnswerMessage
from emporio_assistant.application.catalog_schema import with_catalog_categories
from emporio_assistant.application.context import DemoCustomerContext, TurnContext
from emporio_assistant.application.dispatcher import ToolDispatcher
from emporio_assistant.application.llm import LLMResponse, ToolCall
from emporio_assistant.application.ports import DataUnavailable, PolicyPassage, PolicySearchResult
from emporio_assistant.application.tools.lookup_order import LookupOrder
from emporio_assistant.application.tools.request_handoff import RequestHandoff
from emporio_assistant.application.tools.search_policy import SearchPolicy
from emporio_assistant.application.tools.search_products import SearchProducts
from emporio_assistant.domain.models import (
    Category,
    Customer,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    ProductStatus,
    Promotion,
    PurchaseChannel,
)
from emporio_assistant.infrastructure.contract_loader import load_tool_schemas
from tests.conftest import ROOT
from tests.fakes import FakeClock, FakeLLM, moment

CONTRACT = load_tool_schemas(ROOT / "docs" / "contracts" / "agent-tools.schema.json")
CUSTOMER = DemoCustomerContext(2, "Ana")


def _product(product_id, name, price, stock=5, status=ProductStatus.ACTIVE, warnings=()):
    return Product(product_id, name, 5, Decimal(price), stock, status, "Descrição", {}, warnings)


class Catalog:
    def categories(self):
        return [
            Category(5, "Violões", "Violões clássicos e folk"),
            Category(8, "Cordas Orquestrais", "Violinos e contrabaixos acústicos"),
        ]

    def products(self):
        items = [
            _product(95, "Takamine GD20 Dreadnought Natural", "2199"),
            _product(83, "Tagima Memphis AC-39 Nylon Natural", "429.90"),
            _product(96, "Giannini GF-3D Dreadnought Sunburst", "799.90", stock=0),
            _product(94, "Taylor 110e Dreadnought Natural", "5999"),
            _product(113, "Shelby SN-7C 7 Cordas", "749", status=ProductStatus.DISCONTINUED),
        ]
        return {item.product_id: item for item in items}

    def promotions(self):
        return [Promotion(1, 94, Decimal(8), "Desconto Exclusivo", True)]


def _order(order_id, customer_id, product_id=83):
    return Order(
        order_id,
        customer_id,
        date(2026, 3, 16),
        OrderStatus.DELIVERED,
        Decimal("429.90"),
        "debit",
        "BRZZ2100021BR",
        date(2026, 3, 20),
        PurchaseChannel.ONLINE,
        date(2026, 3, 20),
        (OrderItem(product_id, 1),),
    )


class Orders:
    def orders_for_customer(self, customer_id):
        return [order for order in (_order(21, 2), _order(1, 3)) if order.customer_id == customer_id]

    def customer(self, customer_id):
        return Customer(customer_id, "Ana Teste")


class Policies:
    def search(self, query, max_results):
        passage = PolicyPassage("4.1", "Direito de Arrependimento", 4, "Taxa fixa de R$ 35,00.", "2.1")
        return PolicySearchResult((passage,))


class Broken:
    def __init__(self, error: Exception) -> None:
        self.error = error

    def search(self, query, max_results):
        raise self.error


SCHEMAS = with_catalog_categories(CONTRACT, Catalog().categories())


def dispatcher(policies=None, **options):
    handlers = {
        "search_products": SearchProducts(Catalog()),
        "search_policy": SearchPolicy(policies or Policies()),
        "lookup_order": LookupOrder(Orders(), Catalog()),
        "request_handoff": RequestHandoff(Orders()),
    }
    return ToolDispatcher(handlers, SCHEMAS, **options)


def unavailable():
    return Broken(DataUnavailable("manual"))


def context(now="2026-03-25T10:00:00"):
    return TurnContext(CUSTOMER, moment(now))


def calls(*requests: tuple[str, dict]) -> LLMResponse:
    return LLMResponse(
        "",
        tuple(ToolCall(f"c{i}", name, json.dumps(args)) for i, (name, args) in enumerate(requests)),
    )


def say(text: str) -> LLMResponse:
    return LLMResponse(text)


def assistant(*steps, policies=None, now="2026-03-25T10:00:00"):
    llm = FakeLLM(*steps)
    return AnswerMessage(llm, dispatcher(policies), FakeClock(now), CUSTOMER), llm
