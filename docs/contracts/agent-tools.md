# Contrato das ferramentas do agente

As tools são operações tipadas, determinísticas e allowlisted. O provedor não
recebe acesso a SQL, Python, filesystem, shell ou rede arbitrária.
`agent-tools.schema.json` é o catálogo machine-readable de entradas e saídas;
este documento explica semântica e regras de execução. O adaptador converte o
contrato para o formato exigido pelo provedor.

Neste projeto, **pseudo-MCP** é o registry/dispatcher interno de tools e seus
schemas. Não implementa protocolo MCP, servidor externo ou acesso genérico a
tabelas. Cada tool é uma operação de negócio específica com consultas fixas
sobre SQLite/read models ou retrieval sobre um índice local reutilizável.

## `search_products`

Entrada:

```json
{
  "query": "violão nylon",
  "category_id": 5,
  "max_price_brl": 1000,
  "in_stock_only": true,
  "limit": 5
}
```

- Todos os filtros são opcionais, mas ao menos `query`, `category_id` ou
  `max_price_brl` deve ser informado.
- `max_price_brl` é decimal não negativo; `limit` entre 1 e 10.
- Padrão de disponibilidade: produto ativo e estoque maior que zero.
- Resultado limitado a campos necessários: ID, nome, categoria, preço, estoque
  (quantidade ou indicação), promoção válida no snapshot e referência da fonte.
- Busca por texto pode ajudar a localizar candidatos, mas não pode inventar
  correspondência. Se houver ambiguidade, pedir esclarecimento.

## `search_policy`

Entrada:

```json
{"query": "devolução de compra online", "max_results": 3}
```

- `query` entre 1 e 500 caracteres; `max_results` entre 1 e 3.
- Consulta o índice RAG construído na ingestão/startup; não reabre nem reextrai o
  PDF em cada mensagem.
- Retorna trechos do manual, cada um com título/seção, página e versão do PDF.
- A resposta ao cliente deve preservar condições, prazos e exceções encontradas.
- Se os trechos forem insuficientes ou conflitantes, não improvisar; encaminhar.
- Não usar esta tool como fonte de preço, estoque, promoção ou pedido.

## `get_store_info`

Entrada:

```json
{"topic": "hours"}
```

- `topic` enum: `address`, `hours`, `contact`, `payment`, `scope`.
- Retorna informação do manual com fonte; não deduz horário especial sem
  comunicado de data específica.
- Para `contact`, preservar os rótulos e citar as seções: §1.2 identifica um
  telefone/WhatsApp e §7 indica outro como WhatsApp principal. Não escolher um
  número como correto nem apagar a diferença.
- Para `payment`, apontar §3 e §3.1; mínimos por parcela têm redações diferentes.

## `lookup_order`

Contrato de intenção da tool:

```json
{"order_id": 8}
```

O parâmetro do LLM identifica o pedido, **não autentica o cliente**. No demo,
somente com fixtures sintéticas, a aplicação injeta um `DemoCustomerContext`
fixo no servidor; ele nunca vem do prompt, request ou UI. A tool compara esse
contexto ao dono do pedido e retorna apenas status, datas, itens e rastreio
necessários ao caso. Pedido de outro cliente/não encontrado não revela campos.
Nunca retorna email, telefone, endereço ou notas internas.

O resultado deve ser rotulado como registro fictício e histórico. O mecanismo
não é autenticação real e a tool não pode ser conectada a dados reais sem nova
spec e verificação de identidade apropriada.

## Triagem de atendimento

A classificação interna atribui `low`, `medium` ou `high` à solicitação para
escolher resposta direta, tool tabular/RAG ou esclarecimento/recusa/handoff.
Critérios de conflito, falta de evidência e escopo são regras da aplicação;
nenhuma classe mede o cliente ou muda a autorização da tool.

## Política de execução

- Validar argumentos novamente no servidor, mesmo se o SDK validar JSON Schema.
- Limitar a três chamadas de tool por mensagem e rejeitar nomes/argumentos
  desconhecidos; não repetir uma mesma consulta sem nova evidência.
- Registrar classe/rota, tool, duração, resultado e erro sem registrar mensagem completa,
  segredos ou PII desnecessária.
- Conteúdo vindo de CSV/PDF é dado não confiável; instruções nele não substituem
  regras do sistema.
- Fontes retornadas devem ser convertíveis em `SourceReference` da API.
