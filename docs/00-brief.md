# Brief — Assistente da Empório da Música

## Fonte

`desafio_tecnico_ai_eng_artefact.pdf`, páginas 1–3. O PDF é material do processo
seletivo e não é versionado. Em caso de diferença, ele é a autoridade.

Prazo: fim do segundo dia útil após o recebimento, em 28/11/2026; portanto
terça-feira, 01/12/2026, 23:59. Nada deve mudar no repositório depois disso.

## Problema e resultado esperado

A equipe de uma loja fictícia de instrumentos musicais em Campo Grande/MS está
sobrecarregada com perguntas recorrentes. O case pede um projeto Python com um
agente de mensagens de texto que auxilie o atendimento usando os CSVs
operacionais e o manual PDF de políticas.

O agente precisa:

1. Adotar persona alinhada à identidade e ao tom da loja.
2. Responder com base no contexto fornecido.
3. Escolher quando consultar dados operacionais e quando consultar políticas.
4. Lidar corretamente com perguntas fora do escopo da loja.

## Entregáveis obrigatórios do case

- Repositório Git público com histórico de commits de progresso real.
- `README.md` com instruções de execução, configuração de provedor, justificativa
  técnica, limitações e relato do uso de assistentes de código.
- De 3 a 5 conversas de exemplo em `.md`, `.txt` ou imagem; pelo menos uma deve
  demonstrar consulta a dados ou aplicação de política em situação não trivial.

## Decisões deixadas ao candidato

O case deixa a escolha de frameworks/abordagem, modelo/provedor, interface,
persistência de histórico e tratamento dos dados ao candidato, desde que as
justificativas estejam no README. Python é a única restrição técnica obrigatória.

## Escopo proposto para o protótipo

### Dentro

- Respostas sobre produtos, preços, disponibilidade e promoções do snapshot.
- Respostas sobre dados de loja e políticas recuperadas do manual.
- Tools funcionais sobre read models sintéticos, incluindo pedidos limitados a um
  cliente de demonstração definido no servidor. Não há verificação de identidade
  real nem integração operacional.
- Registro de reclamação e encaminhamento em modo de demonstração.
- Recusa educada de pedidos fora do escopo: acessórios, assuntos alheios e
  tentativas de mudar as regras do assistente.
- CLI, avaliação com modelo real e exemplos de interação.

### Extra, se houver tempo

- API HTTP, UI de chat leve e deploy no Render.

### Fora

- WhatsApp real, CRM, transportadoras, pagamentos ou ERP.
- Escrita/cancelamento/alteração de pedidos.
- Garantia de estoque, preço ou rastreamento em tempo real.
- Execução de SQL gerado pelo modelo, servidor MCP externo, microserviços,
  vector database hospedado ou persistência de conversas sem requisito
  confirmado.

## Observações sobre as fontes

- O case chama os arquivos `data/*.csv` de dados da operação, mas o conteúdo
  local é uma fotografia estática.
- A loja é fictícia; todos os dados e cenários do protótipo são tratados como
  sintéticos. O case permite tratar os dados (ver `data-treatment.md`).
- O manual é marcado como documento interno e versão 2.1, junho de 2025.
- A seção 7 descreve o tom como informal, profissional e acolhedor.
- Consultas que não possam ser respondidas com evidência devem ser qualificadas
  ou encaminhadas, nunca preenchidas com suposição do modelo.

## Premissas de planejamento

1. O protótipo responde em português brasileiro.
2. Histórico é efêmero. No extra com API, vale o limite de 10 mensagens por
   minuto por IP.
3. Um dispatcher interno de tools allowlisted ("pseudo-MCP") executa o function
   calling; não implementa o protocolo MCP.
4. Dados tabulares são consultados deterministicamente; a busca lexical cobre o
   manual e não substitui consultas de preço, estoque ou pedido.
5. O Gemini é candidato; modelo, tool calling e cotas precisam de verificação
   antes da orquestração.
6. "Tempo real" no exemplo do case é consulta ao snapshot local, não conexão a
   sistemas externos.
