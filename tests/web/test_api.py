"""API web com modelo falso e dados reais do case (SPEC-003)."""

import json
import shutil
from datetime import date

import pytest
from fastapi.testclient import TestClient

from emporio_assistant.application.llm import LLMError
from emporio_assistant.presentation.composition import build_assistants
from emporio_assistant.presentation.config import ConfigError
from emporio_assistant.presentation.web.app import create_app, create_app_from_env
from emporio_assistant.presentation.web.limits import RateLimiter, SessionStore
from emporio_assistant.presentation.web.ui_config import load_ui_config
from tests.application.builders import calls, say
from tests.fakes import FakeLLM
from tests.presentation.test_composition import SETTINGS


@pytest.fixture(scope="module")
def ui(root):
    return load_ui_config(root / "config" / "ui.json")


@pytest.fixture
def web(root, ui):
    """Devolve (cliente HTTP, modelo falso) para um roteiro de respostas."""

    def build(*steps, **options):
        llm = FakeLLM(*steps)
        assistants = build_assistants(SETTINGS, [2, 3], root, llm=llm)
        return TestClient(create_app(ui, assistants, **options)), llm

    return build


def ask(client, message="oi", **extra):
    return client.post("/api/v1/chat", json={"message": message, **extra})


def test_chat_returns_server_built_reply(web):
    client, llm = web(
        calls(("search_products", {"query": "Takamine GD20"})), say("Custa R$ 2.199,00."), say("Isso.")
    )
    response = ask(client, "Quanto custa o GD20?")
    body = response.json()
    assert response.status_code == 200
    assert body["reply"] == "Custa R$ 2.199,00."
    assert body["sources"] == [{"kind": "product", "reference": "product:95"}]
    assert body["handoffRequired"] is False
    assert len(body["conversationId"]) >= 30
    again = ask(client, "confirma?", conversationId=body["conversationId"]).json()
    assert again["conversationId"] == body["conversationId"]
    assert [m.content for m in llm.requests[-1][0]][1:3] == ["Quanto custa o GD20?", "Custa R$ 2.199,00."]


def test_unknown_conversation_starts_a_new_one(web):
    client, _ = web(say("Oi!"))
    assert ask(client, conversationId="nao-existe").json()["conversationId"] != "nao-existe"


def test_persona_decides_whose_orders_are_visible(web):
    steps = (calls(("lookup_order", {})), say("ok"))
    client, llm = web(*steps, *steps)
    ask(client, persona="ana")
    ana = json.loads(llm.requests[1][0][-1].content)
    ask(client, persona="pedro")
    pedro = json.loads(llm.requests[3][0][-1].content)
    assert [o["order_id"] for o in ana["orders"]] == [8, 21]
    assert [o["order_id"] for o in pedro["orders"]] == [1, 19, 22]


def test_only_listed_personas_and_no_customer_id(web):
    client, llm = web(say("Oi!"))
    assert ask(client, persona="maria").status_code == 400
    for extra in ({"customerId": 3}, {"customer_id": 3}, {"email": "a@b.c"}):
        assert ask(client, **extra).status_code == 400
    first = ask(client, persona="ana").json()
    switched = ask(client, conversationId=first["conversationId"], persona="pedro")
    assert switched.status_code == 400
    assert len(llm.requests) == 1


@pytest.mark.parametrize(
    "request_options",
    [
        {"json": {}},
        {"json": {"message": ""}},
        {"json": {"message": "   "}},
        {"json": {"message": "x" * 2001}},
        {"json": {"message": 123}},
        {"json": ["oi"]},
        {"content": "isso não é JSON", "headers": {"content-type": "application/json"}},
        {"json": {"message": "oi", "conversationId": "x" * 81}},
        {"content": b"x" * 20_000, "headers": {"content-type": "application/json"}},
    ],
)
def test_errors_follow_contract_and_never_422(web, request_options):
    client, llm = web()
    response = client.post("/api/v1/chat", **request_options)
    assert response.status_code == 400
    assert response.json()["code"] == "invalid_request"
    assert set(response.json()) == {"code", "message"}
    assert llm.requests == []


def test_provider_failure_is_503_and_agent_safe_reply_is_200(web):
    client, _ = web(LLMError("rate_limit", "detalhe interno"))
    response = ask(client)
    assert (response.status_code, response.json()["code"]) == (503, "provider_unavailable")
    assert "detalhe" not in response.text
    client, _ = web(say("Sai por R$ 1,00."), say("Sai por R$ 1,00."))
    response = ask(client)
    assert response.status_code == 200 and response.json()["handoffRequired"] is True


def test_unexpected_failure_is_a_generic_500(web, caplog):
    client, _ = web()  # roteiro vazio: o modelo falso levanta IndexError
    response = ask(client, "mensagem secreta")
    assert (response.status_code, response.json()["code"]) == (500, "internal_error")
    assert "secreta" not in response.text + caplog.text
    assert "Traceback" not in response.text


def test_missing_data_is_503(ui):
    client = TestClient(create_app(ui, None))
    assert client.get("/healthz").status_code == 503
    assert ask(client).json()["code"] == "data_unavailable"


def test_health_is_ok_without_calling_the_model(web):
    client, llm = web()
    assert client.get("/healthz").json() == {"status": "ok"}
    assert llm.requests == []


def test_rate_limit_per_ip_and_daily_cap(web):
    client, llm = web(*[say("ok")] * 10)
    assert [ask(client).status_code for _ in range(11)] == [200] * 10 + [429]
    assert len(llm.requests) == 10

    client, llm = web(*[say("ok")] * 2, limiter=RateLimiter(daily_cap=2), trusted_hops=1)
    codes = [ask_from(client, f"10.0.0.{n}") for n in range(3)]
    assert codes == [200, 200, 429]
    assert len(llm.requests) == 2


def ask_from(client, address):
    return client.post(
        "/api/v1/chat", json={"message": "oi"}, headers={"x-forwarded-for": address}
    ).status_code


def test_forwarded_header_is_ignored_without_a_trusted_proxy(web):
    client, _ = web(*[say("ok")] * 10)
    codes = [ask_from(client, f"10.0.0.{n}") for n in range(11)]
    assert codes[-1] == 429


def test_spoofed_entries_before_the_proxy_do_not_escape_the_limit(web):
    client, _ = web(*[say("ok")] * 10, trusted_hops=1)
    codes = [ask_from(client, f"1.1.1.{n}, 203.0.113.7") for n in range(11)]
    assert codes[-1] == 429


def test_daily_cap_never_exceeds_100_and_resets_next_day():
    days = [date(2026, 3, 25)]
    limiter = RateLimiter(daily_cap=500, per_minute=1000, today=lambda: days[0])
    assert limiter.daily_cap == 100
    assert sum(limiter.refusal(f"visitante-{n % 10}") is None for n in range(150)) == 100
    days[0] = date(2026, 3, 26)
    assert limiter.refusal("a") is None


def test_sessions_expire_and_are_bounded():
    now = [0.0]
    store = SessionStore(ttl_seconds=10, max_sessions=2, monotonic=lambda: now[0])
    first, _ = store.create("ana")
    now[0] = 5
    second, _ = store.create("ana")
    now[0] = 5.5
    assert store.get(first) is not None  # usar renova o prazo
    now[0] = 6
    third, _ = store.create("ana")
    assert len(store) == 2 and store.get(second) is None  # saiu a menos usada
    now[0] = 30
    assert store.get(first) is None and store.get(third) is None and len(store) == 0


def test_security_headers(web):
    client, _ = web()
    for path in ("/", "/api/v1/config", "/healthz", "/nao-existe"):
        headers = client.get(path).headers
        assert "default-src 'self'" in headers["content-security-policy"]
        assert "unsafe" not in headers["content-security-policy"]
        assert headers["x-content-type-options"] == "nosniff"
    assert client.get("/docs").status_code == 404


def test_page_uses_only_own_resources_and_never_injects_html(root):
    static = root / "src" / "emporio_assistant" / "presentation" / "web" / "static"
    page = (static / "index.html").read_text(encoding="utf-8")
    script = (static / "app.js").read_text(encoding="utf-8")
    assert "http://" not in page and "https://" not in page
    assert not any(word in script for word in ("innerHTML", "outerHTML", "insertAdjacentHTML", "eval("))


def test_config_never_exposes_customer_ids_or_secrets(web):
    client, _ = web()
    body = client.get("/api/v1/config").text
    assert "customer" not in body and "chave-falsa" not in body and "modelo" not in body.lower().split('"')


def test_branding_comes_from_configuration(root, tmp_path):
    data = json.loads((root / "config" / "ui.json").read_text(encoding="utf-8"))
    data |= {"store_name": "Outra Loja", "assistant_name": "Bia", "theme": {"primary": "#000000"}}
    custom = tmp_path / "ui.json"
    custom.write_text(json.dumps(data), encoding="utf-8")
    environ = {
        "LLM_BASE_URL": "https://provider.test/v1",
        "LLM_MODEL": "modelo",
        "LLM_API_KEY": "chave-falsa",
        "UI_CONFIG": str(custom),
    }
    body = TestClient(create_app_from_env(root, environ)).get("/api/v1/config").json()
    assert (body["storeName"], body["assistantName"], body["theme"]) == (
        "Outra Loja",
        "Bia",
        {"primary": "#000000"},
    )


@pytest.mark.parametrize(
    "change",
    [{"theme": {"primary": "url(https://x)"}}, {"personas": []}, {"extra": 1}],
)
def test_invalid_branding_is_a_configuration_error(root, tmp_path, change):
    data = json.loads((root / "config" / "ui.json").read_text(encoding="utf-8")) | change
    custom = tmp_path / "ui.json"
    custom.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ConfigError):
        load_ui_config(custom)


def test_data_failure_at_startup_keeps_the_service_answering_503(root, tmp_path):
    shutil.copytree(root / "config", tmp_path / "config")
    environ = {"LLM_BASE_URL": "https://p.test", "LLM_MODEL": "m", "LLM_API_KEY": "k"}
    client = TestClient(create_app_from_env(tmp_path, environ))
    assert client.get("/healthz").status_code == 503


@pytest.mark.parametrize(("method", "path", "status"), [("GET", "/api/v1/chat", 405), ("GET", "/api/x", 404)])
def test_unknown_api_routes_follow_the_error_format(web, method, path, status):
    client, _ = web()
    response = client.request(method, path)
    assert response.status_code == status
    assert set(response.json()) == {"code", "message"}


def test_one_visitor_cannot_use_more_than_30_per_day():
    days = [date(2026, 3, 25)]
    limiter = RateLimiter(per_minute=1000, today=lambda: days[0])
    assert sum(limiter.refusal("a") is None for _ in range(40)) == 30
    assert "30 mensagens por dia" in limiter.refusal("a")
    assert limiter.refusal("b") is None  # os demais continuam atendidos
    days[0] = date(2026, 3, 26)
    assert limiter.refusal("a") is None


def test_refused_messages_do_not_count_against_the_service_cap():
    limiter = RateLimiter(daily_cap=3, per_minute=1000, per_client_per_day=1)
    assert [limiter.refusal("a") is None for _ in range(5)] == [True, False, False, False, False]
    assert limiter.refusal("b") is None and limiter.refusal("c") is None
    assert "limite diário" in limiter.refusal("d")


def test_daily_visitor_limit_returns_429_without_calling_the_model(web):
    limiter = RateLimiter(per_client_per_day=2)
    client, llm = web(*[say("ok")] * 2, limiter=limiter)
    responses = [ask(client) for _ in range(3)]
    assert [r.status_code for r in responses] == [200, 200, 429]
    assert responses[-1].json()["code"] == "rate_limited"
    assert len(llm.requests) == 2


@pytest.mark.parametrize(
    ("path", "policy"), [("/", "no-cache"), ("/app.js", "no-cache"), ("/api/v1/config", "no-store")]
)
def test_page_is_revalidated_and_api_is_never_stored(web, path, policy):
    client, _ = web()
    assert client.get(path).headers["cache-control"] == policy
