# SPEC-003 — Interface web e publicação temporária

- **Versão:** 1
- **Status:** implemented — aprovada em 29/11/2026; publicação conferida em
  30/11/2026
- **Substitui:** AC-001-09 da SPEC-001
- **Contratos afetados:** `docs/contracts/openapi.yaml` e `assistant-api.md`

## Problema

O assistente só roda no terminal. Quem avalia precisa instalar o projeto e ter uma
chave. Uma página publicada, por tempo limitado, permite testar sem instalar. A
interface deve ser reaproveitável em outro projeto de chat.

## Dentro do escopo

- API HTTP sobre o mesmo caso de uso da CLI, sem mudar o comportamento do agente.
- Página de chat em HTML, CSS e JavaScript, sem etapa de build.
- Identidade da loja e do assistente vinda de configuração.
- Publicação no plano gratuito do Render, derrubada após a avaliação.

## Fora do escopo

Autenticação, persistência, painel administrativo, várias lojas, resposta em
streaming, WhatsApp, domínio próprio e disponibilidade garantida.

## Decisão que altera regra vigente

A constituição (art. 4) diz que quem inicia a aplicação escolhe o cliente de
demonstração. Para a demo web propõe-se: o servidor define uma **lista fechada de
personas fictícias** (Ana e Pedro); a pessoa visitante escolhe uma ao iniciar a
conversa; o navegador envia só a chave da persona, nunca um ID de cliente; a persona
fica presa à conversa, e trocar cria outra. A CLI não muda.

Aprovar a spec aprova essa exceção. A alternativa é um cliente fixo.

## Critérios de aceite

### AC-003-01 — Conversa pela API [det]
- **Given** o serviço em execução
- **When** chega `POST /api/v1/chat` válido
- **Then** a resposta traz `conversationId`, `reply`, `sources` e `handoffRequired`
  montados como na CLI; o histórico segue o identificador, que é aleatório.

### AC-003-02 — Personas fechadas [det]
- **Given** a lista de personas do servidor
- **When** o corpo traz persona desconhecida, ID de cliente ou outro campo
- **Then** responde `400`; a persona de uma conversa existente não muda e nenhum
  pedido de outra persona é exposto.

### AC-003-03 — Erros do contrato [det]
- **Given** payload inválido, limite atingido ou provedor indisponível
- **When** a requisição é tratada
- **Then** responde `400`, `429` ou `503` no formato `{code, message}`, nunca `422`,
  sem stack trace, prompt, chave ou dado interno. Resposta segura do agente
  continua `200` com `handoffRequired`.

### AC-003-04 — Proteção da cota [det]
- **Given** o serviço público
- **When** um IP passa de 10 mensagens por minuto ou de 30 por dia, ou o serviço
  passa do teto diário de 100 mensagens (a configuração pode reduzir o teto, nunca
  ultrapassar 100)
- **Then** responde `429` sem chamar o modelo; o IP vem do cabeçalho encaminhado
  somente quando o proxy confiável está configurado.

### AC-003-05 — Memória limitada [det]
- **Given** conversas em memória
- **When** passam 30 minutos sem uso ou há mais de 200 conversas
- **Then** as expiradas ou mais antigas são descartadas, e identificador
  desconhecido inicia conversa nova.

### AC-003-06 — Conteúdo seguro na página [det]
- **Given** uma resposta ou mensagem com marcação HTML ou script
- **When** a página a exibe
- **Then** aparece como texto, nada é executado, e a política de segurança de
  conteúdo permite apenas recursos do próprio serviço.

### AC-003-07 — Experiência da página
- **Given** a página em computador e celular
- **When** a pessoa conversa
- **Then** vê persona escolhida, sugestões, estado de carregamento, fontes, aviso de
  encaminhamento e erros compreensíveis; usa só o teclado; e lê o aviso de que é
  demonstração, com dados fictícios, para não digitar dados pessoais.

### AC-003-08 — Interface reutilizável [det]
- **Given** outra configuração de identidade
- **When** o serviço inicia com ela
- **Then** nome, assistente, saudação, sugestões e cores mudam sem editar HTML, CSS
  ou JavaScript; a página usa somente o contrato HTTP.

### AC-003-09 — Publicação
- **Given** o `render.yaml` versionado, sem segredos
- **When** o serviço é criado no Render com as variáveis no painel
- **Then** `GET /healthz` responde `200`, uma conversa real funciona pela URL
  pública e o README informa que a demo é temporária e que a primeira carga pode
  levar cerca de um minuto.

### AC-003-10 — CLI preservada [det]
- **Given** a nova camada web
- **When** a CLI e os testes atuais são executados
- **Then** continuam funcionando sem as variáveis da web.

## Responsabilidades fora do código

| Quem | Ação |
| --- | --- |
| Dono do projeto | Criar chave nova sem faturamento, criar o serviço no Render, informar as variáveis no painel, derrubar o serviço e revogar a chave depois |
| Assistente | Código, testes, `render.yaml`, instruções e verificação no navegador |

## Riscos

| Risco | Mitigação |
| --- | --- |
| Uso do link por terceiros esgota a cota | Limites, teto diário e chave descartável |
| Um visitante consome o teto e bloqueia o avaliador | Limite de 30 por dia por IP; quatro IPs ainda esgotam o dia |
| Proxy mal configurado faz todos parecerem um IP | O serviço inteiro ficaria em 30 por dia: conferir após publicar |
| Contadores em memória zeram quando o serviço reinicia ou dorme | Chave sem faturamento: o pior caso é esgotar a cota |
| Plano gratuito do provedor pode usar o conteúdo enviado | Só dados fictícios e aviso na página |
| Serviço dorme após inatividade | Aviso na página e no README |
| Prazo | Versão `v1-cli` marcada; sem aceite até 01/12 às 12:00, o link não entra na entrega |
| Alteração do repositório após o prazo | Nada é enviado depois do prazo; derrubar o serviço não altera o repositório |

Condições dos planos gratuitos vêm de consulta pública em 29/11/2026 e precisam ser
conferidas nas contas.

## Change log

| Data | Versão | Alteração | Motivo |
| --- | --- | --- | --- |
| 2026-11-29 | 1 | Draft | UI e publicação pedidas para a avaliação |
| 2026-11-29 | 1 | Status `approved`; teto diário de 100 | Decisão na aprovação |
| 2026-11-29 | 1 | Limite de 30 mensagens por dia por IP | Decisão após a revisão de segurança |
| 2026-11-30 | 1 | Status `implemented` | Demo publicada e conferida; ver `docs/ai/003-implementation-log.md` |
