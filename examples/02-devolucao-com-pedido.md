# Arrependimento de compra (situação não trivial)

Combina pedido e política: o servidor calcula o prazo e o assistente não aprova a devolução.

- Gravado em 29/11/2026 03:36 com `gemini-3.5-flash-lite`.
- Cliente de demonstração 2 (Ana); referência: quarta-feira, 25/03/2026 às 10:00.
- Saída real, sem edição. Dados fictícios.

**Você:** Me arrependi da minha compra, posso devolver meu pedido?

```text
Mozart: Oi, Ana! Vi que você tem dois pedidos por aqui: o pedido nº 8 (Kala KA-C Concert Mogno) e o pedido nº 21 (Yamaha F310 Aço Natural). Qual deles você gostaria de devolver?
  Fontes: pedido 8; pedido 21; manual §4, p. 4; manual §4.1, p. 4; manual §4.3, p. 4
  Consultas: lookup_order, search_policy
```

**Você:** É o pedido 21

```text
Mozart: Ana, para o pedido nº 21 (Yamaha F310 Aço Natural), o prazo para o direito de arrependimento vai até 27/03/2026. 

Para realizar a devolução, o produto precisa estar em sua embalagem original, sem sinais de uso, com todos os acessórios e manuais. Ah, vale lembrar que a devolução em si e as condições da embalagem e do uso precisam ser verificadas antes da aprovação final.

Posso ajudar em mais algo?
  Fontes: pedido 21; manual §4, p. 4; manual §4.1, p. 4; manual §4.3, p. 4
  Consultas: lookup_order, search_policy
```

**Você:** Pode encaminhar para mim, por favor?

```text
Mozart: Ana, encaminhei sua solicitação para a nossa equipe (ticket DEMO-2). Este é um registro de demonstração e nenhuma pessoa foi notificada, tá? 

Posso ajudar em mais algo?
  Consultas: request_handoff
  [encaminhamento para atendimento humano sinalizado — demonstração]
```
