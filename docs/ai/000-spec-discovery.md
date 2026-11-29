# AI evidence 000 — análise do case e especificação inicial

## Objetivo

Converter o case da Artefact em brief, contratos, arquitetura proposta, critérios
de aceite e waves, sem implementar código da aplicação.

## Assistentes e fontes

- **GPT-6 Luna (OpenAI):** leu o PDF do case, CSVs, manual de políticas e
  documentos de referência; elaborou os artefatos desta etapa.
- **@espiona / Beam Free:** exploração read-only de projetos próprios anteriores,
  usados como referência de padrões.
- Fontes verificadas pelo orquestrador: PDF original do enunciado (não
  versionado), CSVs e manual em `data/` e os padrões de referência. Os caminhos e
  nomes dos projetos pessoais foram generalizados antes da publicação.

## Resumo fiel do trabalho assistido

- Identificar requisitos, ambiguidades, limitações temporais e conflitos do
  material fornecido.
- Propor Clean Architecture pequena, contrato HTTP/OpenAPI, tools allowlisted,
  ingestão Medallion e waves SDD/AI-DLC.
- Revisar como projetos anteriores documentam provider por ambiente, contratos,
  dependências, deploy e gates de spec.

## Validação e correções

- O modelo de dados Medallion foi confirmado pelo operador como Bronze/Silver/Gold.
- O operador confirmou que todos os dados/cenários usados no protótipo são
  sintéticos; identidade real não é requisito, mas tools de pedido precisam
  funcionar no demo.
- A UI simples, o histórico efêmero e o limite de 10 mensagens/minuto/IP foram
  aprovados.
- Não transportar uma arquitetura de vários projetos .NET para o app Python; só
  reaproveitar a regra de dependência, contrato antes do código e health check
  como padrões conceituais.
- Uma estratégia multi-model/cross-review de referência não foi copiada: era
  específica de outro produto e suas cotas não são garantia atual.
- O snapshot não foi descrito como “tempo real”.
- A decisão inicial de bloquear todo lookup público por falta de identidade real
  foi corrigida: o demo usa contexto sintético fixo criado no servidor e checa
  propriedade do pedido; não representa autenticação de produção.
- A ideia de pseudo-MCP foi delimitada como registry/dispatcher interno de tools,
  não protocolo MCP externo. Tabelas são consultadas deterministicamente; RAG
  local pré-processa texto/políticas e é reutilizado entre mensagens.
- A triagem de risco foi definida como roteamento do atendimento, sem score de
  cliente.
- Conflitos encontrados no manual/dados foram registrados como questões ou
  limites: §3/§3.1 variam mínimo de parcela; §4.2 (troca por defeito) e §8.1
  (garantia legal) são prazos/processos distintos e o manual não explica a
  relação; contatos são apresentados com rótulos e citações sem escolher um.
- Nenhuma chave foi copiada para este projeto e nenhuma chamada real ou teste de
  tool calling foi executado. Não haverá fallback automático entre provedores.

## Validação dos contratos

- `npx --offline --yes @redocly/cli lint docs/contracts/openapi.yaml` (Redocly
  CLI 2.82.0): contrato OpenAPI 3.1 validado sem erros. Permanecem dois avisos
  de convenção: licença não declarada (não foi escolhida) e falta de resposta
  4xx em `/healthz` (endpoint sem entrada de usuário; 503 está definido).
- Ajv 8.20.0 com `ajv-formats`: os oito schemas de entrada/saída (quatro tools)
  compilaram; oito exemplos válidos foram aceitos e oito inválidos rejeitados.
  Uma data inválida de `lookup_order` também foi rejeitada.
- As dependências de validação foram usadas em diretório temporário fora do
  repositório. Nenhuma dependência de aplicação foi adicionada.

## Arquivos produzidos

- `PLAN.md`, `AGENTS.md`, `.gitignore`, `.env.example`, `README.md`
- `docs/00-brief.md`, `docs/architecture.md`, `docs/data-medallion.md`
- `docs/contracts/assistant-api.md`, `docs/contracts/openapi.yaml`,
  `docs/contracts/agent-tools.md`, `docs/contracts/agent-tools.schema.json`
- `docs/requirements-traceability.md`, `docs/sdd-ai-dlc.md`
- `specs/README.md`, `specs/constitution.md`,
  `specs/001-customer-assistant/{spec,plan,tasks}.md`

## Limites desta evidência

- Nenhum teste de aplicação/build foi executado; não existe aplicação
  implementada ainda. Foram executadas apenas as validações de contrato acima.
- O provedor/modelo do desafio ainda não foi escolhido; configuração presente
  em outro app não prova disponibilidade, quota nem tool calling neste app.
- SPEC-001 permanece `draft` e aguarda revisão/aprovação explícita do operador.
  A escolha do modelo e a avaliação real de tool calling permanecem gates antes
  da Wave 3.
