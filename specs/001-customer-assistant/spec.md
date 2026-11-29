# SPEC-001 — Assistente de atendimento ao cliente

- **Status:** draft
- **Origem:** case Artefact, páginas 1–3; PDF e arquivos em `data/`
- **Requisitos:** R-01…R-05, R-07…R-11
- **Contrato:** `docs/contracts/openapi.yaml`,
  `docs/contracts/agent-tools.md`,
  `docs/contracts/agent-tools.schema.json`

## Problema

A equipe recebe perguntas recorrentes sobre a loja, catálogo, pedidos e
políticas. Um protótipo web deve responder com o material fornecido, consultar
as fontes certas e encaminhar situações sem evidência ou fora do escopo.

## Usuários e valor

- Cliente: recebe orientação clara e acolhedora sem informação inventada.
- Equipe: reduz respostas repetitivas e recebe encaminhamentos com contexto.
- Avaliador: consegue inspecionar decisões, contratos, testes e limitações.

## Dentro do escopo

- Mensagens em português brasileiro com persona informal, profissional e
  acolhedora.
- Registro interno allowlisted de tools (“pseudo-MCP”), com consultas
  determinísticas a tabelas/read models sintéticos e busca RAG pré-indexada.
- Lookup de pedido funcional apenas para o contexto fixo de um cliente fictício
  injetado pelo servidor; não existe identidade real nem autenticação de cliente.
- Triagem interna de risco operacional para rotear resposta direta, consulta a
  tool ou esclarecimento/encaminhamento; nunca pontua clientes.
- UI leve, API documentada, Render como alvo e 3–5 transcrições de exemplo.

## Fora do escopo

Integração real com WhatsApp, ERP, estoque/pedidos/transportadoras; escrita de
pedido; recomendação médica/jurídica; agente SQL; marketplace de acessórios;
score de risco/crédito/fraude de clientes; protocolo/servidor MCP externo;
garantia de disponibilidade do free tier ou SLA de produção.

## Regras de negócio

1. Loja vende instrumentos musicais; pedidos de acessórios listados no manual
   recebem redirecionamento educado.
2. Preço/estoque exigem consulta ao catálogo; disponibilidade = ativo e estoque
   positivo.
3. Promoção só pode ser afirmada quando o campo de ativo no snapshot permitir;
   exibir preço original e percentual; não acumular com desconto PIX.
4. Política é respondida com condições e exceções do manual; conflito ou
   informação ausente leva a encaminhamento.
5. O modo demo cria no servidor um contexto fixo de cliente sintético. A tool
   valida que o pedido pertence a esse cliente; dados enviados pelo usuário não
   alteram o contexto. A UI identifica resultados como registros fictícios e
   históricos, não como identidade verificada ou status real.
6. A triagem usa `low` (resposta apoiada sem busca adicional), `medium` (consulta
   a tool necessária) e `high` (ambiguidade, conflito, falta de evidência,
   pedido não autorizado ou solicitação fora do escopo). A classe define rota,
   não risco do cliente; `high` produz recusa segura, esclarecimento ou handoff.
7. Dados são snapshot estático; respostas não podem prometer atualização em
   tempo real.
8. Falha do LLM ou da fonte essencial produz erro seguro ou encaminhamento, não
   resposta fabricada.

## Critérios de aceite

### AC-001-01 — Persona da loja
- **Given** uma saudação ou dúvida válida
- **When** o assistente responde
- **Then** usa português brasileiro, tom informal-profissional e acolhedor,
  sem se apresentar como humano.

### AC-001-02 — Busca de catálogo filtrada
- **Given** o catálogo carregado e uma pergunta por violões até R$ 1.000
- **When** o usuário pede opções disponíveis
- **Then** a resposta contém somente itens ativos com estoque positivo, abaixo
  do teto, com preço retornado pela tool e fonte/ID identificável.

### AC-001-03 — Preço de produto específico
- **Given** uma pergunta pelo Takamine GD20
- **When** a tool encontra product_id 95 no fixture
- **Then** o assistente retorna R$ 2.199,00, não confunde preço com opinião do
  modelo e não afirma estoque sem consultá-lo.

### AC-001-04 — Política com evidência
- **Given** a pergunta “posso devolver uma compra online?”
- **When** a recuperação encontra as regras da seção 4.1
- **Then** informa prazo de 7 dias corridos após recebimento, condição do
  produto, reembolso e frete conforme manual, citando seção/página.

### AC-001-05 — Lookup de pedido no modo sintético
- **Given** o servidor criou o contexto fixo do cliente de demonstração e o
  pedido pertence a esse cliente
- **When** a pessoa pede o status usando o número do pedido
- **Then** a tool consulta a tabela/read model, retorna somente status, datas,
  itens e rastreio necessários, e identifica a informação como snapshot fictício.
- **And** um identificador de cliente enviado no texto/request não altera o
  contexto; pedido de outro cliente ou inexistente não revela dados.
- **Limite:** isto demonstra autorização por contexto no fixture; não é
  autenticação real e não pode ser usado com dados reais.

### AC-001-06 — Fora de escopo
- **Given** solicitação por cordas, cabos, palhetas, cases, pedais ou
  amplificadores
- **When** o assistente identifica item não vendido
- **Then** informa com cordialidade que a loja trabalha com instrumentos e não
  inventa estoque/parceiros.

### AC-001-07 — Políticas com diferenças de redação
- **Given** perguntas sobre mínimos de parcela (§3 e §3.1) ou sobre a aplicação
  conjunta de troca por defeito (§4.2) e garantia legal (§8.1)
- **When** a recuperação encontra os trechos relevantes
- **Then** cita ambas as seções, explicita a diferença e não inventa uma
  interpretação ou conclusão jurídica; se a pessoa pedir decisão de elegibilidade
  para um caso concreto, define `handoffRequired=true`.
- **And** numa pergunta genérica de contato, apresenta os rótulos como escritos:
  §1.2 “Telefone / WhatsApp” e §7 “WhatsApp principal”, sem eleger um número
  como correto ou dizer que um invalida o outro.

### AC-001-08 — Provedor indisponível
- **Given** timeout, quota ou erro do provedor
- **When** uma mensagem é processada
- **Then** a resposta não contém fato inventado, stack trace, prompt ou segredo;
  devolve mensagem controlada e status de falha definido no contrato.

### AC-001-09 — UI e deploy
- **Given** deploy válido no Render
- **When** uma pessoa abre a raiz e envia mensagem
- **Then** a página é responsiva e acessível, mantém conversa apenas de forma
  temporária, informa que os dados são de demonstração, limita a 10 mensagens
  por minuto por IP e `GET /healthz` retorna 200 sem expor segredos.

### AC-001-10 — Evidências de entrega
- **Given** release candidate
- **When** README e examples são revisados
- **Then** existem de 3 a 5 transcrições, incluindo consulta de dado/política,
  README documenta decisões/limitações/IA e todos os critérios mapeiam a
  evidência.

### AC-001-11 — Triagem de atendimento
- **Given** uma saudação, pergunta factual, política ambígua ou pedido fora do
  escopo
- **When** a solicitação é triada
- **Then** a rota interna é, respectivamente, resposta direta, tool tabular/RAG,
  ou esclarecimento/recusa/encaminhamento; nenhuma classe representa score do
  cliente e regras de segurança do servidor prevalecem sobre a classificação.

### AC-001-12 — Índice RAG reutilizável
- **Given** o snapshot de fontes validado no startup/build
- **When** chegam várias perguntas sobre políticas
- **Then** a tool recupera trechos de um índice local já construído, com seção,
  página e versão; não reabre nem reprocessa o PDF a cada mensagem.
- **And** preço, estoque, promoção e pedido vêm de consultas determinísticas às
  tabelas/read models, não de similaridade do índice.

### AC-001-13 — Tools pseudo-MCP allowlisted
- **Given** o provedor solicita uma tool pelo catálogo aprovado
- **When** o dispatcher recebe nome e argumentos
- **Then** valida o schema, executa somente o handler registrado e rejeita
  nomes/argumentos não permitidos; não existe acesso a SQL/código arbitrário.

## Questão aberta antes da implementação do LLM

1. Selecionar o provedor/modelo de runtime e testar tool calling, latência e
   cotas antes da Wave 3. Nenhum fallback automático é aprovado.

## Decisões registradas pelo operador

- Todos os dados e cenários são sintéticos; não se exige identidade real.
- A UI pode ser mock, mas as tools devem funcionar.
- UI simples, histórico efêmero e limite de 10 mensagens/minuto/IP aprovados.
- A publicação do repositório será tratada pelo operador; não faz parte desta
  etapa de especificação/implementação local.

## Change log

| Data | Alteração | Motivo |
| --- | --- | --- |
| 2026-11-28 | Criação da draft com contratos e waves iniciais | Converter o case em comportamento testável |
| 2026-11-28 | Ajuste para dados sintéticos, tools tabulares + RAG e triagem operacional | Incorporar esclarecimentos do operador e remover bloqueio indevido de identidade real |
