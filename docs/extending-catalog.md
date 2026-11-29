# Como acrescentar categoria, produto e promoção

Vale para a mesma loja (SPEC-002). Nada em `data/*.csv` é editado: acrescente linhas
em `data/curated/`. Não é preciso mudar código nem contrato; reinicie a aplicação.

## 1. Categoria — `categories_added.csv`

```text
category_id,name,description
10,Gaitas,Gaitas diatônicas e cromáticas
```

- `category_id` novo e `name` que ainda não exista.
- A `description` vai para o modelo: escreva o que há na categoria.

## 2. Produto — `products_added.csv`

Acrescente ao fim do arquivo, na ordem das colunas do cabeçalho:

```text
301,150.00,Gaita Hering Sopro Livre,10,Gaita diatônica em Dó,4,active,"{""key"": ""C""}",2025-09-10
```

| Coluna | Regra |
| --- | --- |
| `price_brl` | Ponto como separador decimal |
| `category_id` | Precisa existir |
| `status` | `active`, `discontinued` ou `coming_soon` |
| `specs` | JSON de textos; no CSV, aspas dobradas |
| `created_at` | `AAAA-MM-DD` |

## 3. Promoção — `promotions_added.csv`

```text
promotion_id,product_id,discount_percent,description,is_active
301,301,10,Semana da Gaita,1
```

Só vale com `is_active` igual a `1`. O preço final é calculado pelo servidor. Use no
máximo uma promoção ativa por produto.

## 4. Conferir

```powershell
.venv\Scripts\python -m emporio_assistant --data-report
```

Um erro de arquivo, linha ou coluna bloqueia a carga e é descrito na mensagem.

## Limites

- O manual diz que a loja não vende acessórios; incluí-los exige mudar o manual e a
  regra de escopo do assistente.
- A conferência de marca entre nome e descrição usa uma lista em
  `infrastructure/curation.py`; marca nova não é conferida.
- A descrição de cada categoria entra no pedido enviado ao modelo.
