"""Relógio do sistema, com data de referência opcional para demonstrações."""

from datetime import datetime
from zoneinfo import ZoneInfo

STORE_TIMEZONE = ZoneInfo("America/Campo_Grande")


class SystemClock:
    def __init__(self, reference: str | None = None) -> None:
        """``reference`` em ISO 8601; sem fuso, vale o da loja. Levanta ``ValueError``."""
        self._fixed = None
        if reference:
            fixed = datetime.fromisoformat(reference)
            self._fixed = (
                fixed.astimezone(STORE_TIMEZONE) if fixed.tzinfo else fixed.replace(tzinfo=STORE_TIMEZONE)
            )

    def now(self) -> datetime:
        return self._fixed or datetime.now(STORE_TIMEZONE)
