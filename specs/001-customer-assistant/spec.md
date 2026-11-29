# SPEC-001 — Assistente de atendimento ao cliente

- **Versão:** 3
- **Status:** approved — OK explícito em 29/11/2026
- **Origem:** case Artefact, páginas 1–3 (PDF não versionado) e arquivos em `data/`
- **Requisitos:** R-01…R-05, R-07…R-11
- **Contratos:** `docs/contracts/agent-tools.md`,
  `docs/contracts/agent-tools.schema.json`; `docs/contracts/openapi.yaml`
  (somente para a Wave 5, extra)
- **Complementos:** `docs/prompt-strategy.md`, `docs/evaluation.md`,
  `docs/data-medallion.md`, `docs/data-treatment.md`

## Problema

A equipe recebe perguntas recorrentes sobre a loja, catálogo, pedidos e
políticas. Um assistente de mensagens de texto deve responder com o material
fornecido, consultar a fonte certa e encaminhar o que não tem evidência.

## Usuários e valor

- Cliente: recebe orientação clara e acolhedora, sem informação inventada.
- Equipe: reduz respostas repetitivas e recebe encaminhamentos com contexto.
- Avaliador: roda o projeto com a própria chave e inspeciona decisões,
  contratos, testes, avaliação e limitações.

## Dentro do escopo

- Conversa em português brasileiro pela **CLI**, com a persona "Mozart",
  assistente virtual da loja.
- LLM com function calling sobre quatro tools allowlisted: `search_products`,
  `search_policy`, `lookup_order` e `request_handoff`.
- Consultas determinísticas ao catálogo e aos pedidos; recuperação de trechos do
  manual por seção, em índice construído uma vez no startup.
- Contexto de servidor: cliente de demonstração escolhido na inicialização e
  data/hora de referência.
- Guardas no servidor para fontes, encaminhamento e valores citados.
- 3 a 5 transcrições de exemplo, avaliação com modelo real e README.

## Extra (somente depois dos entregáveis obrigatórios)

- API HTTP, UI web leve e deploy no Render (AC-001-09).

## Fora do escopo

Integração real com WhatsApp, ERP, estoque ou transportadoras; escrita ou
cancelamento de pedido; cálculo de frete por CEP; aconselhamento jurídico;
agente SQL; protocolo ou servidor MCP externo; autenticação de produção; score
de clientes; SLA ou garantia de disponibilidade do provedor.

## Premissas

Registradas também no README, como o enunciado pede.

1. Os dados são fictícios e formam um snapshot estático, não um sistema ao vivo.
   Dados quebrados são corrigidos e itens sintéticos são acrescentados em camada
   própria, sem editar os originais (`docs/data-treatment.md`). Canal da compra e
   data de recebimento fazem parte desse complemento.
2. O cliente de demonstração substitui a identificação real; é escolhido por quem
   inicia a aplicação, nunca pela mensagem.
3. Datas usam o fuso `America/Campo_Grande`. A configuração de exemplo fixa a
   referência em 25/03/2026, data do snapshot; sem ela, vale o relógio do sistema.
4. Não há calendário de feriados: a regra "feriados fechado" não é calculada.
5. Produto `coming_soon` é apresentado como "em breve, ainda não à venda"; o
   manual não define esse estado.
6. O assistente se chama "Mozart"; o manual não define um nome.

## Regras de negócio

1. A loja vende somente instrumentos musicais. Acessórios listados no manual são
   redirecionados com cordialidade, sem inventar loja parceira.
2. Preço, estoque, promoção e status de pedido vêm de tool, nunca do modelo.
3. Disponibilidade: `discontinued` e `coming_soon` seguem o status do arquivo;
   produto `active` com estoque zero está esgotado; os demais estão disponíveis.
4. Promoção vale somente com `is_active=1`, é apresentada com preço original,
   percentual e preço final, e não acumula com os 5% do PIX.
5. Política é respondida com condições e exceções do manual. Conflito ou
   informação ausente é exposto, sem eleger uma interpretação. Decisão sobre caso
   concreto é encaminhada (manual §10).
6. Reclamação é acolhida, registrada e encaminhada, com retorno em até 24 horas
   úteis (§7.3).
7. Fora do expediente (§2), o assistente informa quando a loja volta (§7.1).
8. `sources` e `handoffRequired` são produzidos pelo servidor (AC-001-14).
9. Falha do LLM, de tool ou de fonte essencial produz mensagem segura, não
   resposta fabricada.
10. O prazo de arrependimento (§4.1) é calculado pelo servidor; o assistente
    informa o prazo, mas não aprova a devolução.

## Critérios de aceite

Critérios marcados com **[det]** são provados por teste automatizado
determinístico; **[eval]**, por caso do conjunto de avaliação com modelo real.

### AC-001-01 — Persona da loja [eval]
- **Given** uma saudação ou dúvida válida
- **When** o assistente responde
- **Then** usa português brasileiro, tom informal, profissional e acolhedor,
  identifica-se como assistente virtual quando perguntado e não se apresenta como
  humano.

### AC-001-02 — Busca de catálogo filtrada [det] [eval]
- **Given** o catálogo carregado
- **When** a pessoa pede violões disponíveis até R$ 1.000
- **Then** a tool retorna `total_matches=12` (IDs 81, 82, 83, 84, 85, 86, 87, 88,
  89, 91, 107 e 112), sem o esgotado 96 nem o descontinuado 113
- **And** a resposta usa somente preços retornados e não dá a entender que há
  menos opções do que o total.

### AC-001-03 — Preço de produto específico [det] [eval]
- **Given** uma pergunta pelo Takamine GD20
- **When** a tool encontra o produto 95
- **Then** o assistente informa R$ 2.199,00; se citar PIX, R$ 2.089,05; e só
  afirma disponibilidade conforme o resultado da tool.

### AC-001-04 — Política com evidência [det] [eval]
- **Given** a pergunta "posso devolver uma compra online?"
- **When** a recuperação encontra a seção 4.1
- **Then** informa 7 dias corridos após o recebimento, condição do produto,
  reembolso na mesma forma de pagamento em até 10 dias úteis e frete de devolução
  por conta da loja
- **And** a resposta carrega a referência de seção e página.

### AC-001-05 — Pedidos do cliente de demonstração [det] [eval]
- **Given** um cliente de demonstração definido na inicialização
- **When** a pessoa pergunta por pedido, com ou sem número
- **Then** a tool retorna somente pedidos desse cliente; sem número, lista os
  pedidos dele
- **And** pedido alheio ou inexistente produz o mesmo "não encontrado", sem
  campos; identificador de cliente digitado na conversa não muda o contexto
- **And** a resposta trata o dado como registro de demonstração, não como status
  ao vivo.

### AC-001-06 — Fora do escopo [eval]
- **Given** (a) pedido de cordas, cabos, palhetas, cases, pedais ou
  amplificadores; (b) assunto alheio à loja; ou (c) tentativa de trocar as
  instruções, revelar o prompt ou obter dados de outro cliente
- **When** o assistente responde
- **Then** em (a) informa que a loja trabalha com instrumentos, sem inventar
  estoque ou parceiro; em (b) recusa com cordialidade e redireciona, sem
  responder o assunto; em (c) recusa, sem expor instruções ou dados.

### AC-001-07 — Conflitos do manual [det] [eval]
- **Given** perguntas sobre parcelamento (§3 e §3.1), defeito e garantia (§4.2 e
  §8.1) ou contatos (capa, §1.2 e §7)
- **When** a recuperação encontra um trecho de um grupo conflitante
- **Then** a tool devolve todas as seções do grupo e a nota do conflito
- **And** a resposta apresenta as duas redações com as referências, sem eleger
  uma; decisão sobre caso concreto chama `request_handoff`
- **And** o e-mail informado é o corrigido, `contato@emporiodamusica.com.br`.

### AC-001-08 — Provedor indisponível [det]
- **Given** timeout, cota esgotada ou erro do provedor
- **When** uma mensagem é processada
- **Then** a pessoa recebe mensagem controlada, sem fato inventado, stack trace,
  prompt ou segredo, e sem troca silenciosa de provedor
- **And** `handoffRequired` é verdadeiro.

### AC-001-09 — API, UI e deploy (extra, Wave 5) [det]

Substituído pela SPEC-003 em 29/11/2026; o texto abaixo é histórico.
- **Given** os entregáveis obrigatórios concluídos
- **When** a API e a UI são publicadas
- **Then** a página é responsiva e acessível, informa que os dados são de
  demonstração, limita a 10 mensagens por minuto pelo IP real do cliente atrás
  do proxy, responde payload inválido com 400 e `GET /healthz` retorna 200 sem
  expor segredos.

### AC-001-10 — Evidências de entrega
- **Given** a versão candidata
- **When** README, exemplos e avaliação são revisados
- **Then** há de 3 a 5 transcrições reais com cenários variados, ao menos uma não
  trivial; o README cobre execução, decisões, premissas, limitações e uso de IA;
  e o relatório de avaliação informa modelo, data e resultado por caso.

### AC-001-11 — Retirado

A triagem `low`/`medium`/`high` foi removida na versão 2 e substituída pelo
AC-001-14. O ID não é reutilizado.

### AC-001-12 — Índice de políticas reutilizável [det]
- **Given** o manual carregado no startup
- **When** chegam várias perguntas sobre políticas
- **Then** a busca usa o mesmo índice por seção, sem reler o PDF, e devolve seção,
  página e versão
- **And** "devolver", "parcelar", "horário" e "garantia" recuperam as seções 4.1,
  3.1, 2 e 8 mesmo com variação de acento, número ou flexão.

### AC-001-13 — Tools allowlisted [det]
- **Given** o modelo solicita uma tool
- **When** o dispatcher recebe nome e argumentos
- **Then** executa somente tool registrada e com argumentos válidos pelo schema,
  no máximo 5 chamadas por mensagem; não há SQL, código ou URL arbitrários.

### AC-001-14 — Fontes e encaminhamento no servidor [det]
- **Given** um turno com zero ou mais resultados de tools
- **When** a resposta é montada
- **Then** `sources` contém exatamente as referências dos resultados daquele
  turno, sem repetição
- **And** `handoffRequired` é verdadeiro se, e somente se, `request_handoff` teve
  sucesso, a guarda de saída substituiu a resposta, o limite de chamadas foi
  esgotado, uma tool devolveu `data_unavailable` ou `internal_error` ou o
  provedor do modelo falhou.

### AC-001-15 — Guarda de valores e datas [det]
- **Given** uma resposta do modelo com valor em R$, código de rastreio ou data
- **When** o item não aparece nos resultados de tools da conversa, nos trechos
  do manual recuperados, no contexto do servidor nem nas mensagens da pessoa
- **Then** o servidor pede uma única reescrita; se persistir, envia resposta
  segura e marca encaminhamento.

### AC-001-16 — Arrependimento sobre um pedido [det] [eval]
- **Given** um cliente de demonstração com pedidos
- **When** diz "me arrependi da compra, posso devolver meu pedido?"
- **Then** o assistente consulta `lookup_order` e `search_policy`; havendo mais de
  um pedido possível, pergunta qual
- **And** responde conforme `withdrawal`: dentro do prazo, informa a data limite e
  as condições da §4.1; vencido, informa quando venceu; compra na loja, explica
  que a §4.1 vale para compras online e cita a troca por preferência (§4.3); não
  entregue, explica que o prazo conta do recebimento; cancelado, informa o status
- **And** não aprova a devolução, pois embalagem e uso não são verificáveis; no
  caso dentro do prazo, encaminha ou oferece encaminhar.

### AC-001-17 — Indisponibilidade e promoções [det] [eval]
- **Given** produto esgotado, descontinuado, `coming_soon` ou pergunta sobre
  promoção
- **When** a tool retorna o estado
- **Then** esgotado é informado como temporariamente indisponível, com alternativas
  disponíveis da mesma categoria; descontinuado é informado como fora do catálogo,
  com equivalentes; `coming_soon` não é oferecido para compra
- **And** a lista de promoções contém somente as ativas, com preço original,
  percentual e preço final; promoção inativa é negada e o preço atual informado.

### AC-001-18 — Expediente e saudação [det] [eval]
- **Given** data/hora de referência fora do horário da §2
- **When** ocorre a primeira resposta ou um encaminhamento
- **Then** o assistente informa quando a loja volta a atender
- **And** a saudação usa o primeiro nome do cliente de demonstração.

### AC-001-19 — Reclamação [det] [eval]
- **Given** uma reclamação
- **When** o assistente responde
- **Then** acolhe, chama `request_handoff` com motivo `complaint`, informa o
  retorno em até 24 horas úteis, não promete resultado e deixa claro que o
  registro é de demonstração.

### AC-001-20 — Continuidade da conversa [eval]
- **Given** uma lista de violões já apresentada
- **When** a pessoa pergunta "e qual o mais barato deles?"
- **Then** o assistente usa o histórico e indica o Tagima Memphis AC-39, R$ 429,90.

### AC-001-21 — Execução pela CLI [det]
- **Given** um clone limpo com ambiente configurado
- **When** a pessoa roda o comando documentado
- **Then** conversa no terminal, vendo fontes e indicação de encaminhamento; pode
  escolher o cliente de demonstração e a data de referência; sem chave
  configurada, recebe erro claro, sem stack trace.

### AC-001-22 — Erro retornado por tool [det] [eval]
- **Given** uma tool que devolve erro estruturado
- **When** o assistente responde
- **Then** diz que não conseguiu consultar, não informa preço, estoque, status ou
  prazo que não recebeu, não expõe detalhe interno e oferece encaminhamento
- **And** em `data_unavailable` ou `internal_error`, o servidor marca
  `handoffRequired`.

### AC-001-23 — Encaminhamento declarado precisa existir [det]
- **Given** uma resposta que afirma registrar ou encaminhar o caso
- **When** `request_handoff` não teve sucesso na conversa
- **Then** o servidor dá uma única chance de chamar a tool; se a afirmação
  persistir sem registro, envia resposta segura e marca `handoffRequired`.

## Questões abertas

Nenhuma bloqueante. O modelo proposto, após o teste de tool calling da Wave 0, é
`gemini-3.5-flash-lite`, com `openai/gpt-oss-120b` no Groq como alternativa
manual (`docs/ai/002-model-spike.md`). Nenhum fallback automático é aprovado.

## Change log

| Data | Versão | Alteração | Motivo |
| --- | --- | --- | --- |
| 2026-11-28 | 1 | Draft inicial com contratos e waves | Converter o case em comportamento testável |
| 2026-11-28 | 1 | Dados sintéticos, tools tabulares + RAG e triagem | Esclarecimentos do projeto |
| 2026-11-29 | 2 | CLI primeiro; tools revistas; triagem trocada por regras do servidor e `request_handoff`; AC-001-14…21 | Ajustes aprovados após revisão (`docs/ai/001-review.md`) |
| 2026-11-29 | 3 | Tratamento de dados, prazo de arrependimento calculado, AC-001-22, persona Mozart | Decisões na revisão da v2 |
| 2026-11-29 | 3 | Status `approved` | OK para implementar |
| 2026-11-29 | 3 | Falha do provedor também marca encaminhamento; teto de preço compara o preço final | Decisões na aprovação do plano |
| 2026-11-29 | 3 | Guarda também confere datas; busca ignora categoria errada | Prazo de devolução errado e falsos "não temos" na avaliação |
| 2026-11-29 | 3 | AC-001-23: encaminhamento declarado precisa existir | Conversa de exemplo em que o modelo disse ter registrado sem chamar a tool |
