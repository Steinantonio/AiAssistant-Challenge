# AI evidence 003 — implementação (29/11/2026)

## Como o assistente foi usado

Claude Code (Claude Sonnet 5.5) como orquestrador, com poucos subagentes:

| Etapa | Quem fez | Como foi conferido |
| --- | --- | --- |
| Plano de tasks | subagente planejador | Leitura pelo orquestrador e aprovação humana |
| Estrutura, domínio, guarda, tools, dispatcher, orquestração, adaptador, CLI, avaliação | orquestrador | Testes, ruff e import-linter e aprovação humana |
| `data/curated/`, carga, relatório, extração do manual e índice | subagente implementador | Suíte completa, relatório de dados, leitura do índice e dos dados sintéticos, originais sem alteração |
| Avaliação e correções | orquestrador | Modelo real e leitura manual das respostas | Aprovação humana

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
| 5 | v5 | 23 | E24: disse não haver contrabaixo acústico. Ao gravar os exemplos, **afirmou ter registrado um encaminhamento sem chamar a tool** | AC-001-23: o servidor exige o registro |
| 6 | v5 | 22 | Código final, após a revisão independente: E17 e E24 | Mantidos como limitação conhecida |

## Revisão independente

Um subagente revisor, somente leitura, não encontrou falha grave nem vazamento e
confirmou as garantias de propriedade do pedido, allowlist, fontes e segredos.
Apontou sete defeitos, todos corrigidos com teste:

- Falso positivo na detecção de encaminhamento ("seu pedido foi registrado").
- Inteiro enviado como `3.0` quebrava a busca; `NaN` e `Infinity` eram aceitos.
- Guarda não conferia valor sem "R$", data de um dígito nem o ano.
- `LLM_MAX_RETRIES` negativo gerava traceback; cliente `0` virava o padrão.

Também indicou três critérios sem teste suficiente (CLI, condições de devolução e
encaminhamento inválido), agora cobertos.

## O que isso ensinou

- Prompt não garante fato: os dois erros graves (produto inventado e data errada)
  foram resolvidos ou contidos em código.
- Passar na checagem automática não basta; a leitura das respostas achou três
  problemas em casos aprovados.
- Há variação entre execuções: um caso aprovado numa rodada pode falhar na
  seguinte. Uma execução por caso não mede estabilidade.
- Os casos foram usados para ajustar o prompt; o resultado não é uma medida sobre
  perguntas inéditas.

## SPEC-002 e SPEC-003

Mesmo fluxo: spec aprovada antes do código, implementação pelo orquestrador e
revisão por subagente.

- Decisões humanas: nível 1 de extensão, teto de 100 mensagens por dia, personas na
  web e publicação temporária com chave própria.
- Avaliação após a SPEC-002: 23 de 24.
- Página verificada no navegador: conversa real, fontes, troca de persona, celular,
  temas e tentativa de injeção de HTML exibida como texto.
- Revisão de segurança: aprovada, sem achado médio ou grave. Corrigidos o formato
  de erro em rota inexistente e o crescimento da lista de tickets. Mantido o
  contador de tickets compartilhado, que revela apenas quantos registros houve.
- Após a revisão, decisão humana: limite de 30 mensagens por dia por IP, para um
  visitante não esgotar o teto do serviço.

## Verificação da demo publicada (30/11/2026)

Publicação feita pelo dono em
<https://emporio-assistente-demo.onrender.com/>; verificação pelo orquestrador e verificação humana

| Verificação | Resultado |
| --- | --- |
| `/healthz`, `/api/v1/config`, cabeçalhos de segurança e redirecionamento para HTTPS | Conforme o contrato |
| Página, script e estilo publicados | Iguais aos do repositório |
| 9 conversas pela URL: catálogo, arrependimento com continuidade, compra na loja física, conflito de parcelamento, reclamação, saxofone, fora de escopo e pedido alheio | Fontes e encaminhamento coerentes; como no E17, a resposta sobre saxofone omitiu o tenor esgotado |
| Limite por IP com `TRUSTED_PROXY_HOPS=1` | **Falhou:** a 11ª mensagem foi aceita |
| Limite por IP com `3` e um `X-Forwarded-For` diferente por mensagem | A 11ª respondeu 429 |
| Com o computador no limite, mensagem do celular em dados móveis, na mesma janela de um minuto | Resposta normal (observada pelo dono): redes diferentes são contadas separadamente |
| Rajadas de mensagens | Parte respondeu "indisponível"; causa provável, o limite por minuto do plano gratuito do provedor |

O padrão `1` do Blueprint veio de uma suposição sobre o proxy que os testes locais
não podiam conferir.
