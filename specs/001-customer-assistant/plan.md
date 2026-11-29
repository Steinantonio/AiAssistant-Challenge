# PLAN-001 — Implementação do assistente

- **Versão:** 3
- **Status:** waves 1 a 4 executadas em 29/11/2026; Wave 5 (extra) não executada
- **Arquitetura:** `docs/architecture.md`
- **Contratos:** `docs/contracts/`
- **Dados:** `docs/data-medallion.md`
- **Prompt e avaliação:** `docs/prompt-strategy.md`, `docs/evaluation.md`
- **Prazo:** terça-feira, 01/12/2026, 23:59 (horário de Brasília, premissa
  conservadora)

## Decisões de implementação propostas

- Python 3.12. CLI como interface principal.
- Pacote com `domain`, `application`, `infrastructure` e `presentation`;
  dependências verificadas com `import-linter`.
- Dependências mínimas: `openai` (cliente compatível), `pypdf`, `jsonschema`,
  `snowballstemmer`, `tzdata`; `pytest`, `ruff` e `import-linter` para
  desenvolvimento. FastAPI só na Wave 5.
- Dados em memória atrás de portas; índice BM25 por seção do manual.
- Loop limitado de function calling com quatro tools.
- Fontes, encaminhamento e guarda de valores no servidor.

## Waves e gates

Entregáveis obrigatórios terminam na Wave 4. A Wave 5 só começa com tudo
anterior concluído e commitado.

| Wave | Escopo | Aceite | Alvo |
| --- | --- | --- | --- |
| 0 | Teste de tool calling (feito); aprovar spec e contratos | Spec `approved`; modelo registrado com saída real | 29/11 |
| 1 | Estrutura, dependências documentadas, `data/curated/`, carga e validação | Testes de ingestão passam; relatório de qualidade cobre os achados | 30/11 |
| 2 | Tools determinísticas e índice de políticas | Tools testadas sem rede; saídas válidas pelo schema | 30/11 |
| 3 | Orquestração, prompt, guardas e CLI | Testes com modelo falso passam; conversa real pela CLI | 30/11 |
| 4 | Avaliação, exemplos, README e publicação | Relatório com modelo real; 3–5 transcrições; clone limpo executa | 30/11 – 01/12 |
| 5 (extra) | API, UI e deploy no Render | AC-001-09 com URL e smoke test | 01/12, se sobrar tempo |

Entrega até 01/12 às 20:00, com folga. Nada muda no repositório depois do prazo.

## Plano de execução aprovado (29/11/2026)

- Pacote `src/emporio_assistant/{domain,application,infrastructure,presentation}`,
  executado com `python -m emporio_assistant`.
- Ordem: base (21, 35) → domínio (23, 27a) → dados e manual (22, 24) → tools e
  LLM (25a, 25b, 26) → orquestração e CLI (27, 28) → avaliação e entrega (29–31).
- BM25 próprio com `snowballstemmer`; `.env` lido por código próprio, com o
  ambiente do processo tendo prioridade.
- Evidência da guarda de valores cobre a conversa toda; o modelo recebe as últimas
  10 mensagens. A reescrita é uma chamada extra sem tools.
- Mensagem limitada a 2000 caracteres.
- Rastreio no formato do manual: `BR` + 9 alfanuméricos + `BR`.
- Poucos subagentes: o orquestrador implementa as tasks pequenas e faz uma revisão
  independente ao final.

## Estratégia de testes

- `domain` e `application`: testes sem rede e com modelo falso.
- Ingestão: arquivos originais, incluindo as anomalias conhecidas.
- Tools: valores esperados conferidos nos CSVs e schemas validados.
- Guardas e dispatcher: tool desconhecida, argumento inválido, limite, pedido
  alheio, valor sem origem, injeção em mensagem e em trecho de política.
- Comportamento do modelo: `docs/evaluation.md`, fora dos testes automatizados.
- Um commit por task ou por grupo coeso, com testes passando.

## Riscos e mitigação

| Risco | Mitigação |
| --- | --- |
| Endpoint compatível não suportar bem tool calling | Testar na Wave 0; trocar modelo ou provedor por configuração, com registro |
| Cota gratuita esgotada (`429`) | Erro seguro; avaliação em lotes; resultado parcial declarado |
| Prazo curto | Ordem por entregável; Wave 5 descartável |
| Extração do PDF perder tabelas ou seções | Teste que exige todas as seções e valores-chave |
| Guarda de valores bloquear resposta correta | Valores de tool, política e mensagem liberados; casos testados |
| Recuperação lexical falhar em flexões | Radicalização, sinônimos e testes de recuperação |
| Exposição de pedido | Contexto de servidor e checagem de propriedade |
| Dados desatualizados | Declarar snapshot; nunca prometer tempo real |
