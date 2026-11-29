# Tasks — SPEC-002

Status: spec **approved** em 29/11/2026; implementação autorizada.

| ID | Task | Depende de | Prova | Estado |
| --- | --- | --- | --- | --- |
| T-002-01 | Aprovar a SPEC-002 | — | OK explícito | concluída |
| T-002-02 | Marcar a versão atual com a tag `v1-cli` | T-002-01 | Tag publicada | concluída |
| T-002-03 | Atualizar o contrato de tools | T-002-01 | Schema válido sem nomes de categoria | concluída |
| T-002-04 | Carregar descrição e novos arquivos | T-002-03 | `test_added_category_and_promotion` e arquivos quebrados | concluída |
| T-002-05 | Preencher categorias no schema publicado | T-002-04 | `test_category_enum_comes_from_data` | concluída |
| T-002-06 | Escrever o guia de extensão | T-002-04 | Procedimento seguido em cópia dos dados | concluída |
| T-002-07 | Avaliação completa e documentos | T-002-05, 06 | Relatório comparado | concluída |

| Critério | Verificação |
| --- | --- |
| AC-002-01 | `test_category_enum_comes_from_data` |
| AC-002-02 | `test_added_category_is_searchable_without_code_change` |
| AC-002-03 | `test_added_category_and_promotion` |
| AC-002-04 | `test_broken_added_files_block_loading`, `test_header_only_files_add_nothing` |
| AC-002-05 | Suíte completa e E01–E24 |
| AC-002-06 | Verificação manual `extending_catalog_walkthrough` |
