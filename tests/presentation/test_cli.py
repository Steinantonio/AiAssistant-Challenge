from emporio_assistant.application.answer_message import AssistantReply
from emporio_assistant.presentation.cli import format_reply, main
from emporio_assistant.presentation.config import load_settings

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
