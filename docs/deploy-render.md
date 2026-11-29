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

1. No [painel do Render](https://dashboard.render.com), escolha **New** e depois
   **Blueprint**.
2. Conecte o GitHub e selecione `Steinantonio/AiAssistant-Challenge`.
3. O Render lê o `render.yaml`. Quando pedir `LLM_API_KEY`, cole a chave nova.
4. Confirme o plano gratuito e aplique.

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
| "Muitas mensagens" logo no início, para pessoas diferentes | `TRUSTED_PROXY_HOPS` baixo: todos contam como o mesmo IP; tente `2` |

Para conferir que o limite por IP não é burlado, envie 11 mensagens seguidas com um
cabeçalho `X-Forwarded-For` diferente em cada uma: a 11ª deve responder 429. Isso
gasta 10 das 100 mensagens do dia.

## 4. Antes de enviar o link

- O plano gratuito dorme após cerca de 15 minutos sem acesso; a primeira carga
  leva por volta de um minuto.
- O teto é de 100 mensagens por dia e 10 por minuto por IP; os contadores zeram
  quando o serviço reinicia.
- Ponha o link no README **antes do prazo**. Depois do prazo, não envie mais nada
  ao repositório.

## 5. Depois da avaliação

1. Apague o serviço no Render.
2. Revogue a chave no AI Studio.
