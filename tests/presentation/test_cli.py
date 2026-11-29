import pytest

from emporio_assistant.application.answer_message import AssistantReply
from emporio_assistant.presentation.cli import chat, format_reply, main
from emporio_assistant.presentation.composition import build_assistant
from emporio_assistant.presentation.config import ConfigError, load_settings
from tests.application.builders import say
from tests.fakes import FakeLLM

VALID = {"LLM_BASE_URL": "https://provider.test/v1", "LLM_MODEL": "modelo", "LLM_API_KEY": "chave-falsa"}


def test_cli_missing_key_message(root, tmp_path, capsys):
    assert main([], environ={}, root=tmp_path) == 2
    error = capsys.readouterr().err
    assert "LLM_API_KEY" in error and ".env.example" in error
    assert "Traceback" not in error


def test_options_override_environment_and_env_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# comentário\nLLM_BASE_URL=https://arquivo\nLLM_MODEL=do-arquivo\nLLM_API_KEY=chave-do-arquivo\n"
        "DEMO_CUSTOMER_ID=2\n",
        encoding="utf-8",
    )
    settings = load_settings(env_file, {"LLM_MODEL": "do-ambiente", "LLM_API_KEY": ""}, customer_id=3)
    assert (settings.model, settings.customer_id) == ("do-ambiente", 3)
    assert settings.api_key == "chave-do-arquivo"  # vazio no ambiente não apaga o arquivo
    assert "chave" not in repr(settings)


def test_reply_shows_sources_and_handoff():
    reply = AssistantReply("Oi", ("product:95", "order:8", "policy:4.1:p4", "policy:capa:p1"), True)
    shown = format_reply(reply)
    assert "produto 95; pedido 8; manual §4.1, p. 4; manual capa, p. 1" in shown
    assert "encaminhamento" in shown


@pytest.mark.parametrize("name", ["LLM_MAX_RETRIES", "LLM_TIMEOUT_SECONDS"])
def test_negative_limits_are_a_configuration_error(tmp_path, name):
    with pytest.raises(ConfigError):
        load_settings(tmp_path / ".env", {**VALID, name: "-1"})


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["--customer-id", "0"], "Cliente de demonstração 0 não existe"),
        (["--reference-datetime", "ontem"], "Data de referência inválida"),
    ],
)
def test_cli_rejects_unknown_customer_and_bad_date(root, capsys, arguments, message):
    assert main(arguments, environ=VALID, root=root) == 2
    error = capsys.readouterr().err
    assert message in error and "Traceback" not in error


def test_chat_loop_answers_ignores_empty_and_long_messages_and_exits(root):
    settings = load_settings(root / "inexistente.env", VALID, 2, "2026-03-25T10:00:00")
    assistant = build_assistant(settings, root, llm=FakeLLM(say("Oi, Ana!")))
    typed = iter(["", "x" * 2001, "oi", "sair"])
    shown = []
    chat(assistant, "modelo", read=lambda _: next(typed), write=shown.append)
    output = "\n".join(shown)
    assert "quarta-feira, 25/03/2026" in output
    assert "passa de 2000 caracteres" in output
    assert "Mozart: Oi, Ana!" in output and output.endswith("Até mais!")
