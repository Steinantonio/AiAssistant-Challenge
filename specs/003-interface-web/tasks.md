# Tasks — SPEC-003

Status: spec **implemented** em 30/11/2026. Resta derrubar o serviço após a
avaliação (T-003-08).

| ID | Task | Depende de | Prova | Estado |
| --- | --- | --- | --- | --- |
| T-003-01 | Aprovar a SPEC-003, a exceção de personas e as dependências | — | OK explícito | concluída |
| T-003-02 | Atualizar contrato HTTP e constituição | T-003-01 | Lint do OpenAPI | concluída |
| T-003-03 | API, sessões e limites | T-003-02 | AC-003-01 a 05 e 10 | concluída |
| T-003-04 | Página e configuração de identidade | T-003-03 | AC-003-06 a 08; verificação no navegador | concluída |
| T-003-05 | Revisão de segurança | T-003-04 | Achados tratados | concluída |
| T-003-06 | `render.yaml`, README e dependências | T-003-04 | Arquivo sem segredos | concluída |
| T-003-07 | Publicar no Render (dono) e testar a URL | T-003-05, 06 | `/healthz` e conversa real | concluída |
| T-003-08 | Derrubar o serviço e revogar a chave (dono) | avaliação concluída | Confirmação | planejada |

| Critério | Verificação planejada |
| --- | --- |
| AC-003-01 | `test_chat_returns_server_built_reply` |
| AC-003-02 | `test_only_listed_personas_and_no_customer_id` |
| AC-003-03 | `test_errors_follow_contract_and_never_422` |
| AC-003-04 | `test_rate_limit_per_ip_and_daily_cap`, `test_one_visitor_cannot_use_more_than_30_per_day` |
| AC-003-05 | `test_sessions_expire_and_are_bounded` |
| AC-003-06 | `test_security_headers`, `test_page_uses_only_own_resources_and_never_injects_html` e verificação no navegador (29/11) |
| AC-003-07 | Verificação no navegador em 29/11: computador, celular, temas claro e escuro |
| AC-003-08 | `test_branding_comes_from_configuration` |
| AC-003-09 | Verificação manual `render_smoke` em 30/11 (`docs/ai/003-implementation-log.md`) |
| AC-003-10 | Suíte atual sem variáveis da web |
