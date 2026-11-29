# Empório da Música — assistente de atendimento

> **Estado em 29/11/2026:** especificação revisada (SPEC-001 v2), aguardando
> aprovação. O agente ainda não foi implementado; os comandos de execução serão
> incluídos junto do código.

## Objetivo

Protótipo em Python de um assistente de mensagens de texto para a loja fictícia
Empório da Música: responde sobre instrumentos, pedidos e políticas, consulta a
fonte certa, não inventa preços ou prazos e encaminha o que não consegue resolver
com segurança.

## Estado

- [x] Case e arquivos de entrada analisados.
- [x] Spec, contratos, arquitetura e plano revisados (v2).
- [ ] Aprovação da SPEC-001.
- [x] Modelo proposto após [teste de tool calling](docs/ai/002-model-spike.md).
- [ ] Implementação e testes.
- [ ] Avaliação com modelo real e 3 a 5 conversas de exemplo.
- [ ] Extra: API, UI e deploy no Render.

## Decisões propostas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| Interface | CLI primeiro; API e UI como extra | O case avalia o agente; a CLI entrega isso cedo |
| Abordagem | Um modelo com function calling e loop limitado | Quatro tools não pedem framework nem classificador prévio |
| Tools | `search_products`, `search_policy`, `lookup_order`, `request_handoff` | Separa dados, política, pedido e encaminhamento |
| Dados | Bronze/Silver/Gold em memória | 65 produtos e 20 pedidos não pedem banco |
| Recuperação | Manual por seção, BM25 com tratamento de português | Citação por seção e detecção de conflito |
| Confiabilidade | Fontes, encaminhamento e guarda de valores no servidor | O que não pode falhar não depende do prompt |
| Provedor | API compatível com a da OpenAI, configurada por ambiente | Avaliador usa a própria chave e pode trocar de provedor |
| Modelo | `gemini-3.5-flash-lite`; alternativa manual `openai/gpt-oss-120b` (Groq) | Passaram nos 5 cenários do teste curto, com plano gratuito |
| Arquitetura | Clean Architecture pequena | Regras testáveis sem rede nem modelo |
| Processo | SDD + AI-DLC | Comportamento, contrato e evidência antes de concluir |

Detalhes em [arquitetura](docs/architecture.md), [dados](docs/data-medallion.md),
[prompt](docs/prompt-strategy.md), [avaliação](docs/evaluation.md) e
[contratos](docs/contracts/agent-tools.md).

## Premissas

1. Os dados são fictícios e formam um snapshot, não um sistema ao vivo.
2. O cliente de demonstração substitui a identificação real e é escolhido por quem
   inicia a aplicação, nunca pela conversa.
3. Cálculos por data usam a data de referência (fuso `America/Campo_Grande`),
   configurável para demonstrações.
4. Feriados não são considerados no horário de funcionamento.
5. Produto `coming_soon` é tratado como "em breve, ainda não à venda".
6. O assistente se chama "Clave"; o manual não define nome.
7. O prazo de entrega é interpretado como 01/12/2026, 23:59, horário de Brasília.

## Limitações conhecidas dos dados

- Não há data real de entrega nem canal de compra: o assistente não conclui se uma
  devolução é elegível.
- O manual tem redações conflitantes (parcelamento, defeito e garantia,
  telefones e e-mail); o assistente apresenta as duas e encaminha.
- O catálogo é menor que o descrito no manual e não tem sopro nem cordas
  orquestrais.

A lista completa está em [achados de qualidade](docs/data-medallion.md). Limites
da implementação e próximos passos serão registrados ao final.

## Documentação

- Brief: [docs/00-brief.md](docs/00-brief.md)
- Spec, plano e tasks: [specs/001-customer-assistant](specs/001-customer-assistant/spec.md)
- Rastreabilidade: [docs/requirements-traceability.md](docs/requirements-traceability.md)
- Processo: [docs/sdd-ai-dlc.md](docs/sdd-ai-dlc.md)

## Uso de assistentes de código

| Etapa | Ferramenta | Como foi usada |
| --- | --- | --- |
| Descoberta e spec v1 | GPT-6 Luna e exploração somente leitura com @espiona | Ler o case e os dados e propor documentos ([registro](docs/ai/000-spec-discovery.md)) |
| Revisão e spec v2 | Claude Code (Claude Sonnet 5.5) | Confrontar docs com o case, o manual e os CSVs; apontar falhas; aplicar os ajustes aprovados ([registro](docs/ai/001-review.md)) |
| Escolha do modelo | Claude Code (Claude Sonnet 5.5) | Escrever e rodar um teste descartável de tool calling e ler as respostas ([registro](docs/ai/002-model-spike.md)) |

As decisões de escopo e a aprovação dos ajustes são humanas. Cada registro informa
o que foi verificado, corrigido ou rejeitado. Nenhum código de aplicação foi
gerado até aqui.
