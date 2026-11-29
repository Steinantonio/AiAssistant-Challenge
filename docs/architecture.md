# Arquitetura proposta

**Estado:** proposta para a SPEC-001; ainda não aprovada.

## Princípios

- Clean Architecture pequena, visível e testável, sem criar projetos/pacotes
  artificiais para cada pasta.
- Dependências apontam para dentro: domínio não conhece framework, provedor,
  arquivos nem HTTP.
- Contratos e esquemas de tools definem a interface antes da implementação.
- Dados operacionais são consultados deterministicamente; o LLM interpreta a
  intenção e redige a resposta, não é a fonte de verdade.
- Uma implantação monolítica é suficiente para o protótipo.

## Limites de dependência

```text
UI / FastAPI (composition root)
        ├──> Application ───> Domain
        └──> Infrastructure ─> Application ports
                              └> Domain
```

| Camada | Responsabilidade | Exemplos |
| --- | --- | --- |
| `domain` | Tipos, regras e resultados independentes de tecnologia | `Product`, `OrderStatus`, `Money`, erros de validação |
| `application` | Casos de uso, triagem, tool registry e portas | `AnswerCustomer`, `TriageRequest`, `SearchProducts`, `SearchPolicies`, `LookupOrder`, `LLMClient`, repositórios |
| `infrastructure` | Adaptadores concretos | ingestão CSV/PDF, SQLite, índice de retrieval local, provedor LLM, armazenamento temporário |
| `presentation` | Limite HTTP e UI | FastAPI, templates HTML/CSS/JS, health check |

Importações no sentido inverso são proibidas. Um teste de arquitetura deve
verificar essa regra depois de escolhida a ferramenta de lint/import graph.

## Fluxo de uma mensagem

1. Validar comprimento, formato e rate limit no limite HTTP.
2. Resolver conversa efêmera; o servidor injeta um `DemoCustomerContext` fixo,
   ligado a um único cliente sintético.
3. A triagem operacional classifica a solicitação e propõe resposta direta,
   consulta tabular, busca RAG, esclarecimento, recusa ou encaminhamento.
4. A aplicação passa ao LLM somente o catálogo fechado de tools; o dispatcher
   valida nome e argumentos antes de executar handler registrado.
5. Tools consultam Gold/SQLite por filtros fixos ou recuperam do índice local
   trechos de texto já pré-processados; nunca recebem SQL/código do modelo.
6. Cada resultado retorna campos mínimos e referências rastreáveis.
7. O LLM redige apenas a partir das evidências; políticas ambíguas ou dados
   insuficientes acionam resposta conservadora/handoff.
8. A API devolve texto, referências e indicação de encaminhamento; a classe de
   triagem fica interna e não pontua nem perfila a pessoa.

## Abordagem do agente

Recomendação: **orquestração limitada com function/tool calling** em vez de
agente SQL aberto ou loop ReAct sem limite. “Pseudo-MCP” significa somente um
registry/dispatcher local provider-neutral com schemas JSON e handlers
allowlisted; não é protocolo MCP nem servidor separado. Tools planejadas:

- catálogo determinístico para produto, preço, categoria, estoque e promoções;
- recuperação RAG de trechos do manual com página/versão de origem;
- informação fixa da loja com referências;
- lookup determinístico de pedido sintético, limitado ao contexto criado no
  servidor e com verificação de propriedade.

O LLM pode pedir somente tools autorizadas, com argumentos validados e limite de
iterações. Respostas sem resultado suficiente levam a pergunta de esclarecimento
ou encaminhamento humano. Não usar um segundo modelo revisor no MVP: aumenta
latência, quota e compartilhamento de dados sem requisito demonstrado.

### Triagem operacional

Uma política da aplicação usa três classes internas: `low` para resposta
fundamentada sem consulta adicional, `medium` quando é necessário consultar uma
tool, e `high` para falta/conflito de evidência, pedido não autorizado ou assunto
fora do escopo. `high` não significa que o cliente é arriscado: seleciona
esclarecimento, recusa segura ou handoff. A autorização do `lookup_order` é
sempre imposta pelo servidor e não pode ser relaxada pelo LLM.

### Dados estruturados e RAG

- SQLite/read models servem consultas exatas em produtos, promoções e pedidos.
  SQL é código fixo do repositório, nunca produzido pelo modelo.
- O índice RAG local é construído uma vez por versão dos dados/processo, com
  política e texto descritivo, metadados de seção/página e referência de origem.
  Cada pergunta ainda executa retrieval sobre o índice; não reabre nem reextrai
  os arquivos brutos a cada mensagem.
- Iniciar com retrieval lexical local e medir recall/citações antes de introduzir
  embeddings ou serviço vetorial. RAG não é fonte para preço, estoque, promoção
  nem status de pedido.

## UI e hospedagem

- Uma página de chat leve e responsiva, servida pela mesma aplicação FastAPI;
  evitar SPA/build separado salvo decisão posterior.
- A UI explica que cenário, cliente e pedido são sintéticos; não oferece
  autenticação real nem pede dados pessoais.
- API e UI em mesma origem no Render; CORS não é necessário no primeiro corte.
- Serviço único com `GET /healthz`; segredos configurados no painel/ambiente do
  Render, não em `render.yaml` versionado.
- Sem filesystem local como persistência durável. Render pode reiniciar ou
  suspender instâncias; qualquer histórico em memória se perde.
- A spec presume que o demo é single-instance. Escala/persistência durável exige
  nova decisão e contrato.

## Falhas e limites do provedor

- Timeout, indisponibilidade ou 429 devem resultar em mensagem segura de
  indisponibilidade, sem resposta inventada.
- Uma tentativa limitada pode ser usada em erro transitório; não repetir
  automaticamente rate limit e não alternar de provedor sem configuração
  explícita.
- `LLM_API_KEY` existe apenas no ambiente de execução. Não enviar PII
  desnecessária ao LLM.
- A escolha de Gemini depende de confirmar suporte a function calling, cotas
  atuais, condições de uso e comportamento do modelo escolhido.

## Alternativas não recomendadas

| Alternativa | Motivo |
| --- | --- |
| SQL gerado pelo agente | Maior superfície de risco; queries tipadas e estáticas bastam |
| Servidor MCP externo | O catálogo/dispatcher interno demonstra tools sem transporte ou serviço extra |
| Vector DB hospedado | Manual curto e dataset estático; primeiro avaliar índice lexical local e citações |
| Microserviços | Não pedido; adiciona rede, deploy e falhas distribuídas |
| SPA separada | UI é simples e poderia duplicar configuração/deploy |
| Fallback automático entre provedores | Muda política de dados e limites sem decisão visível |

## Critérios de revisão arquitetural

- Domínio e casos de uso importam sem FastAPI ou SDK Gemini.
- Todas as tools são portas/use cases e possuem implementação determinística.
- Registry rejeita tool fora da allowlist e valida os argumentos no servidor.
- Índice RAG é reutilizado entre mensagens e preserva fonte/seção/página.
- O limite HTTP valida entrada e não contém regra comercial.
- Provedor e filesystem são injetados na composição da aplicação.
- Contrato em `docs/contracts/openapi.yaml` continua sendo fonte de verdade.
