# AI evidence 002 — teste de tool calling e escolha do modelo (29/11/2026)

Task T-001-20. Teste curto e descartável, **não é a avaliação** do agente.

## Método

- Endpoints compatíveis com a API da OpenAI, chamados com a biblioteca padrão do
  Python; chaves lidas de `.env` local, nunca exibidas nem versionadas.
- Schemas de entrada de `agent-tools.schema.json`, sem `$schema`, `anyOf` e
  `additionalProperties`.
- Resultados de tools fixos e fictícios; temperatura 0,2; uma execução por
  cenário.
- Cenários: preço de produto, violões até R$ 1.000, devolução de pedido,
  reclamação e assunto fora da loja.
- Checagem automática da tool chamada, dos argumentos e de um fato no texto,
  seguida de leitura das respostas.

## Rodadas

1. Prompt mínimo.
2. Instrução de devolução (consultar pedido e política, não concluir
   elegibilidade) e aviso de que o encaminhamento é demonstração.
3. Informar o prazo retornado pela tool; parâmetros opcionais aceitando `null`;
   `max_tokens=800`.

| Modelo | Provedor | R1 | R2 | R3 | Latência por cenário (R3) |
| --- | --- | --- | --- | --- | --- |
| `gemini-3.5-flash-lite` | Google | 4/5 | 4/5 | **5/5** | 2 a 10 s |
| `openai/gpt-oss-120b` | Groq | 4/5 | interrompida | **5/5** | 0,5 a 2 s |
| `qwen/qwen3.8-27b` | Groq | 4/5 | interrompida | 4/5 | 1 a 3 s |
| `gemini-3.6-flash` | Google | — | 4/5 | — | até 40 s na R2 |
| `gemini-3.8-flash` | Google | 0/5 | — | — | HTTP 503 e timeouts |
| `google/gemma-4-31b-it:free` | OpenRouter | HTTP 429 | — | — | — |

A checagem de devolução da R1 exigia as duas tools, o que o prompt mínimo não
pedia.

## Observações que mudam o projeto

| Observado | Consequência |
| --- | --- |
| Sem instrução, modelos afirmaram que a devolução era permitida | Regra de não concluir elegibilidade no prompt e caso E09 |
| Groq rejeita com HTTP 400 o argumento opcional enviado como `null` | Adaptador publica opcionais como anuláveis e o servidor trata `null` como ausente |
| `qwen` no Groq recusou pedido sem `max_tokens` pelo limite de tokens de saída por minuto | Configurar `max_tokens` |
| Prazo de retorno omitido em algumas respostas | Instrução explícita e caso E16 |
| Um modelo disse que ninguém seria notificado e, em seguida, que o suporte receberia o caso | Revisão manual do aviso de demonstração |
| Um modelo ofereceu ajuda com acessórios ao recusar outro assunto | Escopo explícito no prompt e caso E13 |
| Um modelo generalizou "o mais em conta que temos" a partir de um único resultado | Instruir a não extrapolar o resultado; caso E05 |

## Decisão proposta

- Padrão: `gemini-3.5-flash-lite`.
- Alternativa manual: `openai/gpt-oss-120b` no Groq.
- Sem fallback automático.

## Limites

Amostra de uma execução por cenário, com resultados de tools simulados. Cotas dos
planos gratuitos não foram medidas. O resultado não prova o comportamento do
agente final.
