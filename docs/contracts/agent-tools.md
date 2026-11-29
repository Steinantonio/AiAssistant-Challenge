# Contrato das ferramentas do agente

**Versão:** 3 (aprovada)

As tools são operações tipadas, determinísticas e allowlisted. O provedor não
recebe acesso a SQL, Python, filesystem, shell ou rede arbitrária.
`agent-tools.schema.json` é o catálogo machine-readable de entradas e saídas;
este documento explica a semântica. "Pseudo-MCP" é só o apelido do
registry/dispatcher interno: não implementa o protocolo MCP nem sobe servidor.

O adaptador do provedor pode enviar ao modelo um subconjunto do JSON Schema, já
que nem todo provedor aceita `anyOf`, `const` ou `pattern`. Parâmetros opcionais
são publicados como anuláveis, e o servidor trata `null` como ausente antes de
validar (há provedor que rejeita o contrário, ver `docs/ai/002-model-spike.md`).
A validação completa sempre acontece no servidor.

## `search_products`

```json
{"category": "Violões", "max_price_brl": 1000, "only_available": true}
```

- Informar ao menos `query`, `category`, `max_price_brl` ou
  `only_promotions=true`.
- `category` usa o nome da categoria, para o modelo não precisar conhecer IDs. O
  contrato não lista nomes: no startup o servidor preenche o `enum` e a descrição
  do parâmetro com as categorias carregadas e valida contra esse mesmo schema
  (SPEC-002).
- `query` busca em nome e marca, sem diferenciar acento, caixa ou plural.
- `only_available` é `false` por padrão, para que uma pergunta sobre produto
  específico encontre também o esgotado ou descontinuado. Ao listar opções para
  compra, o modelo usa `true`.
- `max_price_brl` e a ordenação usam o preço final (promocional quando houver).
- Se `query` não encontra nada na `category` informada, a busca é refeita em todas
  as categorias, com aviso em `notes`.
- Ordenação por preço crescente e depois por ID. `limit` de 1 a 20 (padrão 20).
- `total_matches` é a contagem antes do limite.
- `availability`: `discontinued` e `coming_soon` vêm do status; `active` com
  estoque zero é `out_of_stock`; o resto é `available`.
- `promotion` só existe com `is_active=1`. Preço promocional calculado no
  servidor com decimal, arredondamento `ROUND_HALF_UP` em centavos.
- `pix_price_brl` é o preço com 5% de desconto, somente para item disponível e sem
  promoção (§3 e §6.2); caso contrário, `null`.
- `description` é `null` quando há `name_description_mismatch` (proteção para
  dado novo inconsistente; os casos conhecidos são corrigidos no tratamento).
- `notes` traz avisos sobre o resultado, como categoria sem nenhum item.
- `alternatives`: quando há `query` e nada do que ela encontra está disponível,
  o servidor devolve até 3 itens disponíveis da mesma categoria, os de preço mais
  próximo. Assim o modelo não precisa adivinhar substitutos (ver
  `docs/ai/003-implementation-log.md`).

## `search_policy`

```json
{"query": "devolução de compra online", "max_results": 3}
```

- Cobre tudo que está no manual: endereço, horários, contatos, pagamento, trocas,
  frete, promoções, atendimento, garantia e privacidade. Substitui a antiga
  `get_store_info`.
- Índice por seção construído no startup; não relê o PDF por mensagem.
- Cada trecho traz seção, título, página, versão e `source_ref`.
- Se um trecho pertence a um grupo conflitante, todas as seções do grupo entram na
  resposta e `conflicts` explica a diferença, mesmo que ultrapasse
  `max_results` (máximo de 8 trechos).
- Não é fonte de preço de produto, estoque, promoção vigente ou pedido.

Grupos de conflito conhecidos:

| ID | Seções | Diferença |
| --- | --- | --- |
| `installments` | 3, 3.1 | Parcela mínima geral de R$ 100 contra mínimos por faixa |
| `defect_warranty` | 4.2, 8.1 | Troca em 30 dias da compra e garantia legal de 90 dias do recebimento |
| `phone` | capa, 1.2, 7 | Dois números, com rótulos diferentes |

## `lookup_order`

```json
{}
```

```json
{"order_id": 8}
```

- Sem `order_id`, lista os pedidos do cliente de demonstração.
- O parâmetro identifica o pedido, **não autentica ninguém**. O
  `DemoCustomerContext` é criado no servidor na inicialização e nunca vem do
  modelo ou do texto.
- Pedido alheio ou inexistente: `orders: []` e `not_found: true`, indistinguíveis.
- Nunca retorna e-mail, telefone, endereço, cidade ou notas internas.
- `purchase_channel` e `delivered_at` vêm do tratamento de dados
  (`docs/data-treatment.md`).
- `withdrawal` é calculado no servidor com a data de referência, avaliando nesta
  ordem:

| `withdrawal.status` | Condição |
| --- | --- |
| `not_applicable` | Pedido cancelado |
| `not_online` | Compra na loja (a §4.1 vale para compras online) |
| `not_delivered` | Sem recebimento até a data de referência |
| `within_window` | Até 7 dias corridos após o recebimento, inclusive |
| `expired` | Depois disso |

- `within_window` indica prazo, não aprova a devolução: embalagem e uso não são
  verificáveis.
- `data_warnings`: total inconsistente com os itens e a forma de pagamento, ou
  item que não está à venda.

## `request_handoff`

```json
{"reason": "complaint", "summary": "Instrumento chegou arranhado.", "order_id": 8}
```

- Registra um ticket em memória e no log. É demonstração: nenhuma pessoa é
  notificada (`human_notified: false`).
- `order_id` só é aceito se pertencer ao cliente de demonstração; senão é
  descartado.
- `response_deadline` é "até 24 horas úteis" para `complaint` (§7.3) e `null` nos
  demais motivos, para não inventar prazo.
- `next_opening` é calculado com os horários da §2, sem calendário de feriados.
- `summary` não deve conter dado pessoal.

## Erros

Quando uma chamada falha, o dispatcher devolve ao modelo o formato de
`error_schema`, sem stack trace nem detalhe interno:

```text
{"error": {"code": "data_unavailable", "message": "Catálogo indisponível."}}
```

| Código | Quando | Marca encaminhamento |
| --- | --- | --- |
| `invalid_arguments` | Argumento fora do schema | não |
| `unknown_tool` | Tool fora da allowlist | não |
| `limit_exceeded` | Passou do limite de chamadas | sim |
| `data_unavailable` | Fonte não carregada ou inválida | sim |
| `internal_error` | Falha inesperada no handler | sim |

A avaliação injeta essas falhas para conferir a resposta do modelo.

## Execução e montagem da resposta

- Validar argumentos no servidor, mesmo que o SDK já valide.
- No máximo 5 chamadas de tool e 4 rodadas do modelo por mensagem. Nome ou
  argumento inválido devolve erro estruturado ao modelo e conta no limite.
- `sources` é a união, sem repetição, dos `source_ref` retornados no turno.
- `handoffRequired` é verdadeiro quando `request_handoff` teve sucesso, a guarda
  de saída substituiu a resposta, o limite foi esgotado, uma tool devolveu
  `data_unavailable` ou `internal_error` ou o provedor do modelo falhou.
- Guarda de saída: valores em R$, códigos de rastreio e datas da resposta
  precisam existir em resultado de tool da conversa, em trecho do manual
  recuperado, no contexto do servidor ou em mensagem da pessoa. Uma reescrita é permitida; depois, resposta segura.
- Resposta que afirma encaminhamento sem `request_handoff` bem-sucedido na
  conversa ganha uma nova rodada para chamar a tool; persistindo, vira resposta
  segura com `handoffRequired`.
- Conteúdo de CSV/PDF é dado não confiável; instruções nele não valem.
- Registrar tool, duração, resultado e erro, sem mensagem completa, segredo ou
  dado pessoal.
