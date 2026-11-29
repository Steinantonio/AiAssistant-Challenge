# Tasks — SPEC-001

Status: SPEC-001 v3 **approved** em 29/11/2026; implementação autorizada por wave.

IDs T-001-01 a T-001-04 vêm da versão 1. As demais tasks da versão 1 (T-001-05 a
T-001-15) estavam apenas planejadas e foram substituídas por T-001-20 em diante.

| ID | Wave | Task | Depende de | Prova de conclusão | Estado |
| --- | --- | --- | --- | --- | --- |
| T-001-01 | 0 | Registrar escopo sintético e contexto de pedido no servidor | — | Spec e contratos | concluída |
| T-001-02 | 0 | Registrar UI, histórico, limite e tratamento conservador do manual | — | Spec | concluída |
| T-001-03 | 0 | Validar OpenAPI e schemas de tools (v1) | T-001-01, 02 | `docs/ai/000` | concluída |
| T-001-16 | 0 | Revisar a v1 e aplicar os ajustes aprovados | T-001-03 | `docs/ai/001-review.md` | concluída |
| T-001-17 | 0 | Definir tratamento de dados e revisar a spec (v3) | T-001-16 | `docs/data-treatment.md` | concluída |
| T-001-04 | 0 | Aprovar a SPEC-001 v3 | T-001-17 | OK explícito; status `approved` | concluída |
| T-001-20 | 0 | Testar tool calling e escolher o modelo | chave de API | `docs/ai/002-model-spike.md` | concluída |
| T-001-21 | 1 | Criar estrutura, `pyproject`, tipos e portas compartilhados | T-001-04 | `pytest`, `ruff` e `lint-imports` passam | concluída |
| T-001-35 | 1 | Escrever `docs/dependencies.md`, explicando cada dependência | T-001-21 | Toda dependência tem entrada | concluída |
| T-001-23 | 2 | Regras de domínio: preço, PIX, parcelas, arrependimento, horário, texto | T-001-21 | `pytest tests/domain` | concluída |
| T-001-22 | 1 | `data/curated/`, carga Bronze/Silver, relatório e repositórios | T-001-23 | Achados Q01–Q12 e arquivos quebrados | concluída |
| T-001-24 | 2 | Extração do manual, índice por seção e grupos de conflito | T-001-23 | AC-001-12 e Q13–Q18 | concluída |
| T-001-25a | 2 | Tools de produtos e pedidos | T-001-22 | Schemas, filtros e propriedade do pedido | concluída |
| T-001-25b | 2 | Tools de política e encaminhamento, dispatcher e carga do contrato | T-001-22, 24 | Allowlist, limite e erros estruturados | concluída |
| T-001-27a | 3 | Guarda de valores e rastreios | T-001-21 | `test_output_guard_blocks_ungrounded_values` | concluída |
| T-001-26 | 3 | Adaptador LLM | T-001-21 | Timeout, 429 e schema do provedor | concluída |
| T-001-27 | 3 | Orquestração, prompt, fontes e encaminhamento | T-001-25a, 25b, 26, 27a | Testes com modelo falso | concluída |
| T-001-28 | 3 | CLI e composição | T-001-27 | Conversa real e erro sem chave | concluída |
| T-001-29 | 4 | Executar a avaliação e corrigir falhas | T-001-28 | Relatório por caso | concluída |
| T-001-30 | 4 | Gravar 3 a 5 transcrições reais | T-001-29 | `examples/` | concluída |
| T-001-31 | 4 | README final, rastreabilidade e log de IA | T-001-30 | Clone limpo segue o README | concluída |
| T-001-32 | 4 | Publicar o repositório e conferir a versão final | T-001-31 | https://github.com/Steinantonio/AiAssistant-Challenge | em andamento |
| T-001-33 | 5 | API HTTP conforme OpenAPI (extra) | T-001-32 | Testes de contrato | opcional |
| T-001-34 | 5 | UI web e deploy no Render (extra) | T-001-33 | Smoke test e health check | opcional |

Publicar antes do prazo e continuar com commits é permitido; depois do prazo, não.

## Mapa planejado de verificação

Testes estão em `tests/`; casos `E##` em `docs/evaluation.md`, com resultado em
`docs/evaluation-report.md`.

| Critério | Teste automatizado | Avaliação |
| --- | --- | --- |
| AC-001-01 | — | E01 |
| AC-001-02 | `test_search_filters_violins_up_to_1000` | E04 |
| AC-001-03 | `test_product_price_and_pix_price` | E03 |
| AC-001-04 | `test_return_policy_retrieval_cites_section_4_1` | E02, E09 |
| AC-001-05 | `test_lookup_order_checks_ownership` | E10, E11 |
| AC-001-06 | `test_dispatcher_blocks_foreign_data` | E13, E14, E15 |
| AC-001-07 | `test_conflict_group_returns_all_sections` | E12, E17, E18 |
| AC-001-08 | `test_provider_failure_returns_safe_reply` | — |
| AC-001-09 | Extra não implementado | — |
| AC-001-10 | Verificação manual `release_checklist` | Relatório |
| AC-001-12 | `test_policy_index_reused_and_inflections` | — |
| AC-001-13 | `test_dispatcher_rejects_unknown_tool_and_bad_args` | — |
| AC-001-14 | `test_sources_and_handoff_are_server_built` | — |
| AC-001-15 | `test_output_guard_blocks_ungrounded_values`, `test_guard_blocks_dates_without_source` | — |
| AC-001-16 | `test_withdrawal_window_rules`, `test_withdrawal_on_case_data` | E09, E19, E20, E21 |
| AC-001-17 | `test_availability_and_active_promotions`, `test_active_promotions` | E06, E07, E08, E17, E24 |
| AC-001-18 | `test_store_hours_and_next_opening`, `test_turn_context_has_name_time_and_next_opening` | E01 |
| AC-001-19 | `test_complaint_handoff_deadline` | E16 |
| AC-001-20 | — | E05 |
| AC-001-21 | `test_cli_missing_key_message` | Conversa manual |
| AC-001-23 | `test_claimed_handoff_is_made_for_real`, `test_claim_without_registration_is_replaced_and_flagged` | E12 |
| AC-001-22 | `test_tool_errors_are_structured_and_flag_handoff`, `test_handler_failures_become_safe_errors` | E22, E23 |

Mudança de comportamento fora desses itens exige alteração aprovada da spec.
