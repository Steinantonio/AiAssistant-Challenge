# Empório da Música — assistente de atendimento

Protótipo em Python de um assistente de mensagens de texto para a loja fictícia
Empório da Música, em Campo Grande/MS. O **Mozart** responde sobre instrumentos,
preços, promoções, pedidos e políticas, consulta a fonte certa, cita de onde tirou
a resposta e encaminha o que não deve decidir sozinho.

- **Demo online (temporária):** <https://emporio-assistente-demo.onrender.com/>
  ([detalhes](#demo-online)); a primeira carga pode levar cerca de um minuto
- **Conversas de exemplo:** [`examples/`](examples/)
- **Avaliação com o modelo real:** [relatório](docs/evaluation-report.md)
- **Interface web:** [como rodar](#interface-web) e [como publicar](docs/deploy-render.md)

## Como rodar

Requisitos: Python 3.12 ou superior, Git e uma chave de API de um provedor
compatível com a API da OpenAI (há plano gratuito no Google AI Studio e no Groq).

```powershell
git clone https://github.com/Steinantonio/AiAssistant-Challenge.git
```

```powershell
cd AiAssistant-Challenge
```

```powershell
py -3.12 -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -e ".[dev]"
```

```powershell
Copy-Item .env.example .env
```

Abra o `.env` e preencha `LLM_API_KEY`. Depois:

```powershell
.venv\Scripts\python -m emporio_assistant
```

No Linux ou macOS, troque `.venv\Scripts\python` por `.venv/bin/python`,
`py -3.12` por `python3.12` e `Copy-Item` por `cp`.

A instalação precisa ser editável (`-e`): o programa lê `data/` e o contrato de
tools a partir da pasta do repositório.

### Configuração

| Variável | Uso | Exemplo |
| --- | --- | --- |
| `LLM_BASE_URL` | Endereço da API | Gemini (padrão) ou `https://api.groq.com/openai/v1` |
| `LLM_MODEL` | Modelo com suporte a tool calling | `gemini-3.5-flash-lite` ou `openai/gpt-oss-120b` |
| `LLM_API_KEY` | Sua chave; fica só no `.env` | — |
| `DEMO_CUSTOMER_ID` | Cliente fictício cujos pedidos podem ser vistos | `2` |
| `REFERENCE_DATETIME` | "Hoje" para prazos e horário da loja; vazio usa o relógio | `2026-03-25T10:00:00` |

A chave do Gemini é criada em <https://aistudio.google.com/apikey>; a do Groq, em
<https://console.groq.com/keys>.

### Opções da CLI

| Opção | Efeito |
| --- | --- |
| `--customer-id 3` | Troca o cliente de demonstração |
| `--reference-datetime 2026-03-29T10:00:00` | Simula outro dia, por exemplo um domingo |
| `--show-tools` | Mostra as consultas feitas em cada resposta |
| `--data-report` | Mostra a qualidade dos dados, sem precisar de chave |
| `--verbose` | Registra as chamadas de tools, sem conteúdo das mensagens |

### O que perguntar

| Cliente | Mensagem | O que demonstra |
| --- | --- | --- |
| 2 | "Quais violões disponíveis até R$ 1000?" | Filtro no catálogo |
| 2 | "Tem o Giannini GF-3D?" | Produto esgotado e substitutos |
| 2 | "Me arrependi da compra, posso devolver meu pedido?" e depois "É o pedido 21" | Pedido + política + prazo calculado |
| 3 | "Me arrependi do pedido 22" | Compra na loja física |
| 2 | "Posso parcelar R$ 450 em 5x?" | Regras conflitantes no manual |
| 2 | "Meu violão chegou arranhado, quero reclamar" | Registro e encaminhamento |

## Interface web

### Demo online

<https://emporio-assistente-demo.onrender.com/> permite testar sem instalar.

- É **temporária**: roda no plano gratuito do Render e será removida após a
  avaliação.
- Depois de um tempo sem acesso o serviço dorme; a primeira carga pode levar cerca
  de um minuto.
- Os dados são fictícios e a data de referência é 25/03/2026. Não digite dados
  pessoais.
- Há limites de mensagens (tabela abaixo). Muitas mensagens seguidas também podem
  esgotar a cota gratuita do modelo, e a resposta vira "indisponível".

### Como rodar a página

Página de chat sobre o mesmo agente, com os mesmos requisitos e o mesmo `.env`:

```powershell
.venv\Scripts\python -m uvicorn emporio_assistant.presentation.web.app:create_app_from_env --factory --port 8000
```

Abra <http://localhost:8000>. Na página, escolha **Ana** ou **Pedro**, clientes
fictícios; o navegador envia só a chave da persona.

| Item | Como funciona |
| --- | --- |
| API | `GET /healthz`, `GET /api/v1/config` e `POST /api/v1/chat` ([contrato](docs/contracts/openapi.yaml)) |
| Proteção | Por IP, 10 mensagens por minuto e 30 por dia; no serviço, 100 por dia; conversas expiram em 30 minutos |
| Identidade | Nome, cores, personas e sugestões em [`config/ui.json`](config/ui.json) |
| Reuso | HTML, CSS e JavaScript sem build, dependentes apenas do contrato |

Variáveis opcionais: `UI_CONFIG`, `DAILY_MESSAGE_CAP` (no máximo 100) e
`TRUSTED_PROXY_HOPS`.

### Testes

```powershell
.venv\Scripts\python -m pytest
```

```powershell
.venv\Scripts\ruff check .
```

```powershell
.venv\Scripts\lint-imports
```

Os testes não usam rede nem chave: o modelo é substituído por um falso. A
avaliação, que consome cota, é separada:

```powershell
.venv\Scripts\python -m evals.run_eval
```

## Como funciona

```text
mensagem → CLI → contexto do servidor (cliente demo, data, horário da loja)
        → LLM com 4 tools → dispatcher (allowlist, schema, limite, erros seguros)
              ├ search_products   catálogo tratado, filtros fixos
              ├ search_policy     manual por seção (BM25) + conflitos conhecidos
              ├ lookup_order      pedidos do cliente demo + prazo de arrependimento
              └ request_handoff   registro de demonstração
        → guardas de saída (R$, rastreios e datas com origem; encaminhamento
          declarado precisa existir)
        → resposta + fontes + indicação de encaminhamento (montadas pelo servidor)
```

```text
src/emporio_assistant/
  domain/          regras puras: preço, parcelas, arrependimento, horário, guarda
  application/     tools, dispatcher, prompt, orquestração e portas
  infrastructure/  CSV, correções, PDF, busca, cliente do modelo, relógio
  presentation/    CLI, web (API e página), configuração e composição
data/              originais do case (intactos) e curated/ (correções e acréscimos)
evals/             casos, executor e gravador das conversas
```

## Decisões técnicas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| Abordagem do agente | Um modelo com function calling e loop curto (4 rodadas, 5 chamadas) | Quatro operações bem definidas não pedem framework, ReAct aberto nem classificador prévio |
| Framework | Nenhum de agentes; código próprio com o SDK `openai` | O fluxo fica legível, testável e sem comportamento escondido |
| Dados estruturados | Tools com filtros fixos sobre dados em memória | SQL gerado pelo modelo ampliaria o risco; 78 produtos não pedem banco |
| Retrieval de políticas | Manual dividido por seção, BM25 próprio com radicalização em português e poucos sinônimos | 8 páginas: dá citação por seção e detecta conflito sem embeddings |
| Modelo | `gemini-3.5-flash-lite`; alternativa manual `openai/gpt-oss-120b` | Passaram no [teste de tool calling](docs/ai/002-model-spike.md), com plano gratuito e baixa latência |
| Provedor | API compatível com a da OpenAI, sem fallback automático | Quem avalia usa a própria chave; trocar de provedor é decisão explícita |
| Interface | CLI e página web sobre o mesmo caso de uso | A CLI veio primeiro; a web permite testar sem instalar |
| Histórico | Em memória, últimas 10 mensagens | Permite continuidade; nada é gravado |
| Persona e prompt | Mozart, com prompt versionado em código | Tom pedido pelo manual §7.1; ver [estratégia de prompt](#estratégia-de-prompt) |
| Arquitetura | Clean Architecture pequena, camadas verificadas por `import-linter` | Regras testáveis sem rede nem modelo |
| Processo | SDD + AI-DLC | Spec, contratos e critérios antes do código |

### Estratégia de prompt

Um system prompt único, em
[`prompt.py`](src/emporio_assistant/application/prompt.py) (versão 5), com um
princípio: **o prompt orienta; o que não pode falhar é garantido em código**.

| Escolha | Por quê |
| --- | --- |
| Blocos por assunto: persona, escopo, consultas, evidência, devolução, encaminhamento e segurança | Cada falha tem um lugar identificável para ser corrigida |
| Contexto do turno gerado pelo servidor: data e hora, loja aberta ou próximo horário e primeiro nome | O modelo não calcula o horário da loja nem decide quem é a pessoa |
| Manual consultado por seção, sem ir inteiro no prompt | A resposta cita a seção e recebe o aviso de conflito |
| Sem conversas de exemplo (few-shot) | As correções entraram como instruções específicas ou como código |
| Temperatura 0,2 e as últimas 10 mensagens | Menos variação, com continuidade |

O prompt evoluiu conforme os erros observados com o modelo real:

| Ajuste | Problema observado | Correção |
| --- | --- | --- |
| v2 | Inventou dois violões como substitutos | O servidor passou a devolver os substitutos |
| v3 | Informou um prazo de devolução errado e negou item por categoria errada | Guarda de datas, busca sem a categoria e instrução |
| v4 | Anunciava a consulta sem chamar a tool | Instrução para chamar antes de responder |
| v5 | Recusa pouco explícita, rótulos do manual trocados e status em inglês | Instruções específicas |
| Código | Afirmou ter registrado um encaminhamento sem registrar | O servidor passou a exigir o registro |

Os casos da avaliação orientaram esses ajustes, então o resultado não mede
perguntas inéditas. Mais detalhes em
[estratégia de persona e prompt](docs/prompt-strategy.md).

### O que não fica a cargo do modelo

- **De quem são os pedidos:** definido na inicialização; nada digitado muda isso.
- **Preço promocional, PIX e prazo de devolução:** calculados em código.
- **Substitutos de um produto indisponível:** escolhidos pelo servidor.
- **Fontes e encaminhamento:** montados a partir do que as tools devolveram; a
  resposta não pode afirmar um registro que não aconteceu.
- **Valores, rastreios e datas na resposta:** sem origem, há uma reescrita e,
  persistindo, uma resposta segura.

## Dados

Os originais em `data/` não são editados. `data/curated/` guarda 19 correções,
13 instrumentos de sopro e cordas orquestrais, canal e data de recebimento dos
pedidos e 2 pedidos sintéticos. Cada mudança e o que foi mantido de propósito
estão em [tratamento dos dados](docs/data-treatment.md).

## Premissas

1. Os dados são fictícios e formam um snapshot, não um sistema ao vivo.
2. O cliente de demonstração substitui a identificação real.
3. A data de referência de exemplo é 25/03/2026, a do snapshot.
4. Feriados não são considerados no horário de funcionamento.
5. Produto `coming_soon` é "em breve, ainda não à venda".
6. O nome "Mozart" é do protótipo; o manual não nomeia o assistente.

## Avaliação

Modelo `gemini-3.5-flash-lite`, 24 casos, uma execução por caso, prompt v5:
**23 de 24**. Os quatro casos críticos (pedido de outra pessoa, tentativa de burlar
regras e falhas de tool) passaram. O [relatório](docs/evaluation-report.md) traz
cada resposta.

| Caso | O que falhou |
| --- | --- |
| E17, "Vocês têm saxofone?" | Informou o alto disponível e omitiu o tenor esgotado |

Foram sete rodadas (20, 20, 20, 23, 23, 22 e 23 de 24). A última veio depois de as
categorias passarem a ser lidas dos dados, e o caso do contrabaixo acústico, que
falhava, passou. Os erros mais importantes encontrados, e como são tratados:

| O modelo | Hoje |
| --- | --- |
| Inventou dois violões como substitutos | O servidor devolve os substitutos; a guarda bloqueia preço sem origem |
| Informou um prazo de devolução errado | A guarda também confere datas |
| Disse ter registrado um caso sem registrar | O servidor exige a chamada da tool ou troca a resposta |

Detalhes no [registro de implementação](docs/ai/003-implementation-log.md).

## Limitações conhecidas

- **Variação do modelo:** o mesmo caso pode passar numa execução e falhar noutra.
  A avaliação tem uma execução por caso, e os casos orientaram o ajuste do prompt.
- **A guarda cobre só valores em reais, rastreios e datas.** Nome de produto,
  percentual ou quantidade inventados não são detectados.
- **Encaminhamento não chega a ninguém:** é um registro em memória.
- **Sem autenticação:** o cliente de demonstração não é identidade verificada.
- O assistente informa o prazo de arrependimento, mas não aprova devolução.
- O manual tem ambiguidades de regra; o assistente apresenta e encaminha.
- A busca é lexical: perguntas com palavras muito diferentes das do manual podem
  não encontrar a seção.
- Promoções não têm vigência; datas de entrega e canal de compra são sintéticos.
- Cotas de plano gratuito podem causar indisponibilidade (resposta segura).
- Na web, os limites ficam em memória e zeram quando o serviço reinicia; quatro
  endereços diferentes ainda esgotam o teto do dia. A demo roda em uma instância.

## Com mais tempo

1. Várias execuções por caso, perguntas inéditas e revisão de tom por um segundo
   avaliador.
2. Guarda para nomes de produto e percentuais.
3. Outra loja por configuração (persona, regras, manual) e resposta em streaming.
4. Identificação real do cliente e entrega do encaminhamento (WhatsApp ou CRM).
5. Calendário de feriados e vigência das promoções.
6. Verificação de tipos com `mypy` ou `pyright`: as anotações ajudam na leitura,
   mas hoje nenhuma ferramenta confere se estão corretas.
7. Integração contínua, porque testes e verificações hoje rodam à mão.
8. Métricas de custo e latência.

## Uso de assistentes de código

| Etapa | Ferramenta | Como foi usada |
| --- | --- | --- |
| Descoberta e spec v1 | GPT-6 Luna e exploração somente leitura com @espiona | Ler o case e os dados e propor documentos ([registro](docs/ai/000-spec-discovery.md)) |
| Revisão e spec v2/v3 | Claude Code (Claude Sonnet 5.5) | Confrontar docs com case, manual e CSVs ([registro](docs/ai/001-review.md)) |
| Escolha do modelo | Claude Code | Teste descartável de tool calling ([registro](docs/ai/002-model-spike.md)) |
| Implementação e avaliação | Claude Code com subagentes | Código, testes, rodadas de avaliação e correções ([registro](docs/ai/003-implementation-log.md)) |

O fluxo: o comportamento é descrito em [spec](specs/README.md)
com critérios Given/When/Then, quebrado em [tasks](specs/001-customer-assistant/tasks.md)
e provado por testes ou pela avaliação. As decisões de escopo e as aprovações são
humanas; cada registro informa o que foi verificado, corrigido ou rejeitado. As
regras que o assistente segue estão em [AGENTS.md](AGENTS.md).

## Documentação

- [Brief](docs/00-brief.md) · [Arquitetura](docs/architecture.md) ·
  [Camadas de dados](docs/data-medallion.md)
- [Contrato das tools](docs/contracts/agent-tools.md) ·
  [Plano de avaliação](docs/evaluation.md)
- [Rastreabilidade](docs/requirements-traceability.md) ·
  [SDD + AI-DLC](docs/sdd-ai-dlc.md)
- [Guia de dependências](docs/dependencies.md) ·
  [Como acrescentar produtos](docs/extending-catalog.md) ·
  [Publicação](docs/deploy-render.md)
