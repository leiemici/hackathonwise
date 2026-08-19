# P1 — diagnóstico da ideia

Status: `diagnosed`
Etapa executada: `step-p-01-idea-diagnose`
Data: 19/08/2026

## Objetivo público

Transformar as novas capturas HAR em um mapa técnico seguro e acionável das fontes agropecuárias e meteorológicas que tenham uso razoável por HTTP/API, preservando qualidade dos dados, desempenho, limites operacionais e segurança. O resultado publicável deve conter somente contratos e evidências derivadas; HARs brutos, cookies, tokens, dados pessoais, URLs privadas e logs não pertencem ao Git.

## Evidência disponível

- O repositório já documenta preços Conab SIAGRO/PROHORT e Ceagesp, além de fontes de clima e risco, proveniência e regras de interpretação.
- `todos.har` contém 711 entradas. A análise sanitizada encontrou 303 requisições ao serviço Agritempo da Embrapa, 129 ao portal Agritempo, 66 ao NASA POWER e 7 ao Hidroweb/SNIRH.
- No serviço Agritempo da Embrapa, 300 respostas foram `200`, uma `204`, uma `404` e uma requisição não teve status HTTP. A mediana observada foi 42 ms, p95 70 ms e o maior tempo 5,668 s.
- A captura do Agritempo comprovou famílias funcionais para estiagem, precipitação, evapotranspiração, temperaturas, geada em múltiplos horizontes, irrigação, manejo e SPI de 1 a 24 meses, em mapas nacionais e também em superfícies estaduais observadas no HAR.
- O portal Agritempo obteve token de forma transitória e as chamadas de dados usaram autenticação. A captura não prova acesso anônimo nem contrato público/versionado; nenhum valor de credencial foi persistido neste diagnóstico.
- No NASA POWER, a captura nova ainda não comprova submissões mínimas Point e Regional. Houve uma resposta `500` em uma superfície de aplicação; isso não permite concluir indisponibilidade geral da API.
- No Hidroweb/SNIRH, foram confirmadas dependências de bacia, rio, município por estado, históricos e telemetria. Ainda faltam nomes HTTP de alguns filtros de tela.
- `testes.har` reforça downloads de imagens de geada CPTEC e consultas de avisos INMET, mas não cria um contrato numérico novo.
- O pré-requisito `.neocortex/tech-debt-registry.json` não existe no worktree. A ausência foi verificada antes do diagnóstico; nenhuma dívida técnica foi inventada para substituí-lo.

## Diagnóstico

A oportunidade imediata é documentar e validar o Agritempo como fonte complementar de risco agrícola. A captura é funcionalmente rica e cobre as decisões prioritárias do projeto — geada, seca, chuva, temperatura e irrigação — com latência típica adequada para consulta, mas com cauda longa que exige timeout, cache e carregamento assíncrono.

O Agritempo não deve ser chamado de API aberta neste estágio. O fluxo observado depende de token emitido pelo portal, e o HAR não demonstra documentação pública, SLA, licença de integração nem estabilidade do contrato. O caminho correto é descrever a superfície como endpoint interno oficial observado e executar testes isolados, com sessão nova e sem reutilizar segredo capturado, antes de definir a classificação final.

NASA POWER e ANA permanecem úteis, porém não devem ampliar o primeiro incremento sem evidência adicional. Para NASA, Point/Regional precisam de uma submissão mínima real. Para ANA, os filtros restantes precisam ter seus nomes de query comprovados. Imagens CPTEC são adequadas para conferência humana, não como entrada numérica primária.

## Recorte recomendado para a sequência imediata

1. Produzir um documento específico do Agritempo com famílias de produto, método, caminho lógico, parâmetros não sensíveis, formato, granularidade, unidade, data/validade e comportamento de erro.
2. Testar os endpoints com token recém-gerado pelo fluxo oficial e, separadamente, sem token; registrar somente códigos, tipos de resposta e tempos agregados.
3. Implementar um consumidor HTTP experimental com segredo apenas em memória, timeout, retry com backoff, cache, limite de concorrência e circuit breaker. Ele não deve depender de Playwright em produção.
4. Tratar mapas/imagens como produto visual e respostas estruturadas como dados; não aplicar OCR ou inferir probabilidade a partir de cor, ícone ou classe cartográfica.
5. Deixar NASA Point/Regional e filtros ANA restantes como validações posteriores e independentes, sem bloquear o primeiro incremento Agritempo.

## Requisitos de qualidade e desempenho

- Nunca versionar HAR, cookie, token, cabeçalho de autenticação, PII, URL privada ou resposta bruta sensível.
- Registrar fonte, produto, unidade, área, data de referência, rodada/validade, instante de coleta e natureza (`observado`, `previsto`, `alerta` ou `climatologia`).
- Preservar `null` como ausência e não converter mapa/categoria em percentual de confiança.
- Definir timeout acima da cauda observada, com orçamento total explícito; não usar somente a mediana como referência.
- Servir consultas interativas a partir de cache quando a fonte ou payload for lento; processar mapas nacionais e séries extensas fora do caminho síncrono.
- Coletar métricas por família: sucesso HTTP, latência p50/p95/p99, tamanho, idade do dado, cache hit e falhas de autenticação.
- Exibir origem, data e aviso de defasagem no produto final.
- Aplicar minimização de dados e redigir logs; parâmetros transitórios de autenticação não podem aparecer em telemetria.

## Riscos e decisões pendentes

| Risco | Impacto | Tratamento proposto |
|---|---|---|
| Token do portal não destinado a integração de terceiros | quebra ou uso incompatível com termos | validar documentação/licença e encapsular o adaptador |
| Contrato interno muda sem versionamento | falhas silenciosas | schema validation, monitoramento e circuit breaker |
| Pico de latência observado | tela lenta e timeout | cache, assíncrono, retry limitado e orçamento de tempo |
| Semântica/unidade não comprovada em todos os produtos | decisão agrícola incorreta | bloquear publicação do campo até validar metadados |
| Mistura de previsto, observado e climatologia | interpretação errada | tipos separados no schema e na interface |
| HARs misturam tráfego privado | vazamento de segredo/PII | manter ignore, nunca publicar bruto e revisar staging |

## Critérios para avançar à definição

- Documento Agritempo derivado sem material sensível e com cada afirmação ligada a evidência observável.
- Classificação de acesso decidida por testes isolados, sem reutilização de credenciais do HAR.
- Lista de produtos priorizados com unidade, data/validade e natureza confirmadas.
- Estratégia de desempenho com timeout, cache, backoff e métricas cobrindo o outlier observado.
- Verificação de que `git status` não inclui `.har`, `.zip` ou `.neocortex/`.
- Pendências NASA/ANA mantidas explícitas, sem apresentá-las como contratos concluídos.

## Fora desta etapa

Este diagnóstico não implementa o consumidor, não executa etapas de definição, arquitetura ou decomposição, não cria commit e não publica alterações.
