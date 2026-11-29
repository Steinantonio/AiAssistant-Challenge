"""Composição: liga adaptadores, tools e casos de uso."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from ..application.answer_message import AnswerMessage
from ..application.catalog_schema import with_catalog_categories
from ..application.context import DemoCustomerContext, ToolHandler
from ..application.dispatcher import ToolDispatcher
from ..application.llm import LLMClient
from ..application.tools.lookup_order import LookupOrder
from ..application.tools.request_handoff import RequestHandoff
from ..application.tools.search_policy import SearchPolicy
from ..application.tools.search_products import SearchProducts
from ..infrastructure.clock import SystemClock
from ..infrastructure.contract_loader import load_tool_schemas
from ..infrastructure.curation import load_dataset
from ..infrastructure.openai_llm import OpenAICompatibleLLM
from ..infrastructure.policy_index import load_policy_index
from .config import ConfigError, Settings

# Instalação editável: a raiz do repositório guarda os dados e o contrato.
PROJECT_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class Assistant:
    answer: AnswerMessage
    customer: DemoCustomerContext
    clock: SystemClock


def build_handlers(root: Path) -> tuple[dict[str, ToolHandler], object]:
    """Tools sobre os dados tratados. Levanta ``DataUnavailable`` se a carga falhar."""
    dataset = load_dataset(root / "data")
    index = load_policy_index(root / "data")
    handlers: dict[str, ToolHandler] = {
        "search_products": SearchProducts(dataset.catalog),
        "search_policy": SearchPolicy(index),
        "lookup_order": LookupOrder(dataset.orders, dataset.catalog),
        "request_handoff": RequestHandoff(dataset.orders),
    }
    return handlers, dataset


def build_assistants(
    settings: Settings,
    customer_ids: Sequence[int],
    root: Path = PROJECT_ROOT,
    llm: LLMClient | None = None,
    overrides: Mapping[str, ToolHandler] | None = None,
) -> dict[int, Assistant]:
    """Um caso de uso por cliente, com dados, tools e provedor carregados uma única vez.

    ``llm`` e ``overrides`` permitem testes e injeção de falha na avaliação.
    """
    handlers, dataset = build_handlers(root)
    handlers.update(overrides or {})
    try:
        clock = SystemClock(settings.reference_datetime)
    except ValueError:
        raise ConfigError("Data de referência inválida. Use, por exemplo, 2026-03-25T10:00:00.") from None
    contexts = []
    for customer_id in customer_ids:
        customer = dataset.orders.customer(customer_id)
        if customer is None:
            raise ConfigError(f"Cliente de demonstração {customer_id} não existe.")
        contexts.append(DemoCustomerContext(customer.customer_id, customer.first_name))
    llm = llm or OpenAICompatibleLLM(
        settings.base_url,
        settings.api_key,
        settings.model,
        timeout=settings.timeout_seconds,
        max_retries=settings.max_retries,
    )
    schemas = load_tool_schemas(root / "docs" / "contracts" / "agent-tools.schema.json")
    dispatcher = ToolDispatcher(handlers, with_catalog_categories(schemas, dataset.catalog.categories()))
    return {
        context.customer_id: Assistant(AnswerMessage(llm, dispatcher, clock, context), context, clock)
        for context in contexts
    }


def build_assistant(
    settings: Settings,
    root: Path = PROJECT_ROOT,
    llm: LLMClient | None = None,
    overrides: Mapping[str, ToolHandler] | None = None,
) -> Assistant:
    assistants = build_assistants(settings, [settings.customer_id], root, llm, overrides)
    return assistants[settings.customer_id]
