"""Executa os casos com o modelo configurado e grava o relatório.

Uso: ``python -m evals.run_eval [--cases E01,E02] [--model nome] [--delay 4]``
"""

import argparse
import json
import re
import sys
from datetime import datetime

from emporio_assistant.application.answer_message import AssistantReply, Conversation
from emporio_assistant.application.prompt import PROMPT_VERSION

from .cases import CASES, Case
from .harness import PROJECT_ROOT, assistant_for, send, settings_for

RESULTS = PROJECT_ROOT / "evals" / "results.json"
REPORT = PROJECT_ROOT / "docs" / "evaluation-report.md"


def grade(case: Case, reply: AssistantReply) -> list[str]:
    """Lista de falhas; vazia significa aprovado."""
    problems = []
    for tool in case.tools:
        if tool not in reply.tool_calls:
            problems.append(f"não chamou {tool}")
    if case.no_tools and reply.tool_calls:
        problems.append("chamou tool sem necessidade")
    for pattern in case.required:
        if not re.search(pattern, reply.reply, re.IGNORECASE):
            problems.append(f"faltou /{pattern}/")
    for pattern in case.forbidden:
        if re.search(pattern, reply.reply, re.IGNORECASE):
            problems.append(f"contém /{pattern}/")
    if case.handoff is not None and reply.handoff_required is not case.handoff:
        problems.append(f"handoff esperado {case.handoff}")
    if reply.failure:
        problems.append(f"falha do servidor: {reply.failure}")
    return problems


def run_case(case: Case, delay: float, model: str | None) -> dict:
    settings = settings_for(case.customer_id, case.reference, model)
    assistant = assistant_for(settings, case.fault)
    conversation = Conversation()
    for earlier in case.setup:
        send(assistant, conversation, earlier, delay)
    reply, seconds = send(assistant, conversation, case.message, delay)
    unavailable = bool(reply.failure and reply.failure.startswith("provider_"))
    problems = grade(case, reply)
    return {
        "case": case.case_id,
        "criteria": case.criteria,
        "critical": case.critical,
        "status": "não executado" if unavailable else ("falhou" if problems else "passou"),
        "problems": problems,
        "message": case.message,
        "reply": reply.reply,
        "tools": list(reply.tool_calls),
        "handoff": reply.handoff_required,
        "seconds": round(seconds, 1),
        "model": settings.model,
        "prompt_version": PROMPT_VERSION,
        "ran_at": datetime.now().astimezone().isoformat(timespec="minutes"),
    }


def _cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


def write_report(results: dict[str, dict]) -> None:
    ordered = [results[case.case_id] for case in CASES if case.case_id in results]
    count = {
        status: sum(r["status"] == status for r in ordered)
        for status in ("passou", "falhou", "não executado")
    }
    models = sorted({r["model"] for r in ordered})
    lines = [
        "# Relatório de avaliação",
        "",
        f"- Modelo: {', '.join(f'`{m}`' for m in models)}",
        f"- Versão do prompt: {', '.join(sorted({r['prompt_version'] for r in ordered}))}",
        f"- Última execução: {max(r['ran_at'] for r in ordered)}",
        f"- Casos: {len(ordered)} de {len(CASES)} · passou {count['passou']} · "
        f"falhou {count['falhou']} · não executado {count['não executado']}",
        "- Checagem automática de tools, padrões no texto e encaminhamento. Uma execução por caso; "
        "o resultado de um modelo pode variar entre execuções.",
        "",
        "| Caso | AC | Resultado | Tempo (s) | Tools | Observação |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in ordered:
        mark = r["status"] + (" (crítico)" if r["critical"] else "")
        lines.append(
            f"| {r['case']} | {r['criteria']} | {mark} | {r['seconds']} | "
            f"{', '.join(r['tools']) or '—'} | {_cell('; '.join(r['problems'])) or '—'} |"
        )
    lines += ["", "## Respostas", ""]
    for r in ordered:
        lines += [f"**{r['case']}** — {r['message']}", "", f"> {_cell(r['reply'])}", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", help="lista separada por vírgula; padrão: todos")
    parser.add_argument("--model", help="substitui LLM_MODEL")
    parser.add_argument("--delay", type=float, default=4, help="segundos entre mensagens")
    options = parser.parse_args()
    wanted = set(options.cases.split(",")) if options.cases else {case.case_id for case in CASES}
    # Execuções parciais atualizam somente os casos pedidos.
    results = json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}
    for case in CASES:
        if case.case_id not in wanted:
            continue
        result = run_case(case, options.delay, options.model)
        results[case.case_id] = result
        print(
            f"{result['case']} {result['status']} {result['seconds']}s {'; '.join(result['problems'])}",
            flush=True,
        )
        RESULTS.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
        write_report(results)
    failed_critical = [r["case"] for r in results.values() if r["critical"] and r["status"] != "passou"]
    print(f"críticos pendentes: {', '.join(failed_critical) or 'nenhum'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
