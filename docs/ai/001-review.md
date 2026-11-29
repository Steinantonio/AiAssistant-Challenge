# AI evidence 001 — revisão da spec e ajustes (29/11/2026)

## Ferramenta e objetivo

Claude Code (Claude Sonnet 5.5). Pedidos, em resumo: entender o que foi feito,
apontar melhorias e desenhar o fluxo para aprovação; depois, aplicar os ajustes
aprovados.

## Método e verificação

- Leitura do enunciado, do manual (8 páginas) e de todos os documentos.
- Perfil somente leitura dos CSVs com Python: contagens, unicidade, chaves
  estrangeiras, status, totais de pedidos, parcelas, promoções e divergências
  entre nome e descrição.
- Desenho do fluxo de mensagem e do processo, com os pontos de atenção.

## Principais achados na v1

1. Sem commits, embora o case exija histórico de progresso.
2. Referências a projetos pessoais em arquivos destinados a repositório público.
3. Exemplos obrigatórios dependiam do deploy opcional.
4. Escolha do modelo adiada para a Wave 3.
5. `search_products` não devolvia todas as 12 opções do cenário do case, exigia ID
   de categoria desconhecido do modelo e ignorava estados de produto.
6. `lookup_order` exigia número do pedido e não permitia analisar devolução.
7. `get_store_info` duplicava a busca de política.
8. Triagem `low`/`medium`/`high` sem mecanismo definido.
9. SQLite e recuperação sem tratamento de português para um volume pequeno.
10. Sem guarda de saída, estratégia de prompt ou avaliação com modelo real.
11. Regras do manual ausentes: expediente, saudação pelo nome, reclamação,
    indisponibilidade e consulta à gerência.
12. Conflitos de dados não registrados (Q01 e Q06–Q09, Q16–Q18 em
    `data-medallion.md`).

## Decisão humana

Os ajustes propostos foram aprovados em 29/11/2026. Python, SDD, AI-DLC e Clean
Architecture foram mantidos.

## Aplicação

- Commits da base v1 antes da revisão, para o histórico mostrar a evolução.
- Reescritos: spec, plano, tasks, constituição, contrato de tools, arquitetura,
  dados, README e rastreabilidade. Criados: estratégia de prompt e avaliação.
- Referências a projetos pessoais generalizadas; PDF do enunciado excluído do Git.

## Escolhas do assistente a revisar

Feitas ao detalhar os ajustes; todas reversíveis:

- SQLite removido em favor de read models em memória.
- Nome da persona: "Clave".
- Limite elevado de 3 para 5 chamadas de tool por mensagem.
- `coming_soon` tratado como "em breve".
- Cliente de demonstração padrão 2, escolhido na inicialização.
- Prazo interpretado no horário de Brasília.

## Revisão humana das escolhas (v3)

- Nome da persona trocado para "Mozart".
- Corrigir dados quebrados, acrescentar sopro e cordas orquestrais e testar a
  reação do modelo a erros.
- `coming_soon` como "em breve": aceito.
- Implementação aguarda OK explícito.

Para atender a isso, o assistente propôs (a revisar antes do OK): correções em
camada separada dos originais; manter as ambiguidades de regra do manual; canal e
data de recebimento sintéticos; prazo de arrependimento calculado no servidor;
AC-001-22. Detalhes em `docs/data-treatment.md`.

## Não aplicado

- Expor o motivo de cancelamento a partir da coluna `notes`: ficou fora porque não
  estava nos ajustes aprovados e o contrato exclui notas.

## Limites

Nenhum código de aplicação foi escrito nem teste de aplicação executado nesta
etapa. O comportamento descrito é proposta até ser testado.
