"""Proteção da cota e memória limitada. Tudo vive no processo: reiniciar zera."""

import secrets
import threading
import time
from collections import Counter, deque
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date

from ...application.answer_message import Conversation

PER_MINUTE = 10
PER_CLIENT_PER_DAY = 30  # um visitante não consome sozinho o teto do serviço
DAILY_CAP = 100  # teto máximo aprovado; a configuração só pode reduzir
SESSION_TTL_SECONDS = 30 * 60
MAX_SESSIONS = 200
_MAX_TRACKED_CLIENTS = 1000


class RateLimiter:
    def __init__(
        self,
        daily_cap: int = DAILY_CAP,
        per_minute: int = PER_MINUTE,
        monotonic: Callable[[], float] = time.monotonic,
        today: Callable[[], date] = date.today,
        per_client_per_day: int = PER_CLIENT_PER_DAY,
    ) -> None:
        self.daily_cap = min(daily_cap, DAILY_CAP)
        self._per_minute = per_minute
        self._per_client_per_day = per_client_per_day
        # Só mensagens aceitas entram: o teto do serviço limita o tamanho.
        self._used_by_client: Counter[str] = Counter()
        self._monotonic = monotonic
        self._today = today
        self._recent: dict[str, deque[float]] = {}
        self._day = today()
        self._used_today = 0
        self._lock = threading.Lock()

    def refusal(self, client: str) -> str | None:
        """Registra a mensagem, ou devolve o motivo da recusa sem contá-la."""
        with self._lock:
            now = self._monotonic()
            if self._today() != self._day:
                self._day, self._used_today = self._today(), 0
                self._used_by_client.clear()
            if self._used_today >= self.daily_cap:
                return "O limite diário da demonstração foi atingido. Volte amanhã."
            if self._used_by_client[client] >= self._per_client_per_day:
                return (
                    f"Você atingiu o limite de {self._per_client_per_day} mensagens por dia "
                    "desta demonstração. Volte amanhã."
                )
            if len(self._recent) >= _MAX_TRACKED_CLIENTS:
                self._recent = {k: v for k, v in self._recent.items() if v and now - v[-1] < 60}
            times = self._recent.setdefault(client, deque())
            while times and now - times[0] >= 60:
                times.popleft()
            if len(times) >= self._per_minute:
                return "Muitas mensagens em pouco tempo. Aguarde um minuto."
            times.append(now)
            self._used_today += 1
            self._used_by_client[client] += 1
            return None


@dataclass
class Session:
    persona_key: str
    conversation: Conversation = field(default_factory=Conversation)
    last_used: float = 0.0
    lock: threading.Lock = field(default_factory=threading.Lock)


class SessionStore:
    def __init__(
        self,
        ttl_seconds: float = SESSION_TTL_SECONDS,
        max_sessions: int = MAX_SESSIONS,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self._ttl = ttl_seconds
        self._max = max_sessions
        self._monotonic = monotonic
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()

    def __len__(self) -> int:
        return len(self._sessions)

    def get(self, session_id: str) -> Session | None:
        with self._lock:
            self._drop_expired()
            session = self._sessions.get(session_id)
            if session is not None:
                session.last_used = self._monotonic()
            return session

    def create(self, persona_key: str) -> tuple[str, Session]:
        with self._lock:
            self._drop_expired()
            while len(self._sessions) >= self._max:
                oldest = min(self._sessions, key=lambda key: self._sessions[key].last_used)
                del self._sessions[oldest]
            session_id = secrets.token_urlsafe(24)
            session = Session(persona_key, last_used=self._monotonic())
            self._sessions[session_id] = session
            return session_id, session

    def _drop_expired(self) -> None:
        now = self._monotonic()
        for key in [k for k, s in self._sessions.items() if now - s.last_used >= self._ttl]:
            del self._sessions[key]
