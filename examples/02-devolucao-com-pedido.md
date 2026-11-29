# Arrependimento de compra (situação não trivial)

Combina pedido e política: o servidor calcula o prazo e o assistente não aprova a devolução.

- Gravado em 29/11/2026 03:22 com `gemini-3.5-flash-lite`.
- Cliente de demonstração 2 (Ana); referência: quarta-feira, 25/03/2026 às 10:00.
- Saída real, sem edição. Dados fictícios.

**Você:** Me arrependi da minha compra, posso devolver meu pedido?

```text
Mozart: Oi, Ana! Vi que você tem dois pedidos por aqui: o pedido #8 (que ainda está a caminho) e o pedido #21 (o violão Yamaha F310 Aço Natural, entregue no dia 20/03/2026).

Para o pedido #21, o prazo de arrependimento vai até 27/03/2026. Como foi uma compra online, você pode solicitar a devolução dentro desse prazo, desde que o produto esteja na embalagem original, sem sinais de uso, com todos os acessórios e manuais. (Lembrando que a embalagem e o uso ainda precisam ser verificados fisicamente pela loja, tá?)

Já para o pedido #8, como ele ainda não foi entregue, o prazo para arrependimento só começa a contar a partir do recebimento.

Qual dos dois pedidos você gostaria de tratar sobre a devolução? Posso ajudar em mais algo?
  Fontes: pedido 8; pedido 21; manual §4, p. 4; manual §4.1, p. 4; manual §4.3, p. 4
  Consultas: lookup_order, search_policy
```

**Você:** É o pedido 21

```text
Mozart: Ana, o pedido #21 (Yamaha F310 Aço Natural) foi entregue no dia 20/03/2026 e o prazo de arrependimento vai até 27/03/2026. 

Como foi uma compra online, você pode solicitar a devolução dentro desse prazo. Para isso, o produto precisa estar na embalagem original, sem sinais de uso, com todos os acessórios e manuais. (Vale lembrar que eu informo o prazo, mas a embalagem e o uso ainda precisam passar pela verificação física da loja, combinado?)

Posso ajudar em mais algo?
  Fontes: pedido 21; manual §4, p. 4; manual §4.1, p. 4; manual §4.3, p. 4
  Consultas: lookup_order, search_policy
```

**Você:** Pode encaminhar para mim, por favor?

```text
Mozart: Ana, encaminhei o seu caso para a nossa equipe avaliar a devolução do pedido #21. 

Este é um registro de demonstração e nenhuma pessoa foi notificada, tá? 

Posso ajudar em mais algo?
  Fontes: pedido 21
  Consultas: lookup_order, request_handoff
  [encaminhamento para atendimento humano sinalizado — demonstração]
```
