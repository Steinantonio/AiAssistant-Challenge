# Tratamento dos dados

**Estado:** definido em 29/11/2026; os arquivos de `data/curated/` serão criados na
Wave 1, com estes valores.

O enunciado permite usar o que for necessário e tratar os dados. Como os dados são
fictícios e sob controle do projeto, corrigimos o que está quebrado, completamos o
que falta para os cenários de atendimento e acrescentamos itens sintéticos.

## Como é aplicado

- Os arquivos originais em `data/` **não são editados** (Bronze).
- `data/curated/` guarda correções e acréscimos versionados, separados da origem.
- A camada Silver aplica `curated` sobre o Bronze e valida o resultado. Correção
  cujo valor original não confere interrompe a carga.

| Arquivo planejado | Conteúdo |
| --- | --- |
| `corrections.csv` | tabela, registro, campo, valor original, valor novo, motivo |
| `products_added.csv` | produtos sintéticos |
| `orders_added.csv`, `order_items_added.csv` | pedidos sintéticos |
| `order_delivery.csv` | canal da compra e data de recebimento |

## Correções (19)

| Registro | Campo | De | Para | Motivo |
| --- | --- | --- | --- | --- |
| Pedido 1 | `total_brl` | 11499 | 10924.05 | PIX tem 5% de desconto (§3) |
| Pedido 5 | `total_brl` | 4599 | 4369.05 | Idem |
| Pedido 10 | `total_brl` | 8732 | 8295.40 | Idem |
| Pedido 13 | `total_brl` | 1899 | 1804.05 | Idem |
| Pedido 17 | `total_brl` | 689 | 654.55 | Idem |
| Pedido 3 | `total_brl` | 3450 | 3498 | Soma dos itens |
| Pedido 20 | `total_brl` | 1400 | 1488 | Soma dos itens |
| Pedido 9 | `payment_method` | `credit_6x` | `credit_3x` | Parcela abaixo do mínimo |
| Pedido 16 | `payment_method` | `credit_6x` | `credit_3x` | Idem |
| Pedido 18 | `payment_method` | `credit_12x` | `credit_3x` | Idem |
| Produto 130 | `status` | `coming_soon` | `active` | Tem estoque e pedidos |
| Produto 135 | `description` | cita Fender e corpo em Alder | Contrabaixo elétrico Music Man de 4 cordas, com corpo em Ash e braço em Maple, na cor vermelha. Indicado para funk e rock. | Contradiz nome e specs |
| Produto 136 | `description` | cita modelo Precision | Contrabaixo elétrico Ibanez de 4 cordas, com corpo em Ash e braço em Maple, na cor vermelha. Peso e punch nos graves. | Idem |
| Produto 137 | `description` | cita Ibanez e 5 cordas | Contrabaixo elétrico Yamaha de 4 cordas, com corpo em Ash e braço em Maple, na cor preta. Indicado para linhas de baixo modernas. | Idem |
| Produto 139 | `description` | cita Pearl e Poplar | Bateria acústica Yamaha de 5 peças, com cascos em Maple e ferragens inclusas, na cor azul. | Idem |
| Produto 140 | `description` | cita Tama e Birch | Bateria acústica Pearl de 5 peças, com cascos em Maple e ferragens inclusas, na cor preta. | Idem |
| Produto 142 | `description` | cita Roland e 88 teclas | Sintetizador Korg com 61 teclas e polifonia de 128 vozes, na cor preta. | Idem |
| Produto 144 | `description` | cita arranjador Yamaha | Sintetizador Roland com 61 teclas e polifonia de 128 vozes, na cor preta. Indicado para estudos e apresentações. | Idem |
| Manual §1.2 | e-mail | `contato@empóriodamusica.com.br` | `contato@emporiodamusica.com.br` | Erro de grafia; igual à capa |

## Produtos sintéticos (13)

Preenchem as categorias vazias. Nomes seguem o padrão genérico do arquivo
original; preços e características são fictícios.

| ID | Nome | Categoria | Preço (R$) | Estoque | Status |
| --- | --- | --- | --- | --- | --- |
| 201 | Flauta Transversal Yamaha Sopro 1 Student | 6 | 3290.00 | 4 | `active` |
| 202 | Clarinete Eagle Sopro 2 Student Sib | 6 | 1490.00 | 6 | `active` |
| 203 | Saxofone Alto Yamaha Sopro 3 Studio Mib | 6 | 7990.00 | 3 | `active` |
| 204 | Saxofone Tenor Eagle Sopro 4 Studio Sib | 6 | 5490.00 | 0 | `active` |
| 205 | Trompete Michael Metal 1 Student Sib | 7 | 1590.00 | 7 | `active` |
| 206 | Trompete Yamaha Metal 2 Studio Sib | 7 | 5290.00 | 5 | `active` |
| 207 | Trombone de Vara Eagle Metal 3 Studio | 7 | 3790.00 | 2 | `active` |
| 208 | Tuba Weril Metal 4 Pro Sib | 7 | 12900.00 | 1 | `active` |
| 209 | Violino Michael Cordas 1 Student 4/4 | 8 | 649.00 | 8 | `active` |
| 210 | Violino Eagle Cordas 2 Studio 4/4 | 8 | 899.00 | 10 | `active` |
| 211 | Viola de Arco Eagle Cordas 3 Studio | 8 | 1250.00 | 3 | `active` |
| 212 | Violoncelo Eagle Cordas 4 Studio 4/4 | 8 | 3490.00 | 2 | `active` |
| 213 | Contrabaixo Acústico Eagle Cordas 5 Pro 3/4 | 8 | 8490.00 | 0 | `coming_soon` |

Cada um terá descrição coerente, `specs` em JSON e `created_at` anterior aos
pedidos. Não há promoção para eles.

## Entrega e canal de compra

- Pedidos 1 a 20: canal `online`.
- Pedidos entregues 1 a 7: `delivered_at` igual à entrega estimada.
- Demais: sem data de recebimento.

## Pedidos sintéticos (2)

| ID | Cliente | Data | Canal | Status | Recebido em | Pagamento | Item | Total (R$) | Rastreio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21 | 2 | 2026-03-16 | `online` | `delivered` | 2026-03-20 | `credit_3x` | 1 × produto 87 | 699.90 | BRZZ2100021BR |
| 22 | 3 | 2026-03-21 | `store` | `delivered` | 2026-03-21 | `debit` | 1 × produto 83 | 429.90 | — |

Estimativa de entrega: 2026-03-20 no pedido 21; vazia no 22.

Com a data de referência 25/03/2026, o pedido 21 está dentro dos 7 dias e o 22
mostra o caso de compra presencial.

## Mantido de propósito

| Item | Por quê |
| --- | --- |
| Produto 96 sem estoque | Estado real de operação |
| Descontinuados 113 e 136 | Estado real; testa equivalentes |
| Parcelamento: §3 contra §3.1 | Regra de negócio ambígua; só a gerência decide (§10) |
| Defeito (§4.2) e garantia legal (§8.1) | Assunto jurídico; apresentar as duas |
| Dois telefones com rótulos diferentes | Podem ser canais distintos; apresentar com os rótulos |
| Frete de exatamente R$ 500,00 e início da troca por preferência | Lacunas do manual; encaminhar |
| Promoções sem vigência | `is_active` é o critério |
| "Mais de 300 instrumentos" | Texto institucional; o assistente não repete a contagem |

## Teste com dados e tools defeituosos

Corrigir os dados não elimina o teste de erro:

- A carga é testada com os originais e com arquivos propositalmente quebrados
  (coluna ausente, tipo inválido, ID duplicado, correção que não confere).
- Cada tool devolve erro estruturado; a avaliação injeta falhas para verificar que
  o modelo não inventa e encaminha (AC-001-22).
