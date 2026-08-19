# Project Memory

Última atualização: 19/08/2026.

## Leis permanentes

- HARs são evidência local sensível: nunca versionar, compartilhar ou copiar conteúdo bruto para documentação, fixtures, logs ou prompts.
- Não persistir cookies, tokens, cabeçalhos de autenticação, PII ou URLs privadas. Publicar somente contratos e métricas sanitizados.
- Playwright pode apoiar descoberta e validação, mas integrações públicas e de produção devem usar HTTP/API, download ou serviço identificado.
- Diferenciar API aberta anônima, API documentada com credencial, download público e endpoint interno de portal.
- Preservar proveniência, unidade, data/validade e natureza do dado; `null`/`no_data` nunca equivalem a zero.
- Preservar WIP alheio e revisar o staging antes de qualquer entrega Git.

## Contexto ativo

P1 transforma os HARs novos em documentação e integração agroclimática segura, priorizando Agritempo/Embrapa e mantendo ANA/NASA limitados à evidência comprovada. Agritempo foi observado com mapas autenticados e respostas JSON; não está classificado como API aberta. NASA Global é batch científico, e Point/Regional seguem pendentes. ANA deve preferir o contrato documentado/OAuth quando funcionalmente equivalente ao endpoint interno.

Checkpoint P1.01: auditoria e QA locais concluídos em 19/08/2026. O derivado canônico é [`docs/meteorologia/auditoria-hars-novos.md`](docs/meteorologia/auditoria-hars-novos.md), com reconciliação histórica, classificação de utilidade e métricas agregadas. As evidências do gate estão em [`docs/stories/P1.01-validation.md`](docs/stories/P1.01-validation.md) e [`docs/stories/P1.01-qa.md`](docs/stories/P1.01-qa.md). HARs, ZIPs e `.neocortex/` permanecem fora do Git. O próximo trabalho funcional é P1.02: validar acesso, termos e contrato Agritempo isoladamente, sem reutilizar credencial capturada. A entrega remota ainda não está comprovada e o GitHub CLI local não possui autenticação.

Artefato canônico do épico: [`docs/epics/epic-P1.md`](docs/epics/epic-P1.md).

Stories planejadas:

- [`P1.01`](docs/stories/P1.01.story.md) — auditoria sanitizada dos HARs novos; QA local aprovado;
- [`P1.02`](docs/stories/P1.02.story.md) — contratos, autenticação e testes isolados Agritempo;
- [`P1.03`](docs/stories/P1.03.story.md) — integração experimental Agritempo;
- [`P1.04`](docs/stories/P1.04.story.md) — semântica, qualidade e resiliência;
- [`P1.05`](docs/stories/P1.05.story.md) — lacunas ANA e NASA;
- [`P1.06`](docs/stories/P1.06.story.md) — validação e entrega GitHub segura.

Diagnóstico e pesquisa de origem permanecem em [`docs/epics/P1-idea-diagnose.md`](docs/epics/P1-idea-diagnose.md) e [`docs/epics/P1-idea-research.md`](docs/epics/P1-idea-research.md). Detalhes, contratos, dependências e critérios de aceitação devem ser lidos nos artefatos referenciados, não duplicados nesta memória.
