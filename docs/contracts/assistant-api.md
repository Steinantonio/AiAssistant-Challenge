# Contrato HTTP do assistente

**Extra (Wave 5):** a API só é implementada depois dos entregáveis obrigatórios.
A interface principal é a CLI (AC-001-21).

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
- O cliente não envia identidade. O cliente de demonstração vem da configuração do
  servidor.
- O corpo **não** aceita `customerId`, `userId`, e-mail, telefone ou qualquer
  prova de identidade.
- A resposta traz texto, referências de fonte e `handoffRequired`, montados como
  em `agent-tools.md`.
- Limite de 10 mensagens por minuto por IP, assumindo uma instância. Atrás de
  proxy, o IP vem do cabeçalho encaminhado **somente** quando a requisição chega
  de um proxy confiável.
- Payload inválido responde `400` no formato de erro do contrato. O padrão `422`
  do FastAPI deve ser sobrescrito.
- Erros usam `{code, message}`, sem stack trace, prompt, chave ou dado interno.

## Códigos de resposta

| Código | Uso |
| --- | --- |
| `200` | Resposta gerada, inclusive recusa ou encaminhamento |
| `400` | Mensagem vazia, tamanho inválido ou payload malformado |
| `429` | Limite de uso do protótipo atingido |
| `503` | LLM ou fonte essencial indisponível; não inventar resposta |

Não há cadastro nem autenticação: o demo usa somente dados fictícios.
