# Contrato HTTP do assistente

O contrato machine-readable é `openapi.yaml`; este documento registra regras
semânticas que não devem ficar implícitas na implementação.

## `GET /healthz`

- Público, sem chamada ao LLM e sem expor credenciais/detalhes internos.
- `200` quando o processo e as fontes essenciais foram carregados.
- `503` se o processo ou uma fonte essencial não estiver disponível.
- O status do provedor LLM não deve derrubar o health check; indisponibilidade
  será reportada ao tentar conversar.

## `POST /api/v1/chat`

- Mensagem em português ou texto livre; tamanho máximo definido no OpenAPI.
- `conversationId` pode ser omitido na primeira mensagem; a resposta devolve um
  identificador opaco. Continuidade será efêmera e não deve ser prometida após
  reinício/deploy.
- O cliente não envia identidade. Em modo demo, o servidor injeta um contexto
  fixo vinculado a um cliente sintético; isso demonstra a tool sem autenticação
  real e nunca deve ser usado com dados reais.
- O corpo **não** aceita `customerId`, `userId`, email, telefone ou dados de
  autenticação declarados pelo cliente como prova de identidade.
- A resposta inclui texto, referências de fonte e indicação de encaminhamento.
- O limite aprovado é 10 mensagens/minuto/IP; o protótipo pressupõe uma instância.
  O rate limit em memória não é garantia distribuída para múltiplas instâncias.
- A classificação de risco/rota é interna; o contrato público não retorna score
  do cliente nem atributos de perfil.
- Erros usam `{code, message}` sem stack trace, prompt, SQL, chave ou dado
  interno.

## Códigos de resposta propostos

| Código | Uso |
| --- | --- |
| `200` | Resposta gerada, inclusive recusa/encaminhamento |
| `400` | Mensagem vazia, tamanho inválido ou payload malformado |
| `429` | Limite de uso do protótipo atingido |
| `503` | LLM/fonte essencial indisponível; não inventar resposta |

O contrato não define cadastro/autenticação, pois o demo usa somente fixtures
sintéticas. O contexto de pedido é construído no servidor e a tool checa
propriedade antes de devolver o snapshot; isso não representa segurança de
produção.
