# Dados — camadas Medallion

**Estado:** modelo proposto para SPEC-001. Medallion descreve o tratamento dos
dados; não é sinônimo de contrato HTTP ou de tool.

## Bronze — fontes imutáveis e tabelas cruas

Manter os arquivos entregues sob `data/` como fontes de entrada:

- CSVs: `products`, `categories`, `customers`, `orders`, `order_items`,
  `promotions`.
- PDF: `políticas_da_loja.pdf`.

Todos os dados e cenários do protótipo são sintéticos, conforme confirmação do
operador. Não editar os originais para “corrigir” conteúdo. Na ingestão, carregar
as linhas cruas em tabelas Bronze locais (proposta: SQLite embutido), preservando
arquivo/linha de origem; toda transformação deve ser repetível e rastreável.

## Silver — dados validados e normalizados

Na ingestão:

- validar colunas obrigatórias, encoding, tipos, IDs únicos e referências
  cruzadas;
- converter valores monetários para decimal (não `float` para cálculo);
- normalizar datas, enums/status e valores vazios;
- interpretar `specs` JSON com validação e registrar linhas inválidas;
- manter `status` distinto de `stock_quantity`: produto ativo com estoque zero
  não pode ser anunciado como disponível;
- calcular uma saída de qualidade de dados com erros bloqueantes e avisos.

Erro estrutural bloqueante impede servir respostas dependentes da tabela
defeituosa. Inconsistência de texto que não afete chaves/tipos vira alerta; o
agente não deve inferir um fato contraditório.

## Gold — read models tabulares e índice de conhecimento

Criar views tipadas/consultas determinísticas no SQLite local, sem serviço de
banco externo:

1. Catálogo: produtos ativos, categoria, preço, estoque positivo e promoção
   marcada ativa no snapshot.
2. Pedido: status, datas, itens e rastreamento, filtrados pelo
   `DemoCustomerContext` sintético, fixo e injetado pelo servidor; validar
   propriedade do pedido e não retornar email/telefone/endereço.
3. Informações fixas da loja: fatos com referência de seção/página.

O pipeline materializa Silver/Gold e o índice de conhecimento uma vez por
build/startup; o processo reutiliza as tabelas e o índice entre mensagens. A
consulta continua ocorrendo a cada pedido do usuário, mas sem reler CSV/PDF nem
reconstruir o índice a cada turno. Após cold start do Render, a aplicação
reconstrói os artefatos locais a partir das fontes versionadas.

### Índice RAG local

- Corpus: trechos do manual e campos textuais descritivos úteis; cada chunk
  preserva caminho/versão, seção e página ou ID/linha.
- Proposta inicial: retrieval lexical local (ex.: BM25), atrás de uma porta
  substituível; o modelo/algoritmo exato pode ser escolhido na Wave 1 após teste
  de perguntas. Não requer banco vetorial nem chamada de embedding por mensagem.
- `search_policy` recupera trechos do índice pré-processado e devolve citações.
- Valores estruturados (preço, estoque, promoção, status/itens de pedido) são
  consultados em Gold; nunca são aceitos de um chunk semântico.
- Índice vazio, inválido ou fora da versão das fontes impede respostas de
  política e deve falhar de forma segura.

## Regras de resposta a partir dos dados

- Um preço só pode ser apresentado após consulta ao produto no catálogo.
- Disponibilidade exige `status=active` **e** `stock_quantity > 0`.
- Se uma promoção estiver ativa no snapshot, mostrar preço original, desconto e
  preço promocional; não acumular com o desconto PIX conforme manual.
- Como não há início/fim da promoção, “ativa” significa apenas
  `is_active=1` no arquivo fornecido, não validade confirmada para a data atual.
- Dados de pedido são uma fotografia histórica. A resposta deve dizer “conforme
  o registro fictício de demonstração” e não prometer atualização em tempo real.
- O `DemoCustomerContext` do servidor é apenas uma barreira didática para um
  único cliente sintético; não demonstra autenticação real. Pedido de outro
  cliente não pode ser consultado pelo demo.
- Nunca enviar ao modelo campos pessoais que não sejam necessários ao caso de
  uso. A tool de pedido não deve retornar email, telefone ou endereço.

## Achados de qualidade já observados

- O CSV contém registros de pedidos de 2025 e do primeiro trimestre de 2026; as
  datas de entrega estimadas são históricas em relação ao momento de preparação
  desta spec.
- Há produto ativo com estoque zero (ex.: product_id 96), portanto “ativo” não
  basta para disponibilidade.
- Há nomes/descrições com marcas ou modelos divergentes (ex.: product_id 135:
  nome “Music Man”, descrição cita Fender Jazz Bass). Isso deve gerar alerta e
  não ser “corrigido” pelo LLM.
- As promoções não têm vigência temporal. O booleano de ativo não prova a
  validade atual da campanha.

O manual também precisa de testes de recuperação para:

- pagamento: §3 declara mínimo geral de R$ 100, enquanto §3.1 detalha mínimos
  diferentes por faixa (até 3x, 4–6x, 7–12x); apresentar ambas as fontes e não
  calcular elegibilidade conclusiva quando a diferença importar;
- defeito/garantia: §4.2 descreve troca em até 30 dias da compra e §8.1 declara
  garantia legal de 90 dias do recebimento. São textos sobre procedimentos/prazos
  distintos; não afirmar que um revoga o outro nem emitir conclusão jurídica;
- contato: §1.2 rotula um número como telefone/WhatsApp e §7 indica outro como
  WhatsApp principal; respostas devem preservar os rótulos e as referências, sem
  escolher qual é o número “correto”.

Esses achados precisam ser cobertos por testes de ingestão/retrieval e pelo
relatório de qualidade; não alteram os arquivos originais.
