"""Interface de terminal."""

import argparse
import logging
import os
import re
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from ..application.answer_message import AssistantReply, Conversation
from ..application.ports import DataUnavailable
from ..application.prompt import format_moment
from ..infrastructure.curation import load_dataset
from .composition import PROJECT_ROOT, Assistant, build_assistant
from .config import ConfigError, load_settings

MAX_MESSAGE_LENGTH = 2000
EXIT_WORDS = {"sair", "exit", "quit"}


def format_source(reference: str) -> str:
    kind, _, rest = reference.partition(":")
    if kind == "product":
        return f"produto {rest}"
    if kind == "order":
        return f"pedido {rest}"
    match = re.fullmatch(r"(.+):p(\d+)", rest)
    section, page = match.groups() if match else (rest, "?")
    label = "capa" if section == "capa" else f"§{section}"
    return f"manual {label}, p. {page}"


def format_reply(reply: AssistantReply, show_tools: bool = False) -> str:
    lines = [f"Mozart: {reply.reply}"]
    if reply.sources:
        lines.append(f"  Fontes: {'; '.join(format_source(source) for source in reply.sources)}")
    if show_tools and reply.tool_calls:
        lines.append(f"  Consultas: {', '.join(reply.tool_calls)}")
    if reply.handoff_required:
        lines.append("  [encaminhamento para atendimento humano sinalizado — demonstração]")
    return "\n".join(lines)


def chat(
    assistant: Assistant,
    model: str,
    read: Callable[[str], str] = input,
    write: Callable[[str], None] = print,
    show_tools: bool = False,
) -> None:
    write("Empório da Música — assistente de atendimento (demonstração com dados fictícios)")
    write(
        f"Cliente: {assistant.customer.first_name} (id {assistant.customer.customer_id}) · "
        f"Referência: {format_moment(assistant.clock.now())} · Modelo: {model}"
    )
    write("Digite sua mensagem, ou 'sair' para encerrar.\n")
    conversation = Conversation()
    while True:
        try:
            text = read("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in EXIT_WORDS:
            break
        if not text:
            continue
        if len(text) > MAX_MESSAGE_LENGTH:
            write(f"A mensagem passa de {MAX_MESSAGE_LENGTH} caracteres. Pode resumir?\n")
            continue
        write(format_reply(assistant.answer(conversation, text), show_tools) + "\n")
    write("Até mais!")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m emporio_assistant",
        description="Assistente de atendimento da Empório da Música (demonstração).",
    )
    parser.add_argument("--customer-id", type=int, help="cliente fictício cujos pedidos podem ser vistos")
    parser.add_argument("--reference-datetime", help="data e hora de referência, ex.: 2026-03-25T10:00:00")
    parser.add_argument(
        "--show-tools", action="store_true", help="mostra as consultas feitas em cada resposta"
    )
    parser.add_argument("--data-report", action="store_true", help="mostra a qualidade dos dados e sai")
    parser.add_argument("--verbose", action="store_true", help="registra as chamadas de tools no terminal")
    return parser


def main(
    argv: Sequence[str] | None = None,
    environ: Mapping[str, str] | None = None,
    root: Path = PROJECT_ROOT,
) -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    options = _parser().parse_args(argv)
    logging.basicConfig(format="log: %(message)s", level=logging.CRITICAL)
    if options.verbose:
        logging.getLogger("emporio_assistant").setLevel(logging.INFO)
    try:
        if options.data_report:
            print("\n".join(load_dataset(root / "data").report.lines()))
            return 0
        settings = load_settings(
            root / ".env",
            os.environ if environ is None else environ,
            options.customer_id,
            options.reference_datetime,
        )
        assistant = build_assistant(settings, root)
    except ConfigError as error:
        print(error, file=sys.stderr)
        return 2
    except DataUnavailable as error:
        print(f"Não foi possível carregar os dados da loja: {error}", file=sys.stderr)
        return 3
    chat(assistant, settings.model, show_tools=options.show_tools)
    return 0
