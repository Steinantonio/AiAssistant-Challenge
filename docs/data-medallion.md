# Dados — camadas Medallion

**Versão:** 2. **Estado:** modelo proposto para a SPEC-001. As camadas são etapas
lógicas do carregamento, em memória; não há banco nem arquivos intermediários.

## Bronze — fontes imutáveis

Os arquivos em `data/` (`products`, `categories`, `customers`, `orders`,
`order_items`, `promotions` e `políticas_da_loja.pdf`) são lidos como entregues,
preservando arquivo e linha de origem. Nunca são editados.

## Silver — registros validados

- Colunas obrigatórias, encoding, tipos, IDs únicos e referências cruzadas.
- Dinheiro em `Decimal`, nunca `float`.
- Datas, enums e vazios normalizados; `specs` JSON validado.
- Relatório de qualidade com erros bloqueantes e avisos.

Erro estrutural bloqueante impede as respostas que dependem da tabela. Problema
de conteúdo vira aviso; o agente não corrige nem adivinha.

## Gold — read models e índice

1. Catálogo: nome, categoria, preço, disponibilidade, promoção ativa, preço PIX,
   specs e avisos.
2. Pedidos: status, datas, pagamento, total, itens e rastreio, filtrados pelo
   cliente de demonstração. Sem e-mail, telefone, endereço, cidade ou notas.
3. Políticas: trechos por seção, com página, versão e grupos de conflito.
4. Horários da §2 como regra de domínio, com teste que compara com o texto do
   manual.

Tudo é construído uma vez no startup e reutilizado entre mensagens.

## Regras de resposta

- Disponível: `status=active` e `stock_quantity > 0`. `discontinued` e
  `coming_soon` seguem o status, mesmo com estoque positivo.
- Promoção: somente `is_active=1`. Sem datas de vigência, "ativa" significa
  marcada como ativa no arquivo, não validade confirmada para hoje. O calendário
  de campanhas do manual não ativa promoção.
- PIX: 5% somente sem promoção.
- Pedido: registro de demonstração; nunca status ao vivo.
- Ao modelo vão apenas os campos necessários; do cliente, só o primeiro nome.

## Achados de qualidade

Contagem do snapshot: 9 categorias, 65 produtos (62 ativos, 2 descontinuados, 1
`coming_soon`), 20 pedidos, 22 itens, 25 promoções (4 ativas), 50 clientes. Não há
chave estrangeira quebrada, ID duplicado nem JSON inválido.

| # | Achado | Tratamento |
| --- | --- | --- |
| Q01 | Manual cita mais de 300 instrumentos; há 65, e as categorias 6, 7 e 8 (sopro e cordas orquestrais) têm zero | Responder pelo catálogo; avisar em `notes` e encaminhar |
| Q02 | Produto 96 ativo com estoque zero | `out_of_stock` |
| Q03 | Descontinuados 113 (estoque 0) e 136 (estoque 13) | Nunca oferecer como disponível |
| Q04 | Produto 130 `coming_soon` com estoque 2 | "Em breve" (premissa) |
| Q05 | Nome e descrição citam marcas diferentes: 135, 137, 139, 140, 142, 144 | Aviso `name_description_mismatch`; omitir a descrição |
| Q06 | Pedidos 3 (3.450 contra 3.498) e 20 (1.400 contra 1.488): total difere da soma dos itens | Mostrar o total registrado, com aviso; encaminhar se questionado |
| Q07 | Pedido 3 entregue e pedido 14 pendente contêm o produto 130, `coming_soon` | Aviso `item_not_on_sale` |
| Q08 | Pedidos PIX 1, 5, 10, 13 e 17 sem o desconto de 5% | Só registrar no relatório; encaminhar se questionado |
| Q09 | Parcelas abaixo do mínimo da §3.1: pedidos 9, 16 e 18 (cancelado) | Só registrar no relatório |
| Q10 | Promoções sem vigência | `is_active` é o único critério |
| Q11 | Pedidos sem data real de entrega e sem canal de compra | Não concluir elegibilidade de devolução |
| Q12 | Datas de pedidos entre outubro de 2025 e março de 2026 | Calcular dias pela data de referência |
| Q13 | Parcelamento: §3 contra §3.1 | Grupo `installments` |
| Q14 | Defeito em 30 dias (§4.2) e garantia legal de 90 dias (§8.1), sem relação explicada | Grupo `defect_warranty`; sem conclusão jurídica |
| Q15 | Telefones diferentes: capa e §1.2 contra §7 | Grupo `phone` |
| Q16 | E-mail sem acento na capa e com acento na §1.2 | Grupo `email` |
| Q17 | Frete de exatamente R$ 500,00 não é coberto pela §5.1 | Informar as duas faixas e encaminhar |
| Q18 | Troca por preferência em 7 dias sem marco inicial (§4.3) | Citar como está; encaminhar caso concreto |

Esses achados precisam de testes de ingestão ou de recuperação. Nenhum altera os
arquivos originais.
