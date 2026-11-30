# Dependências e ferramentas — guia rápido

O que cada dependência faz no projeto. Versões instaladas em 29/11/2026.

## Como o ambiente funciona

| Conceito | O que é |
| --- | --- |
| `.venv` | Pasta com um Python isolado para este projeto. Pacotes instalados nela não afetam o resto do computador. Não vai para o Git. |
| `pip` | Instalador de pacotes; baixa do PyPI, o repositório público de pacotes Python. |
| `pyproject.toml` | Arquivo que declara o projeto: nome, dependências e configuração das ferramentas. |
| `pip install -e ".[dev]"` | Instala o projeto em modo editável (`-e`): mudou o código, não precisa reinstalar. `[dev]` inclui as ferramentas de desenvolvimento. |

## Usadas pela aplicação

| Pacote | Versão | Para que serve aqui | Onde aparece |
| --- | --- | --- | --- |
| `openai` | 3.60.0 | Cliente para qualquer API compatível com a da OpenAI. É como falamos com Gemini ou Groq, trocando só endereço, modelo e chave. | `infrastructure` |
| `pypdf` | 7.2.0 | Extrai o texto do manual em PDF. | `infrastructure` |
| `jsonschema` | 4.26.0 | Confere se os argumentos que o modelo envia a uma tool respeitam o contrato JSON. | dispatcher em `application` |
| `snowballstemmer` | 3.1.1 | Reduz palavras ao radical em português ("parcelar" e "parcelamento"), para a busca no manual. | índice em `infrastructure` |
| `fastapi` | 0.165.0 | Cria a API HTTP a partir de funções Python e valida o corpo das requisições (usa o `pydantic`). | `presentation/web` |
| `uvicorn` | 0.55.0 | Servidor que executa a aplicação FastAPI e recebe as conexões. | comando de início |
| `tzdata` | 2026.6 | Base de fusos horários. O Windows não traz uma que o Python use, e precisamos de `America/Campo_Grande`. | relógio |

O `pip` também instala dependências dessas bibliotecas, como `httpx2` (requisições
HTTP, usada pelo `openai`), `pydantic` (validação de dados) e `starlette` (base do
FastAPI).

## Só para desenvolvimento

| Pacote | Versão | Para que serve | Comando |
| --- | --- | --- | --- |
| `httpx` | 0.29.0 | Cliente HTTP usado pelos testes da API, sem abrir porta. | testes |
| `pytest` | 9.2.0 | Roda os testes: arquivos `test_*.py` com funções `test_*` e `assert`. | `.venv\Scripts\python -m pytest` |
| `ruff` | 0.17.6 | Aponta erros e padroniza a formatação. | `.venv\Scripts\ruff check .` |
| `import-linter` | 2.17 | Falha se uma camada importar o que não pode (por exemplo, o domínio importando o SDK do modelo). | `.venv\Scripts\lint-imports` |

## Biblioteca padrão que vale conhecer

Já vem com o Python, sem instalar:

| Módulo | Uso no projeto |
| --- | --- |
| `dataclasses` | Classes que só guardam dados; `frozen=True` impede alteração. Ver `domain/models.py`. |
| `decimal.Decimal` | Dinheiro sem o erro de arredondamento do `float` (`0.1 + 0.2 != 0.3`). |
| `enum.StrEnum` | Lista fechada de valores, como os status de pedido. |
| `typing.Protocol` | Descreve o que um objeto precisa saber fazer. São as "portas" em `application/ports.py`. |
| `csv`, `json` | Leitura dos dados e dos contratos. |
| `zoneinfo`, `datetime` | Datas com fuso horário. |

## Por que não usamos

| Alternativa | Motivo |
| --- | --- |
| `pandas` | Dezenas de registros; `csv` e `dataclasses` bastam e ficam mais explícitos. |
| Framework de agentes | O loop de tools é curto e fica visível no próprio código. |
| `rank_bm25`, banco vetorial | O manual tem 8 páginas; um BM25 pequeno atende. |
| `python-dotenv` | Ler o `.env` exige poucas linhas. |
