# Dados — camadas Medallion

**Versão:** 3. **Estado:** modelo proposto para a SPEC-001. As camadas são etapas
lógicas do carregamento, em memória; não há banco nem arquivos intermediários.

## Bronze — fontes imutáveis

Os arquivos em `data/` (`products`, `categories`, `customers`, `orders`,
`order_items`, `promotions` e `políticas_da_loja.pdf`) são lidos como entregues,
preservando arquivo e linha de origem. Nunca são editados.

## Silver — dados tratados e validados

- Aplicação das correções e acréscimos de `data/curated/`
  (ver [tratamento](data-treatment.md)).
- Colunas obrigatórias, encoding, tipos, IDs únicos e referências cruzadas.
- Dinheiro em `Decimal`, nunca `float`.
- Datas, enums e vazios normalizados; `specs` JSON validado.
- Regras de consistência: total do pedido igual à soma dos itens, com 5% no PIX;
  parcela dentro do mínimo da §3.1; produto `coming_soon` fora de pedidos.
- Relatório de qualidade com erros bloqueantes e avisos.

Erro estrutural bloqueante impede as respostas que dependem da tabela. Regra de
consistência violada vira aviso no registro; o agente não corrige nem adivinha.

## Gold — read models e índice

1. Catálogo: nome, categoria, preço, disponibilidade, promoção ativa, preço PIX,
   specs e avisos.
2. Pedidos: status, canal, datas, situação do direito de arrependimento,
   pagamento, total, itens e rastreio, filtrados pelo cliente de demonstração. Sem
   e-mail, telefone, endereço, cidade ou notas.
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
- Arrependimento (§4.1): compra online, até 7 dias corridos após o recebimento,
  calculado pelo servidor com a data de referência.
- Pedido: registro de demonstração; nunca status ao vivo.
- Ao modelo vão apenas os campos necessários; do cliente, só o primeiro nome.

## Achados de qualidade nos originais

Snapshot original: 9 categorias, 65 produtos (62 ativos, 2 descontinuados, 1
`coming_soon`), 20 pedidos, 22 itens, 25 promoções (4 ativas), 50 clientes. Não há
chave estrangeira quebrada, ID duplicado nem JSON inválido.

Após o tratamento: 78 produtos (75 ativos, 2 descontinuados, 1 `coming_soon`), 22
pedidos e 24 itens.

| # | Achado | Tratamento |
| --- | --- | --- |
| Q01 | Categorias 6, 7 e 8 (sopro e cordas orquestrais) sem produtos | Acréscimo de 13 produtos sintéticos |
| Q02 | Produto 96 ativo com estoque zero | Mantido: `out_of_stock` |
| Q03 | Descontinuados 113 (estoque 0) e 136 (estoque 13) | Mantidos; nunca oferecidos como disponíveis |
| Q04 | Produto 130 `coming_soon` com estoque 2 e pedidos | Corrigido para `active` |
| Q05 | Descrições contradizem nome ou specs: 135, 136, 137, 139, 140, 142, 144 | Descrições reescritas |
| Q06 | Pedidos 3 e 20 com total diferente da soma dos itens | Corrigidos |
| Q07 | Pedidos 3 e 14 com produto `coming_soon` | Resolvido por Q04 |
| Q08 | Pedidos PIX 1, 5, 10, 13 e 17 sem o desconto de 5% | Corrigidos |
| Q09 | Parcelas abaixo do mínimo: pedidos 9, 16 e 18 | Corrigidos para 3x |
| Q10 | Promoções sem vigência | Mantido: `is_active` é o critério |
| Q11 | Pedidos sem data de recebimento e sem canal | Completado com dados sintéticos |
| Q12 | Datas de pedidos entre outubro de 2025 e março de 2026 | Data de referência configurável |
| Q13 | Parcelamento: §3 contra §3.1 | Mantido: grupo `installments` |
| Q14 | Defeito em 30 dias (§4.2) e garantia legal de 90 dias (§8.1) | Mantido: grupo `defect_warranty` |
| Q15 | Telefones diferentes: capa e §1.2 contra §7 | Mantido: grupo `phone` |
| Q16 | E-mail acentuado na §1.2 | Corrigido |
| Q17 | Frete de exatamente R$ 500,00 não coberto pela §5.1 | Mantido: informar as faixas e encaminhar |
| Q18 | Troca por preferência sem marco inicial (§4.3) | Mantido: citar e encaminhar caso concreto |

Achados precisam de teste de ingestão ou de recuperação. Nenhum altera os arquivos
originais.
