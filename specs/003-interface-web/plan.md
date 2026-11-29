# PLAN-003 — Interface web e publicação

- **Status:** em execução; SPEC-003 aprovada em 29/11/2026

## Desenho

```text
navegador (static/) → FastAPI (presentation/web) → AnswerMessage (o mesmo da CLI)
```

- `presentation/web/`: aplicação FastAPI, modelos do contrato, sessões em memória,
  limites e arquivos estáticos. Nenhuma regra de negócio.
- Um caso de uso por persona, criado no startup; a sessão guarda persona e
  `Conversation`, com trava por conversa.
- Contrato: `GET /healthz`, `POST /api/v1/chat` (campo novo `persona`) e
  `GET /api/v1/config` (identidade, personas, sugestões e avisos).
- Identidade em um arquivo de configuração; cores aplicadas por variáveis CSS.
- A página insere texto com `textContent`; sem bibliotecas externas.

## Dependências novas

`fastapi` e `uvicorn` na aplicação; `httpx` para testes. Requerem autorização para
baixar do PyPI e entrada em `docs/dependencies.md`.

## Ordem e gate

1. Contrato.
2. API e testes com modelo falso.
3. Página e verificação no navegador, em computador e celular.
4. Revisão de segurança por um revisor somente leitura.
5. `render.yaml` e instruções; publicação pelo dono; teste na URL.

Estimativa de trabalho: 2 a 3 horas, mais as ações no Render.
