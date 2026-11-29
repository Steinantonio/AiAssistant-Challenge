# Arquitetura proposta

**Versão:** 2. **Estado:** aprovada com a SPEC-001 em 29/11/2026.

## Princípios

- Clean Architecture pequena, visível e testável, sem pacotes artificiais.
- Dependências apontam para dentro: o domínio não conhece framework, provedor,
  arquivo nem terminal.
- Contratos e esquemas de tools definem a interface antes da implementação.
- O LLM interpreta a intenção e redige; **fatos, fontes e encaminhamento são do
  servidor**.
- A menor solução que atende ao case: um processo, dados em memória.

## Limites de dependência

```text
presentation (CLI; API e UI como extra)  ── composition root
        ├──> application ──> domain
        └──> infrastructure ──> application (ports) ──> domain
```

| Camada | Responsabilidade | Exemplos |
| --- | --- | --- |
| `domain` | Tipos e regras sem tecnologia | `Product`, `Availability`, `Order`, preço promocional e PIX, horário da loja, guarda de valores |
| `application` | Casos de uso, tools, orquestração e portas | `AnswerMessage`, `ToolDispatcher`, `SearchProducts`, `SearchPolicies`, `LookupOrder`, `RequestHandoff`, `LLMClient`, `Clock`, repositórios |
| `infrastructure` | Adaptadores | leitura CSV/PDF, repositórios em memória, índice de políticas, cliente LLM compatível com a API da OpenAI, log |
| `presentation` | Entrada e saída | CLI; FastAPI e página web na Wave 5 |

Importações no sentido inverso são proibidas e verificadas por teste
(`import-linter`).

## Fluxo de uma mensagem

1. A CLI recebe a mensagem e valida o tamanho.
2. A aplicação monta o contexto de servidor: cliente de demonstração (só o
   primeiro nome vai ao modelo), data/hora de referência, loja aberta ou próximo
   horário e histórico recente.
3. O LLM recebe o system prompt, o histórico e somente as quatro tools.
4. O dispatcher valida nome e argumentos e executa o handler registrado, até 5
   chamadas e 4 rodadas.
5. As tools consultam os read models em memória ou o índice de políticas e
   devolvem campos mínimos com `source_ref`.
6. O modelo redige a resposta.
7. Guardas de saída: valores em R$, rastreios e datas precisam ter origem (uma
   reescrita, depois resposta segura); encaminhamento declarado precisa ter sido
   registrado (uma nova rodada com tools, depois resposta segura).
8. O servidor monta `reply`, `sources` e `handoffRequired` e a CLI os apresenta.

## Abordagem do agente

**Um único modelo com function calling e loop limitado.** Não há classificador
antes do modelo: a escolha da tool já é o roteamento, e as decisões de segurança
ficam em regras determinísticas ao redor dele. Isso troca a triagem
`low`/`medium`/`high` da versão 1, que duplicava o function calling e não dizia
como classificaria o texto.

Tools: `search_products`, `search_policy`, `lookup_order`, `request_handoff`
(ver `contracts/agent-tools.md`).

## Dados e recuperação

- Dados tabulares: leitura única no startup, aplicação das correções de
  `data/curated/` sem editar os originais, validação e read models tipados em
  memória, atrás de portas. SQLite foi descartado nesta versão: são 65 produtos e
  20 pedidos, e a porta permite trocar depois.
- Manual: extraído do PDF uma vez e dividido pelas seções numeradas. Busca
  lexical (BM25) com normalização para português (minúsculas, sem acento,
  radicalização simples e mapa curto de sinônimos), coberta por testes de
  recuperação. Sem embeddings nem banco vetorial.
- Preço, estoque, promoção e pedido nunca vêm do índice.

## Provedor de LLM

- Porta `LLMClient` e um adaptador para API compatível com a da OpenAI,
  configurado por `LLM_BASE_URL`, `LLM_MODEL` e `LLM_API_KEY`. Assim o avaliador
  usa a própria chave, e trocar de provedor é decisão explícita de configuração.
- Padrão proposto: `gemini-3.5-flash-lite`; alternativa manual:
  `openai/gpt-oss-120b` no Groq. O tool calling pelos endpoints compatíveis foi
  verificado em amostra (`docs/ai/002-model-spike.md`); cotas gratuitas não foram
  medidas.
- Timeout e erro transitório permitem uma nova tentativa; `429` não é repetido
  automaticamente; nunca há fallback para outro provedor.

## Extra: API, UI e hospedagem (Wave 5)

- FastAPI reutilizando o mesmo caso de uso; página de chat servida pelo mesmo
  processo; deploy único no Render com `GET /healthz`.
- Histórico em memória com TTL de 30 minutos; nada é persistido.
- Rate limit por IP real atrás do proxy; uma instância.

## Alternativas não adotadas

| Alternativa | Motivo |
| --- | --- |
| Framework de agentes | Quatro tools e um loop limitado são claros em código próprio |
| SQL gerado pelo modelo | Maior superfície de risco; filtros tipados bastam |
| Classificador antes do LLM | Duplica o function calling e adiciona falha |
| Manual inteiro no prompt | Viável pelo tamanho, mas perde citação por seção e o sinal de conflito |
| Embeddings ou vector DB | Manual de 8 páginas |
| SQLite | Sem ganho para o volume atual |
| Servidor MCP externo | O dispatcher interno demonstra tools sem outro serviço |
| Fallback entre provedores | Muda política de dados e limites sem decisão visível |

## Critérios de revisão arquitetural

- Domínio e casos de uso importam sem SDK de LLM, pypdf ou FastAPI.
- Todas as tools têm implementação determinística testável sem rede.
- O dispatcher rejeita nome fora da allowlist e argumento inválido.
- O índice é construído uma vez e preserva seção, página e versão.
- Relógio, cliente de demonstração, provedor e filesystem são injetados na
  composição.
