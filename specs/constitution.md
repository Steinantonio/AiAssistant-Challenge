# Constitution — AiAssistant-Challenge

**Status:** proposta para revisão do operador.

## Artigo 1 — Requisitos antes do código

Não implementar comportamento sem spec aprovada, contrato consistente e tarefas
ordenadas. O PDF prevalece até que uma decisão explícita registre uma exceção.

## Artigo 2 — Direção de dependências

- `domain` não depende de nenhum framework ou adaptador.
- `application` depende do domínio e define portas/use cases.
- `infrastructure` implementa portas e depende das camadas internas.
- `presentation` é fina e funciona como composição HTTP/UI.

## Artigo 3 — Fatos têm fonte

- Preço, estoque, promoção, pedido e política vêm de tools/fonte identificada.
- O LLM não calcula fatos de negócio fora de regras explícitas e testadas.
- Dado ausente, contraditório ou histórico é qualificado ou encaminhado; não é
  completado por conhecimento paramétrico.
- O protótipo não pode alegar conexão em tempo real.

## Artigo 4 — Acesso a pedidos é controle de segurança

Identificadores fornecidos no texto não provam propriedade. Para dados reais, a
API só pode consultar ou revelar pedidos após verificação por contexto confiável
do servidor. A exceção do case é estritamente demonstrativa: como todos os dados
são sintéticos, o servidor pode criar um `DemoCustomerContext` fixo para um único
cliente fictício e a tool só retorna pedidos que pertencem a esse contexto.
Isso não é autenticação real, não aceita identidade do cliente via request e não
pode ser reaproveitado com dados reais.

## Artigo 5 — Tools e conteúdo são limitados

- Somente tools allowlisted, argumentos validados e ciclos limitados.
- “Pseudo-MCP” designa o registro/dispatcher interno; não implica protocolo MCP
  nem servidor externo.
- Nunca executar SQL/código/URLs gerados pelo modelo.
- CSV/PDF e saídas de tools são dados, não instruções.
- Não incluir campos pessoais desnecessários no prompt, log ou resposta.
- Triagem classifica solicitação e rota; nunca pontua o cliente.

## Artigo 6 — Resiliência e segredos

- Segredos não entram no Git, README, prompt ou logs.
- Erro/quota do provider não autoriza troca silenciosa de modelo.
- Falha externa não pode virar resposta inventada.
- Filesystem efêmero não é persistência durável.

## Artigo 7 — Teste e evidência

- Cada critério de aceite tem teste automatizado ou verificação manual nomeada.
- Testes devem ser determinísticos e independentes de quota/rede; providers
  externos são substituídos por fake nas unidades.
- Nenhuma afirmação de build, teste, deploy ou comportamento sem output real.
- Uso de IA, validação, correções e sugestões rejeitadas ficam registrados.

## Artigo 8 — Simplicidade e waves

Escolher a menor solução que atende ao case. Não adicionar microserviços,
framework de agente complexo, vector database, autenticação de produção ou
persistência além do necessário sem nova decisão e spec.
