"""API HTTP conforme ``docs/contracts/openapi.yaml``. Nenhuma regra de negócio aqui."""

import logging
import os
from collections.abc import Mapping
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException

from ...application.ports import DataUnavailable
from ..composition import PROJECT_ROOT, Assistant, build_assistants
from ..config import ConfigError, Settings, load_settings
from .limits import DAILY_CAP, RateLimiter, SessionStore
from .ui_config import UiConfig, load_ui_config

MAX_MESSAGE_LENGTH = 2000
MAX_BODY_BYTES = 16_384
STATIC_DIR = Path(__file__).parent / "static"
SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
        "connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; "
        "frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
}
_log = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    message: str = Field(min_length=1, max_length=MAX_MESSAGE_LENGTH)
    conversationId: str | None = Field(default=None, max_length=80)
    persona: str | None = Field(default=None, max_length=30)


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"code": code, "message": message}, status_code=status)


def _invalid(message: str = "Mensagem ou formato inválido.") -> JSONResponse:
    return _error(400, "invalid_request", message)


def _source(reference: str) -> dict[str, str]:
    kind = reference.partition(":")[0]
    return {"kind": kind, "reference": reference}


def client_address(request: Request, trusted_hops: int) -> str:
    """Só confia em ``X-Forwarded-For`` quando há proxy configurado, contando do fim."""
    if trusted_hops > 0:
        chain = [part.strip() for part in request.headers.get("x-forwarded-for", "").split(",")]
        chain = [part for part in chain if part]
        if len(chain) >= trusted_hops:
            return chain[-trusted_hops]
    return request.client.host if request.client else "desconhecido"


def create_app(
    ui: UiConfig,
    assistants: Mapping[int, Assistant] | None,
    limiter: RateLimiter | None = None,
    sessions: SessionStore | None = None,
    trusted_hops: int = 0,
) -> FastAPI:
    """``assistants=None`` representa fontes essenciais indisponíveis."""
    limiter = limiter or RateLimiter()
    sessions = sessions if sessions is not None else SessionStore()
    # Documentação interativa desligada: ela carrega recursos de terceiros.
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def protect(request: Request, call_next):
        length = request.headers.get("content-length", "")
        if request.method == "POST" and not (length.isdigit() and int(length) <= MAX_BODY_BYTES):
            response: Response = _invalid()
        else:
            try:
                response = await call_next(request)
            except Exception as error:  # nada interno sai na resposta ou no log
                _log.error("falha inesperada: %s", type(error).__name__)
                response = _error(500, "internal_error", "Não foi possível processar o pedido.")
        response.headers.update(SECURITY_HEADERS)
        # A página é revalidada a cada acesso, para uma publicação nova valer na hora.
        api = request.url.path.startswith("/api/")
        response.headers["Cache-Control"] = "no-store" if api else "no-cache"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_payload(request: Request, error: RequestValidationError) -> JSONResponse:
        return _invalid()

    @app.exception_handler(HTTPException)
    async def unknown_route(request: Request, error: HTTPException) -> Response:
        if request.url.path.startswith("/api/"):
            return _error(error.status_code, "invalid_request", "Rota ou método não disponível.")
        return await http_exception_handler(request, error)

    @app.get("/healthz")
    def health() -> Response:
        if assistants is None:
            return _error(503, "data_unavailable", "Dados da loja indisponíveis.")
        return JSONResponse({"status": "ok"})

    @app.get("/api/v1/config")
    def config() -> dict:
        return {
            "storeName": ui.store_name,
            "tagline": ui.tagline,
            "assistantName": ui.assistant_name,
            "greeting": ui.greeting,
            "notice": ui.notice,
            "maxMessageLength": MAX_MESSAGE_LENGTH,
            "personas": [
                persona.model_dump(include={"key", "label", "hint", "suggestions"}) for persona in ui.personas
            ],
            "theme": ui.theme,
        }

    @app.post("/api/v1/chat")
    def chat(body: ChatRequest, request: Request) -> Response:
        message = body.message.strip()
        if not message:
            return _invalid("Escreva uma mensagem.")
        if body.persona is not None and ui.persona(body.persona) is None:
            return _invalid("Persona desconhecida.")
        if assistants is None:
            return _error(503, "data_unavailable", "Dados da loja indisponíveis.")
        session = sessions.get(body.conversationId) if body.conversationId else None
        if session and body.persona not in (None, session.persona_key):
            return _invalid("A conversa pertence a outra persona. Comece uma nova conversa.")
        refusal = limiter.refusal(client_address(request, trusted_hops))
        if refusal:
            return _error(429, "rate_limited", refusal)

        if session is None:
            conversation_id, session = sessions.create(body.persona or ui.personas[0].key)
        else:
            conversation_id = body.conversationId
        assistant = assistants[ui.persona(session.persona_key).customer_id]
        with session.lock:
            reply = assistant.answer(session.conversation, message)
        if reply.failure and reply.failure.startswith("provider_"):
            return _error(503, "provider_unavailable", reply.reply)
        return JSONResponse(
            {
                "conversationId": conversation_id,
                "reply": reply.reply,
                "sources": [_source(reference) for reference in reply.sources],
                "handoffRequired": reply.handoff_required,
            }
        )

    @app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
    def unknown_api(path: str, request: Request) -> Response:
        status = 405 if path in ("v1/chat", "v1/config") else 404
        return _error(status, "invalid_request", "Rota ou método não disponível.")

    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app


def create_app_from_env(root: Path = PROJECT_ROOT, environ: Mapping[str, str] | None = None) -> FastAPI:
    """Fábrica usada pelo servidor: ``uvicorn ...app:create_app_from_env --factory``."""
    environ = os.environ if environ is None else environ
    settings: Settings = load_settings(root / ".env", environ)
    ui = load_ui_config(Path(environ.get("UI_CONFIG") or root / "config" / "ui.json"))
    try:
        daily_cap = int(environ.get("DAILY_MESSAGE_CAP") or DAILY_CAP)
        trusted_hops = int(environ.get("TRUSTED_PROXY_HOPS") or 0)
    except ValueError:
        raise ConfigError("DAILY_MESSAGE_CAP e TRUSTED_PROXY_HOPS precisam ser números.") from None
    try:
        assistants = build_assistants(settings, [p.customer_id for p in ui.personas], root)
    except DataUnavailable as error:
        _log.error("dados indisponíveis: %s", error)
        assistants = None
    return create_app(ui, assistants, RateLimiter(daily_cap), trusted_hops=trusted_hops)
