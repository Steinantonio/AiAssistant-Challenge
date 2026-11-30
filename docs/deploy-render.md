# Publicar a demo no Render

Demo temporária (SPEC-003). Os passos abaixo são do dono do projeto: envolvem conta
e chave, que não ficam no repositório. Telas e condições dos planos podem mudar;
confira no momento.

## 1. Chave nova para a demo

1. No [Google AI Studio](https://aistudio.google.com/apikey), crie uma chave em um
   projeto **sem faturamento ativado**.
2. Não reutilize a chave do seu `.env`: esta será revogada depois.

Sem faturamento, o pior caso de abuso é esgotar a cota, sem cobrança.

## 2. Criar o serviço

O Blueprint é o arquivo [`render.yaml`](../render.yaml), na raiz do repositório.
**Não escreva a chave nele:** o repositório é público.

1. No [painel do Render](https://dashboard.render.com), clique em **New** e depois
   em **Blueprint**.
2. Clique em **Connect** ao lado de `Steinantonio/AiAssistant-Challenge`.
3. Dê um nome ao Blueprint e mantenha a branch `main`.
4. Quando o formulário pedir `LLM_API_KEY`, cole a chave nova.
5. Revise a lista de mudanças e clique em **Deploy Blueprint**.

O Render pede o valor **somente na criação**. Para preencher ou trocar depois, abra
o serviço, vá em **Environment**, edite `LLM_API_KEY` e salve.

Cada envio à branch `main` publica uma nova versão e zera os contadores.

Campos conferidos na
[referência de Blueprints](https://render.com/docs/blueprint-spec) e na página de
[versão do Python](https://render.com/docs/python-version).

## 3. Conferir

Troque o endereço pelo que o Render mostrar:

```powershell
Invoke-RestMethod https://SEU-SERVICO.onrender.com/healthz
```

Abra a página e envie "Me arrependi da compra, posso devolver meu pedido?".

| Sintoma | Verificar |
| --- | --- |
| Build falha | `PYTHON_VERSION` e o log de build |
| Página abre e a conversa responde indisponível | `LLM_API_KEY` e a cota no AI Studio |
| Limite atingido para pessoas em redes diferentes | `TRUSTED_PROXY_HOPS` errado: todos contam como o mesmo IP |
| A 11ª mensagem com cabeçalho falso é aceita | `TRUSTED_PROXY_HOPS` errado: o IP lido muda a cada pedido ou vem do cabeçalho enviado |

**Faça os dois testes logo após publicar.** Em 30/11/2026, neste serviço, o valor
`1` deixou passar onze mensagens seguidas; com `3`, a 11ª foi bloqueada.

1. **O limite não é burlado:** envie 11 mensagens seguidas com um cabeçalho
   `X-Forwarded-For` diferente em cada uma. A 11ª deve responder 429. Isso gasta
   10 das 100 mensagens do dia.
2. **Visitantes são contados separadamente:** se todos contarem como um único IP, o
   serviço inteiro fica limitado a 30 mensagens por dia. No computador, envie 10
   mensagens em menos de um minuto; em seguida, envie uma pelo celular, **com o
   Wi-Fi desligado**. O celular deve receber resposta, e não "Muitas mensagens".

Para trocar o valor, edite `render.yaml` e envie ao repositório: uma mudança feita
só no painel pode ser desfeita pela sincronização do Blueprint. O envio pode gerar
duas publicações seguidas; espere a segunda antes de testar.

## 4. Antes de enviar o link

- O plano gratuito dorme após cerca de 15 minutos sem acesso; a primeira carga
  leva por volta de um minuto.
- Cada IP envia até 10 mensagens por minuto e 30 por dia; o serviço, até 100 por
  dia. Os contadores zeram quando o serviço reinicia, e o dia vira à meia-noite do
  servidor (UTC no Render, 21h em Brasília).
- Ponha o link no README **antes do prazo**. Depois do prazo, não envie mais nada
  ao repositório.

## 5. Depois da avaliação

1. Apague o serviço no Render.
2. Revogue a chave no AI Studio.
