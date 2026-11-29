# SPEC-002 — Catálogo extensível por dados

- **Versão:** 1
- **Status:** approved — OK explícito em 29/11/2026
- **Complementa:** SPEC-001 (AC-001-02, 13 e 17)
- **Contratos afetados:** `docs/contracts/agent-tools.md` e
  `agent-tools.schema.json`

## Problema

Acrescentar uma categoria ou uma promoção à mesma loja exige hoje mudar contrato e
código:

| Onde | O que está fixo | Efeito |
| --- | --- | --- |
| `agent-tools.schema.json` | `category` é uma lista de 9 nomes | Categoria nova é recusada como argumento inválido |
| `curation.py`, `ADDITIONS` | Só há acréscimo de produtos, pedidos e itens | Não dá para criar categoria nem promoção sem editar o original |
| `curation.py`, `COLUMNS` | A descrição da categoria não é carregada | O modelo não sabe o que há em cada categoria |

A terceira linha tem relação provável com a falha E24: o modelo procura contrabaixo
acústico em "Baixos", mas o item está em "Cordas Orquestrais", cuja descrição o
cita. Carregar as descrições pode ajudar, mas não é garantido: a de "Baixos" também
fala em "elétricos e acústicos".

## Dentro do escopo

- Lista de categorias e suas descrições montadas a partir dos dados carregados.
- `categories_added.csv` e `promotions_added.csv` em `data/curated/`.
- Um guia curto de como acrescentar categoria, produto e promoção.

## Fora do escopo

- Outra loja ou outro domínio por configuração (persona, regras de pagamento,
  prazos, horários, manual, conflitos).
- Vender acessórios: o manual §1 diz que a loja não os comercializa; mudar isso é
  decisão de negócio e do manual.
- Editar os arquivos originais, banco de dados ou tela de cadastro.
- Detectar marcas novas na conferência entre nome e descrição.

## Critérios de aceite

### AC-002-01 — Categorias vêm dos dados [det]
- **Given** os dados carregados
- **When** a tool `search_products` é publicada ao modelo
- **Then** os valores aceitos em `category` são exatamente os nomes das categorias
  carregadas, e a descrição do parâmetro traz a descrição de cada uma
- **And** o arquivo de contrato não contém nomes de categorias.

### AC-002-02 — Categoria nova sem mudar código [det]
- **Given** uma categoria e um produto acrescentados somente em `data/curated/`
- **When** a aplicação carrega e o modelo busca por essa categoria
- **Then** o argumento é aceito, o produto é retornado com preço e disponibilidade
  e categoria inexistente continua recusada.

### AC-002-03 — Promoção acrescentada [det]
- **Given** uma promoção ativa em `promotions_added.csv`
- **When** o produto é buscado
- **Then** o preço promocional segue as regras da SPEC-001; ID repetido ou produto
  inexistente bloqueiam a carga.

### AC-002-04 — Arquivos validados [det]
- **Given** os novos arquivos
- **When** há coluna ausente, tipo inválido ou ID repetido
- **Then** a carga falha com mensagem que indica arquivo, linha e coluna; arquivo só
  com cabeçalho não muda os dados.

### AC-002-05 — Sem regressão [det] [eval]
- **Given** os dados atuais
- **When** os testes e os 24 casos são executados
- **Then** os testes passam, os quatro casos críticos passam e o resultado é
  publicado como obtido, comparado ao anterior (22 de 24).

### AC-002-06 — Guia de extensão
- **Given** alguém sem conhecer o código
- **When** segue o guia
- **Then** acrescenta categoria, produto e promoção e confere com `--data-report`.

## Riscos

| Risco | Mitigação |
| --- | --- |
| Descrições no schema mudam o comportamento do modelo | Rodar a avaliação completa e comparar |
| Muitas categorias aumentam o tamanho do pedido ao modelo | Aceitável no volume atual; registrado como limite |

## Change log

| Data | Versão | Alteração | Motivo |
| --- | --- | --- | --- |
| 2026-11-29 | 1 | Draft | Nível 1 de extensão aprovado para especificação |
| 2026-11-29 | 1 | Status `approved` | OK explícito |
| 2026-11-29 | 1 | Implementada; avaliação 23 de 24, com E24 passando | Evidência em `docs/evaluation-report.md` |
