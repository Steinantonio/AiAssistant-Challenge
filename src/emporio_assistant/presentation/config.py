"""Configuração a partir do ambiente e do ``.env`` local."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

REQUIRED = ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY")
DEFAULT_CUSTOMER_ID = 2


class ConfigError(Exception):
    """Mensagem pronta para a pessoa, sem valores de configuração."""


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_key: str
    model: str
    timeout_seconds: float
    max_retries: int
    customer_id: int
    reference_datetime: str | None

    def __repr__(self) -> str:  # a chave nunca aparece em log ou traceback
        return f"Settings(model={self.model!r}, customer_id={self.customer_id})"


def read_env_file(path: Path) -> dict[str, str]:
    """Linhas ``NOME=valor``; comentários e linhas vazias são ignorados."""
    if not path.is_file():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, separator, value = line.strip().partition("=")
        if separator and not name.startswith("#"):
            values[name.strip()] = value.strip().strip("\"'")
    return values


def load_settings(
    env_file: Path,
    environ: Mapping[str, str],
    customer_id: int | None = None,
    reference_datetime: str | None = None,
) -> Settings:
    """Opções de linha de comando vencem o ambiente, que vence o ``.env``."""
    values = {**read_env_file(env_file), **{name: value for name, value in environ.items() if value}}
    missing = [name for name in REQUIRED if not values.get(name)]
    if missing:
        raise ConfigError(
            f"Configuração ausente: {', '.join(missing)}. "
            "Copie .env.example para .env e preencha esses campos."
        )
    try:
        settings = Settings(
            base_url=values["LLM_BASE_URL"],
            api_key=values["LLM_API_KEY"],
            model=values["LLM_MODEL"],
            timeout_seconds=float(values.get("LLM_TIMEOUT_SECONDS") or 20),
            max_retries=int(values.get("LLM_MAX_RETRIES") or 1),
            customer_id=customer_id
            if customer_id is not None
            else int(values.get("DEMO_CUSTOMER_ID") or DEFAULT_CUSTOMER_ID),
            reference_datetime=reference_datetime or values.get("REFERENCE_DATETIME") or None,
        )
        if settings.timeout_seconds <= 0 or settings.max_retries < 0:
            raise ValueError
        return settings
    except ValueError:
        raise ConfigError(
            "Valor inválido em LLM_TIMEOUT_SECONDS, LLM_MAX_RETRIES ou DEMO_CUSTOMER_ID."
        ) from None
