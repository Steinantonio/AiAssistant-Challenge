"""Contexto montado pelo servidor e definição de tool."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class DemoCustomerContext:
    """Cliente fictício escolhido na inicialização. Não é autenticação."""

    customer_id: int
    first_name: str


@dataclass(frozen=True)
class TurnContext:
    customer: DemoCustomerContext
    now: datetime


@dataclass(frozen=True)
class ToolSchema:
    name: str
    description: str
    input_schema: Mapping[str, Any]
    output_schema: Mapping[str, Any]


# Recebe argumentos já validados e devolve um dicionário pronto para JSON
# (dinheiro como número com duas casas).
ToolHandler = Callable[[Mapping[str, Any], TurnContext], dict[str, Any]]
