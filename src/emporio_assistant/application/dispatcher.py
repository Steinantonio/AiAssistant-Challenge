"""Único caminho entre o modelo e o código: allowlist, validação, limite e erros seguros."""

import json
import logging
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from jsonschema import Draft202012Validator

from .context import ToolHandler, ToolSchema, TurnContext
from .ports import DataUnavailable

MAX_CALLS_PER_MESSAGE = 5
HANDOFF_ERRORS = frozenset({"limit_exceeded", "data_unavailable", "internal_error"})

_MESSAGES = {
    "unknown_tool": "Ferramenta não disponível.",
    "limit_exceeded": "Limite de consultas desta mensagem atingido.",
    "data_unavailable": "Não foi possível consultar os dados agora.",
    "internal_error": "A consulta falhou.",
}
_log = logging.getLogger(__name__)


@dataclass(frozen=True)
class ToolOutcome:
    name: str
    payload: dict[str, Any]
    error_code: str | None = None
    source_refs: tuple[str, ...] = ()


class ToolDispatcher:
    def __init__(
        self,
        handlers: Mapping[str, ToolHandler],
        schemas: Sequence[ToolSchema],
        max_calls: int = MAX_CALLS_PER_MESSAGE,
    ) -> None:
        self.tools = tuple(schema for schema in schemas if schema.name in handlers)
        missing = set(handlers) - {schema.name for schema in self.tools}
        if missing:
            raise ValueError(f"tools sem contrato: {sorted(missing)}")
        self._handlers = dict(handlers)
        self._inputs = {tool.name: Draft202012Validator(tool.input_schema) for tool in self.tools}
        self._outputs = {tool.name: Draft202012Validator(tool.output_schema) for tool in self.tools}
        self._schemas = {tool.name: tool.input_schema for tool in self.tools}
        self._max_calls = max_calls

    def call(self, name: str, arguments_json: str, context: TurnContext, call_index: int) -> ToolOutcome:
        """``call_index`` começa em zero e conta também as chamadas rejeitadas."""
        started = time.perf_counter()
        outcome = self._execute(name, arguments_json, context, call_index)
        # Somente metadados: nunca mensagem, argumentos ou dados do cliente.
        _log.info(
            "tool=%s resultado=%s ms=%d",
            name if name in self._handlers else "desconhecida",
            outcome.error_code or "ok",
            (time.perf_counter() - started) * 1000,
        )
        return outcome

    def _execute(self, name: str, arguments_json: str, context: TurnContext, call_index: int) -> ToolOutcome:
        if call_index >= self._max_calls:
            return _failure(name, "limit_exceeded")
        if name not in self._handlers:
            return _failure(name, "unknown_tool")
        arguments, problem = self._parse(name, arguments_json)
        if problem:
            return _failure(name, "invalid_arguments", problem)
        try:
            payload = self._handlers[name](arguments, context)
        except DataUnavailable:
            return _failure(name, "data_unavailable")
        except Exception as error:  # nada interno chega ao modelo
            _log.error("tool=%s falhou: %s", name, type(error).__name__)
            return _failure(name, "internal_error")
        if not self._outputs[name].is_valid(payload):
            _log.error("tool=%s devolveu saída fora do contrato", name)
            return _failure(name, "internal_error")
        return ToolOutcome(name, payload, source_refs=tuple(_source_refs(payload)))

    def _parse(self, name: str, arguments_json: str) -> tuple[dict[str, Any], str | None]:
        try:
            raw = json.loads(arguments_json or "{}", parse_constant=_reject_constant)
        except ValueError:
            return {}, "Argumentos não são JSON válido."
        if not isinstance(raw, dict):
            return {}, "Argumentos devem ser um objeto."
        # Opcionais são publicados como anuláveis: null significa ausente.
        arguments = {key: value for key, value in raw.items() if value is not None}
        error = next(iter(self._inputs[name].iter_errors(arguments)), None)
        if error is not None:
            where = ".".join(str(part) for part in error.path) or "objeto"
            return {}, f"Argumento inválido em '{where}': {error.message}"
        # O JSON Schema aceita 3.0 como inteiro; o código precisa receber 3.
        properties = self._schemas[name].get("properties", {})
        for key, value in arguments.items():
            if properties.get(key, {}).get("type") == "integer":
                arguments[key] = int(value)
        return arguments, None


def _reject_constant(value: str) -> None:
    """``NaN`` e ``Infinity`` não são JSON e desligariam filtros."""
    raise ValueError(value)


def _failure(name: str, code: str, message: str | None = None) -> ToolOutcome:
    text = (message or _MESSAGES[code])[:200]
    return ToolOutcome(name, {"error": {"code": code, "message": text}}, error_code=code)


def _source_refs(value: Any):
    if isinstance(value, Mapping):
        for key, item in value.items():
            if key == "source_ref":
                yield item
            else:
                yield from _source_refs(item)
    elif isinstance(value, list):
        for item in value:
            yield from _source_refs(item)
