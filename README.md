# Empório da Música — Assistente de atendimento

> **Estado:** especificação e plano de implementação. O agente, a API, a UI e o
> deploy ainda não foram implementados; os comandos de execução serão
> preenchidos após a aprovação da spec.

## Objetivo

Prototipar um assistente em Python que ajude a equipe da Empório da Música a
responder dúvidas sobre instrumentos, pedidos e políticas da loja. O agente deve
consultar fontes apropriadas, responder em português brasileiro, não inventar
preços ou prazos e encaminhar situações que não consegue resolver com segurança.

## Estado dos artefatos

- [x] Case e arquivos de entrada inventariados.
- [x] Spec, contratos, arquitetura e waves propostos.
- [ ] Aprovação explícita da SPEC-001 e dos contratos.
- [ ] Implementação e testes.
- [ ] Publicação do repositório GitHub (a cargo do operador, fora desta etapa).
- [ ] Deploy no Render e evidência de funcionamento.

## Decisões propostas

| Tema | Proposta |
| --- | --- |
| Linguagem e servidor | Python + FastAPI, em um único serviço |
| Arquitetura | Clean Architecture pragmática, com portas/adaptadores e dependências verificáveis |
| Dados | Bronze/Silver/Gold; SQLite local/read models para tabelas sintéticas |
| Retrieval | Índice RAG local reutilizável para manual/texto; consultas tabulares para fatos operacionais |
| Tools | Registry/dispatcher interno allowlisted (“pseudo-MCP”); sem servidor MCP ou SQL gerado pelo modelo |
| Triagem | Risco operacional para escolher resposta, tool ou handoff; nunca score de cliente |
| UI | Página leve de chat, responsiva e servida pelo mesmo processo |
| Provedor candidato | Gemini; o modelo do desafio e o suporte real a tools ainda precisam ser escolhidos/testados |
| Persistência | Não durável; histórico efêmero aprovado (TTL planejado de 30 min) |
| Pedido demo | Contexto sintético fixo criado no servidor; demonstração limitada, sem identidade real |
| Hospedagem | Render, com health check e segredo de API configurado fora do Git |

As propostas detalhadas e seus limites estão em `docs/architecture.md`,
`docs/data-medallion.md` e `docs/contracts/`.

## Dados e honestidade do protótipo

O operador confirmou que todos os dados e cenários usados no protótipo são
sintéticos. Os arquivos fornecidos são fixtures estáticas: uma consulta ao
dataset é uma consulta ao snapshot, não uma integração em tempo real com
estoque, pedidos ou transportadoras. A UI e as respostas precisam deixar isso
claro. O contexto de cliente demo é injetado no servidor e não representa
autenticação real.

O manual (versão 2.1, junho de 2025) tem diferenças que exigem resposta
conservadora: §3 e §3.1 apresentam mínimos de parcela distintos; §4.2 descreve
procedimento de troca por defeito em 30 dias, enquanto §8.1 declara garantia
legal de 90 dias. A documentação distingue os assuntos e não faz interpretação
jurídica. Números de telefone/WhatsApp aparecem com rótulos diferentes em §1.2
e §7 e devem ser apresentados com suas fontes, sem escolher um como “correto”.

## Como a abordagem complementa o case

O enunciado pede que o agente saiba quando consultar dados e quando consultar
políticas; a proposta explicita isso com tools allowlisted e triagem de rota.
Medallion organiza ingestão/qualidade das tabelas, e o índice RAG pré-processado
evita reextrair as fontes a cada mensagem. Consultas exatas continuam usando
tabelas/read models; o retrieval é para texto e políticas. “Pseudo-MCP” é um
registry interno, não uma exigência do enunciado nem um servidor MCP real.

## Contratos e desenvolvimento

- API HTTP: `docs/contracts/openapi.yaml` (fonte de verdade proposta).
- Ferramentas do agente: `docs/contracts/agent-tools.md` e
  `docs/contracts/agent-tools.schema.json`.
- Requisitos e rastreabilidade: `docs/00-brief.md` e
  `docs/requirements-traceability.md`.
- SDD + AI-DLC: `docs/sdd-ai-dlc.md` e `specs/README.md`.
- Spec, plano, tarefas e questões abertas: `specs/001-customer-assistant/`.
- Registro desta etapa de apoio por IA: `docs/ai/000-spec-discovery.md`.

Nenhuma implementação deve começar enquanto a spec estiver em `draft`. A
configuração de exemplo em `.env.example` não torna o app executável: o adaptador
LLM ainda precisa ser implementado e o modelo selecionado precisa ser testado.

## Uso de assistentes de IA

O trabalho de descoberta e documentação foi apoiado por GPT-6 Luna e por
exploração read-only do @espiona. As fontes foram verificadas contra o PDF, os
CSVs e os documentos locais de referência. Nenhum código de aplicação foi
gerado; ver `docs/ai/000-spec-discovery.md`. O uso de IA durante a implementação
deve ser registrado com prompt/resumo, validação, correções e decisões rejeitadas.
