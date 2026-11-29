# PLAN-001 — Implementação do Assistente

- **Status:** proposta; depende de SPEC-001 aprovada
- **Arquitetura:** `docs/architecture.md`
- **Contrato:** `docs/contracts/openapi.yaml`,
  `docs/contracts/agent-tools.md`,
  `docs/contracts/agent-tools.schema.json`
- **Dados:** `docs/data-medallion.md`

## Decisões de implementação propostas

- Python, FastAPI e uma UI HTML/CSS/JS leve no mesmo serviço.
- Módulos internos `domain`, `application`, `infrastructure` e
  `presentation`; dependências verificadas por teste/import rule.
- Ingestão das fixtures sintéticas em tabelas locais/read models SQLite; SQL
  fixo e tipado nos repositórios, nunca SQL produzido pelo LLM.
- Registro interno de tools allowlisted, provider-neutral, que adapta o
  pseudo-MCP ao function calling do provedor; não haverá servidor MCP externo.
- Índice RAG local pré-processado para manual e texto descritivo, com referências
  a fonte; início com recuperação lexical e interface substituível. Dados
  tabulares exatos permanecem fora do retrieval semântico.
- Gemini é candidato, mas o modelo do desafio não está escolhido/testado. A
  integração passa por `LLMClient`, sem fallback automático.
- Histórico em memória com TTL de 30 minutos; não durável. UI simples e limite de
  10 mensagens/minuto/IP foram aprovados.
- Deploy como um serviço web Render; health check `/healthz`; chave LLM como
  secret de ambiente.
- Lookup de pedido limitado a um `DemoCustomerContext` sintético fixo, criado no
  servidor e verificado contra a propriedade do pedido; não é autenticação real.
- Triagem operacional interna (`low`/`medium`/`high`) seleciona resposta,
  consulta ou tratamento seguro; nunca atribui score ao cliente.

## Waves e gates

### Wave 0 — Fechamento de decisões e contratos

**Escopo:** revisar SPEC-001 e contratos; confirmar contexto de pedido sintético,
UI, persistência, rate limit e tratamento conservador das políticas. Modelo pode
ser fechado antes da Wave 3.

**Aceite:** contrato revisado; decisões já confirmadas corretamente registradas;
spec aprovada explicitamente pelo operador. Modelo e cotas ficam como gate da
Wave 3, não como identidade/autenticação de produção.

**Bloqueio atual:** spec ainda é draft; aprovação explícita e validação formal do
contrato pendem.

### Wave 1 — Bronze → Silver e qualidade dos dados

**Escopo:** ler CSVs/PDF uma vez por build/startup; preservar Bronze; validar e
normalizar Silver; criar read models Gold locais e relatório de qualidade.

**Testes:** colunas ausentes, tipos, dinheiro, IDs, chaves estrangeiras, JSON de
specs, produto ativo sem estoque, promoção sem vigência, fontes com encoding.

**Aceite:** originais preservados; tabelas/read models repetíveis; erros
bloqueantes impedem queries; alertas são visíveis sem “autocorreção” dos dados.

### Wave 2 — Gold e tools determinísticas

**Escopo:** criar/reutilizar o índice local de políticas e texto descritivo;
implementar catalog tools sobre Gold e lookup com contexto sintético de servidor.

**Testes:** filtros, preço, estoque zero, promoções, citações do índice, lookup
do pedido pertencente ao demo e rejeição de pedido de outro cliente.

**Aceite:** tools passam sem LLM e sem rede; schemas de entrada/saída batem com
`agent-tools.md`.

### Wave 3 — API e orquestração LLM

**Escopo:** FastAPI/OpenAPI, provider adapter, pseudo-MCP allowlisted,
orquestração com triagem operacional, persona e respostas seguras.

**Testes:** request/response, chamadas permitidas, argumentos inválidos,
prompt injection no conteúdo, timeout/429, respostas sem evidência, handoff.
Unit tests usam provider fake; teste real do modelo é manual/opt-in e não gate
dos testes offline.

**Aceite:** contrato executável coincide com OpenAPI; sem tool arbitrária ou
resposta factual sem fonte; modelo selecionado passa avaliação opt-in de tools e
cota antes do deploy.

### Wave 4 — UI leve e Render

**Escopo:** página responsiva/acessível, conversa temporária, variáveis de
ambiente, container/blueprint, health check e deploy.

**Testes:** teclado/labels, viewport mobile, estados loading/erro, smoke test na
URL pública, health check após cold start.

**Aceite:** demo iniciável por clone limpo e URL pública; nenhum segredo no Git;
reinício não é apresentado como persistência.

### Wave 5 — Avaliação, evidência e release

**Escopo:** 3–5 conversas, revisão de segurança/qualidade, README final,
traceability e evidências de testes/IA. Publicação do GitHub fica com o operador.

**Aceite:** ACs cobertos; pelo menos uma conversa não trivial; limites e uso de
IA documentados. O operador executa e comprova os requisitos de publicação.

## Estratégia de testes

- `domain` e `application`: unit tests sem rede, framework HTTP ou LLM real.
- Ingestão: unit tests com fixtures, incluindo anomalias do material original.
- API: testes de contrato e integração com dependências fake.
- UI: testes dos estados críticos e smoke manual com teclado/viewport.
- LLM: fixtures determinísticas para unit tests, conjunto de cenários de
  avaliação e poucos testes opt-in com provedor real.
- Segurança: pedido não autorizado, prompt injection em texto de política,
  redaction e erros sem segredo/PII.

## Riscos e mitigação

| Risco | Mitigação |
| --- | --- |
| Cotas free/429 ou mudança de modelo | Provider port, timeout, erro seguro, validação antes da wave de deploy |
| Redação divergente de política | Citar as seções, distinguir procedimento de troca e garantia legal; encaminhar aplicação concreta sem aguardar confirmação de uma loja real |
| Dados desatualizados | Rotular snapshot, nunca prometer tempo real |
| Exposição de pedido | Contexto sintético fixo injetado no servidor; checagem de propriedade; nenhum dado real |
| Reinício Render elimina estado | MVP sem promessa de persistência; pergunta antes de adicionar storage |
| Retrieval incorreto | Consultas determinísticas para tabelas; índice versionado, citações e testes de política |
| PII no prompt/log | Minimização de retorno; logs sem payload integral |
