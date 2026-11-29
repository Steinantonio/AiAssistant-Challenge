# Plano de trabalho — AiAssistant-Challenge

## Objetivo

Transformar o enunciado da Artefact em uma especificação implementável, com
contratos explícitos, Clean Architecture pragmática, camadas Medallion para os
dados, UI leve e implantação planejada no Render. O repositório Git local foi
inicializado; esta etapa cobre análise e documentação, não implementa o agente
nem publica o repositório.

## Decisões e premissas atuais

- Python é a linguagem principal, conforme o requisito obrigatório do case.
- “Medallion” significa Bronze/Silver/Gold. Isso organiza dados; não substitui
  contratos de API e de ferramentas.
- O operador confirmou que todos os dados e cenários são sintéticos. O modo demo
  pode usar um contexto de cliente de demonstração criado no servidor; não haverá
  coleta nem alegação de identidade real.
- A proposta é uma aplicação única com Clean Architecture, SQLite local/read
  models e um registro interno de tools allowlisted (“pseudo-MCP”), sem protocolo
  MCP externo nem SQL/código gerado pelo LLM.
- Consultas de catálogo/pedido são estruturadas e determinísticas. Um índice RAG
  local pré-processado cobre políticas e texto descritivo; as fontes brutas não
  são reabertas/reindexadas a cada mensagem. Preço, estoque e status não vêm de
  similaridade semântica.
- Triagem de risco é operacional: escolhe resposta direta, tool apropriada ou
  encaminhamento. Não calcula risco financeiro nem pontua clientes.
- UI simples, histórico efêmero e limite de 10 mensagens/minuto/IP foram
  aprovados pelo operador.
- Render é o alvo. Provedor/modelo do desafio e suporte real a tool calling
  ainda não foram escolhidos/testados. Sem fallback automático.
- Os conflitos do manual serão apresentados com suas seções e encaminhados sem
  inventar interpretação: mínimos de parcelamento (§3/§3.1) e distinção entre
  troca por defeito (§4.2) e garantia legal declarada (§8.1).

## Estado atual

- Repositório Git local inicializado na branch `main`; ainda sem commits nem
  remoto.
- Entradas: PDF do desafio, cinco CSVs operacionais, `categories.csv` e manual
  de políticas em PDF.
- Brief, constituição, SDD/AI-DLC, arquitetura, contratos, spec, plano, tasks,
  rastreabilidade, `.env.example` e instruções de agente documentados.
- O dataset é um snapshot, não uma integração operacional em tempo real.
- O manual apresenta contatos diferentes para telefone/WhatsApp, redação
  divergente para mínimos de parcelas e ausência de datas de vigência em
  promoções. A regra de 30 dias para troca por defeito (§4.2) não deve ser
  confundida com a garantia legal de 90 dias (§8.1); a relação entre elas não é
  esclarecida pelo próprio manual.
- Referências de padrões em projetos próprios anteriores: provider por ambiente,
  direção de dependências, contratos testáveis, health check e cadeia SDD com
  critérios Given/When/Then, plano, tarefas e evidências.

## Plano executado e próximos passos

Os artefatos documentais foram reconciliados com o escopo sintético, as tools/RAG
e as decisões confirmadas. SPEC-001 continua em `draft` para revisão/aprovação
explícita do operador; nada foi implementado.

1. Brief, premissas, restrições e rastreabilidade do case — concluído.
2. Constituição SDD/AI-DLS, arquitetura proposta e modelo Medallion — concluído.
3. Contratos HTTP/tools e critérios de segurança/privacidade — concluído e
   validado estruturalmente.
4. Spec, plan e tasks em waves ordenadas — concluídos como proposta; spec segue
   draft.
5. README, decisões e limitações — concluído.
6. Consistência entre enunciado, dados, contratos, waves e entregáveis — concluída.
7. Próximo passo: revisão do operador. Não publicar o repositório, não fazer
   deploy e não iniciar código sem aprovação da spec.

### Estado atual

- Repo local na branch `main`, sem commits e sem remoto; arquivos ainda não
  rastreados no Git.
- O agente, a API, a UI e o índice RAG ainda não foram implementados; nenhum
  teste de aplicação, chamada real a LLM ou deploy foi executado.
- `openapi.yaml`: Redocly CLI lint passou sem erros; ficaram dois avisos de
  convenção (metadado de licença não definido e ausência de resposta 4xx no
  health check). Os schemas de tools compilaram com Ajv 2020-12; oito exemplos
  válidos e oito inválidos foram verificados, incluindo rejeição de data inválida.
- Decisões de escopo (dados sintéticos, UI, histórico e rate limit) foram
  registradas; a seleção e avaliação do modelo continuam pendentes.
- Próximo passo: revisão/aprovação explícita do operador. Manter SPEC-001 como
  `draft`; selecionar e avaliar o modelo antes da Wave 3.

## Estrutura documental entregue

- `README.md`
- `docs/00-brief.md`
- `docs/architecture.md`
- `docs/data-medallion.md`
- `docs/contracts/assistant-api.md`
- `docs/contracts/agent-tools.md`
- `docs/contracts/agent-tools.schema.json`
- `docs/requirements-traceability.md`
- `docs/sdd-ai-dlc.md`
- `specs/README.md`
- `specs/constitution.md`
- `specs/001-customer-assistant/{spec,plan,tasks}.md`

## Bloqueios e decisões em aberto

- Modelo/provedor final e chamada real de tool calling precisam ser escolhidos e
  avaliados antes da Wave 3/deploy.
- A publicação do GitHub fica a cargo do operador e fora desta etapa; não criar
  remoto nem publicar sem pedido explícito.
