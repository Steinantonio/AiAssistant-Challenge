# Contrato HTTP do assistente

Interface web da SPEC-003, sobre o mesmo caso de uso da CLI.

O contrato machine-readable é `openapi.yaml`; este documento registra regras
semânticas que não devem ficar implícitas na implementação.

## `GET /healthz`

- Público, sem chamada ao LLM e sem expor credenciais ou detalhes internos.
- `200` quando o processo e as fontes essenciais foram carregados.
- `503` se o processo ou uma fonte essencial não estiver disponível.
- O status do provedor LLM não derruba o health check.

## `POST /api/v1/chat`

- Texto livre em português; tamanho máximo definido no OpenAPI.
- `conversationId` pode ser omitido na primeira mensagem; a resposta devolve um
  identificador opaco, aleatório e não sequencial. Continuidade efêmera, com TTL
  de 30 minutos. Identificador desconhecido ou expirado inicia conversa nova.
- O corpo **não** aceita `customerId`, `userId`, e-mail, telefone ou qualquer
  prova de identidade; campo desconhecido é recusado.
- `persona` é a chave de uma persona fictícia configurada no servidor, escolhida ao
  iniciar a conversa; omitida, vale a primeira. Enviar outra persona para uma
  conversa existente responde `400`.
- A resposta traz texto, referências de fonte e `handoffRequired`, montados como
  em `agent-tools.md`.
- Limites de 10 mensagens por minuto e 30 por dia por IP, e teto de 100 por dia
  no serviço,
  contados em memória: reiniciar a instância zera os contadores. Atrás de proxy,
  o IP vem de `X-Forwarded-For`, contando de trás para frente o número de saltos
  configurado em `TRUSTED_PROXY_HOPS`; com `0`, o cabeçalho é ignorado.
- Payload inválido responde `400` no formato de erro do contrato. O padrão `422`
  do FastAPI deve ser sobrescrito.
- Erros usam `{code, message}`, sem stack trace, prompt, chave ou dado interno.

## `GET /api/v1/config`

Identidade da loja, saudação, aviso, personas (chave, nome, dica e sugestões), cores
e tamanho máximo da mensagem. Não expõe ID de cliente nem configuração do modelo.

## Códigos de resposta

| Código | Uso |
| --- | --- |
| `200` | Resposta gerada, inclusive recusa ou encaminhamento |
| `400` | Mensagem vazia, tamanho inválido ou payload malformado |
| `429` | Limite de uso do protótipo atingido |
| `500` | Falha inesperada, sem detalhe interno |
| `503` | LLM ou fonte essencial indisponível; não inventar resposta |

Não há cadastro nem autenticação: o demo usa somente dados fictícios.
