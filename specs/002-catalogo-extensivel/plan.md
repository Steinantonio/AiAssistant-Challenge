# PLAN-002 — Catálogo extensível

- **Status:** em execução; SPEC-002 aprovada em 29/11/2026

## Desenho

1. O contrato passa a declarar `category` como texto, sem lista, com a nota de que o
   servidor preenche os valores a partir dos dados.
2. Uma função pura em `application` recebe os schemas e as categorias e devolve os
   schemas completos (`enum` e descrição). A composição a chama no startup. O
   dispatcher valida contra o mesmo schema publicado ao modelo.
3. `Category` ganha `description`; o carregamento lê a coluna e os dois novos
   arquivos, obrigatórios e inicialmente só com cabeçalho.
4. `docs/extending-catalog.md` descreve o procedimento.

O prompt não muda, salvo se a avaliação mostrar necessidade; mudança é registrada
com nova versão.

## Gate e estimativa

Testes, `ruff`, `lint-imports`, `--data-report` e avaliação completa. Estimativa de
trabalho: cerca de 1 hora.
