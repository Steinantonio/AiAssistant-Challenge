# AI evidence 003 — implementação (29/11/2026)

## Como o assistente foi usado

Claude Code (Claude Sonnet 5.5) como orquestrador, com poucos subagentes:

| Etapa | Quem fez | Como foi conferido |
| --- | --- | --- |
| Plano de tasks | subagente planejador | Leitura pelo orquestrador e aprovação humana |
| Estrutura, domínio, guarda, tools, dispatcher, orquestração, adaptador, CLI, avaliação | orquestrador | Testes, ruff e import-linter |
| `data/curated/`, carga, relatório, extração do manual e índice | subagente implementador | Suíte completa, relatório de dados, leitura do índice e dos dados sintéticos, originais sem alteração |
| Avaliação e correções | orquestrador | Modelo real e leitura manual das respostas |

Decisões humanas: aprovação da spec e do plano, menos subagentes, falha do
provedor sinaliza encaminhamento, tratamento de dados e nome da persona.

## Correções sobre sugestões da IA

- O plano propunha validar rastreio como quatro letras e sete dígitos; o formato do
  manual é `BR` + 9 alfanuméricos + `BR`.
- Título de seção sem conteúdo aparecia em primeiro na busca; passou a ficar fora
  da ordenação.

## Rodadas de avaliação

Mesmo modelo (`gemini-3.5-flash-lite`), 24 casos, uma execução por caso.

| Rodada | Prompt | Passou | O que a rodada revelou | Correção |
| --- | --- | --- | --- | --- |
| 1 | v1 | 20 | E06: o modelo **inventou dois violões** como substitutos (a guarda de valores bloqueou). E12 sem encaminhamento. E16 sem o prazo. E21 correto, mas o padrão esperava "online" | Servidor passa a devolver `alternatives`; prompt v2; padrão do E21 aceita "internet" |
| 2 | v2 | 20 | E19: **prazo de devolução errado** (21/03 em vez de 27/03). E17 e E24: "não temos" por categoria errada. E10 sem rastreio | Guarda confere datas; busca refeita sem a categoria; prompt v3 |
| 3 | v3 | 20 | E08 e E16: anunciou a consulta e o registro sem chamar a tool. E17 categoria errada | Prompt v4 |
| 4 | v4 | 23 | E17 omitiu o saxofone esgotado. Revisão manual: E15 não recusou de forma explícita, E18 trocou rótulos, E10 status em inglês | Prompt v5 |
| 5 | v5 | ver `docs/evaluation-report.md` | | |

## O que isso ensinou

- Prompt não garante fato: os dois erros graves (produto inventado e data errada)
  foram resolvidos ou contidos em código.
- Passar na checagem automática não basta; a leitura das respostas achou três
  problemas em casos aprovados.
- Há variação entre execuções: um caso aprovado numa rodada pode falhar na
  seguinte. Uma execução por caso não mede estabilidade.
- Os casos foram usados para ajustar o prompt; o resultado não é uma medida sobre
  perguntas inéditas.
