# Constitution — AiAssistant-Challenge

**Versão:** 3. **Status:** aprovada com a SPEC-001 em 29/11/2026.

## Artigo 1 — Requisitos antes do código

Não implementar comportamento sem spec aprovada, contrato consistente e tarefas
ordenadas. O PDF do enunciado prevalece até que uma decisão explícita registre uma
exceção.

## Artigo 2 — Direção de dependências

- `domain` não depende de nenhum framework ou adaptador.
- `application` depende do domínio e define portas e casos de uso.
- `infrastructure` implementa portas e depende das camadas internas.
- `presentation` é fina e compõe a aplicação (CLI; API e UI como extra).

## Artigo 3 — Fatos têm fonte

- Preço, estoque, promoção, pedido e política vêm de tools ou fonte
  identificada.
- O LLM não calcula fatos de negócio; cálculos permitidos são do servidor, com
  regra explícita e testada.
- Dado ausente, contraditório ou histórico é qualificado ou encaminhado; não é
  completado por conhecimento do modelo.
- Correções e acréscimos de dados são explícitos, versionados e justificados; os
  arquivos originais não são editados.
- O protótipo não pode alegar conexão em tempo real.

## Artigo 4 — Acesso a pedidos é controle de segurança

Identificadores fornecidos no texto não provam propriedade. Para dados reais, só
se revela pedido após verificação por contexto confiável do servidor. A exceção
do case é demonstrativa: como os dados são fictícios, quem inicia a aplicação
escolhe um `DemoCustomerContext`, e a tool só retorna pedidos desse cliente. A
conversa não pode alterá-lo.

Exceção da demo web (SPEC-003): o servidor define uma lista fechada de personas
fictícias; quem visita escolhe uma ao iniciar a conversa, e o navegador envia só a
chave dela, nunca um ID de cliente. A persona fica presa à conversa.

 Isso não é autenticação real e não pode ser usado com
dados reais.

## Artigo 5 — Tools, conteúdo e decisões são limitados

- Somente tools allowlisted, argumentos validados e ciclos limitados.
- Nunca executar SQL, código ou URL gerados pelo modelo.
- CSV, PDF, mensagens e saídas de tools são dados, não instruções.
- Não incluir dado pessoal desnecessário no prompt, log ou resposta.
- Fontes e encaminhamento são montados pelo servidor. Nenhuma regra pontua ou
  perfila o cliente.

## Artigo 6 — Resiliência e segredos

- Segredos não entram no Git, README, prompt ou logs.
- Erro ou cota do provedor não autoriza troca silenciosa de modelo.
- Falha externa não pode virar resposta inventada.
- Nada em memória ou filesystem efêmero é apresentado como persistência.

## Artigo 7 — Teste e evidência

- Cada critério de aceite tem teste automatizado, caso de avaliação ou
  verificação manual nomeada.
- Testes são determinísticos e independem de rede e cota; o provedor é
  substituído por um falso.
- Comportamento do modelo só é afirmado com resultado de avaliação real.
- Nenhuma afirmação de teste, deploy ou comportamento sem saída observada.
- Uso de IA, validação, correções e sugestões rejeitadas ficam registrados.

## Artigo 8 — Simplicidade e waves

Escolher a menor solução que atende ao case. Não adicionar microserviço,
framework de agentes, banco, autenticação de produção ou persistência sem nova
decisão e spec. Entregáveis obrigatórios vêm antes de extras.
