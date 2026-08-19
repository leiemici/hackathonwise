# Epic P1 — APIs agroclimáticas funcionais a partir de HARs sanitizados

Status: `generated`
Origem: `docs/epics/P1-idea-diagnose.md` e `docs/epics/P1-idea-research.md`
Data: 19/08/2026

## Feature Spec Summary

### Problema

As novas capturas de rede ampliam significativamente as fontes úteis ao projeto, sobretudo Agritempo/Embrapa, mas misturam contratos funcionais com autenticação transitória, imagens, respostas JSON, downloads científicos e tráfego privado. Sem uma derivação sanitizada e contratos explícitos, há risco de publicar segredos, classificar endpoint interno como API aberta, bloquear a interface em fontes lentas ou interpretar incorretamente geada, chuva, seca e temperatura.

### Objetivo

Entregar documentação e integração experimental responsável das fontes HTTP razoáveis para a sequência imediata, priorizando Agritempo e preservando qualidade, semântica, desempenho, limites operacionais e segurança. Resolver ou delimitar as lacunas ANA/NASA e preparar entrega GitHub verificável sem versionar HARs, credenciais ou PII.

### Escopo

- auditar de forma sanitizada todos os HARs novos relevantes (`todos.har` e `testes.har`) e reconciliar descobertas com `diversas.har` e documentos existentes;
- documentar contratos Agritempo de mapas e dados, seus códigos de produto, semântica confirmada, autenticação e comportamento `204`/falhas;
- testar o acesso Agritempo isoladamente, sem reutilizar segredo do HAR, e registrar apenas evidência pública-segura;
- implementar adaptadores HTTP separados para imagem e JSON se o acesso oficial permitir; caso contrário, entregar o contrato e uma barreira explícita de configuração;
- aplicar schema validation, cache, timeout, retry limitado, circuit breaker, observabilidade redigida e estados de erro normalizados;
- executar submissões mínimas para lacunas ANA e NASA, sem transformar ausência de evidência em contrato;
- validar documentação, testes, staging sensível e preparar commit/push/PR ou push direto conforme a política do repositório.

### Fora do escopo

- publicar ou sanitizar parcialmente HAR bruto;
- contornar autenticação, CAPTCHA, licença ou limite de uso;
- usar Playwright como cliente de produção;
- extrair valores de imagens por OCR;
- converter cor, ícone, alerta ou classe em percentual de confiança;
- prometer SLA de terceiros;
- implementar recomendação agronômica automática sem metodologia validada.

### Stories

| ID | Título | Dependências | Resultado |
|---|---|---|---|
| P1.01 | Consolidar auditoria sanitizada dos HARs novos | nenhuma | inventário público-seguro e lacunas reconciliadas |
| P1.02 | Formalizar contratos e autenticação Agritempo | P1.01 | contrato documentado e testes isolados |
| P1.03 | Implementar integração experimental Agritempo | P1.02 | adaptadores de imagem/JSON com segredo em memória |
| P1.04 | Garantir semântica, qualidade e resiliência | P1.03 | estados, métricas, cache e testes de falha |
| P1.05 | Fechar ou delimitar lacunas ANA e NASA | P1.01 | contratos mínimos comprovados ou pendências explícitas |
| P1.06 | Validar e entregar no GitHub com segurança | P1.02, P1.04, P1.05 | gates verdes e entrega sem material sensível |

## Architecture Spec Summary

### Contexto atual

O repositório é predominantemente documental e não possui framework de aplicação, suíte de testes ou linguagem de runtime canônica definida. A integração deve respeitar essa realidade: P1.02 define o contrato; P1.03 só introduz código com estrutura mínima, ferramenta e testes coerentes com uma decisão registrada.

### Arquitetura alvo

```text
fontes oficiais
  -> adaptadores por contrato
      -> mapa/imagem
      -> JSON estruturado
      -> arquivo científico assíncrono
  -> normalização semântica
  -> cache e políticas de resiliência
  -> superfície interna do produto [TBD]
```

Princípios:

- autenticação encapsulada por fonte e mantida apenas em memória;
- contratos separados para imagem, JSON, paginação e NetCDF;
- normalização preserva `observed`, `forecast`, `alert`, `climatology` e `no_data`;
- fonte lenta/pesada não participa do caminho síncrono;
- logs registram identificadores lógicos e métricas, nunca cabeçalhos, query completa ou corpo sensível;
- schema drift falha de forma explícita.

### Componentes previstos

| Componente | Responsabilidade | Estado |
|---|---|---|
| auditor sanitizado | agregar host público, rota lógica, status, tipo, tamanho e latência | especificado em P1.01 |
| cliente de credencial Agritempo | obter/renovar credencial pelo fluxo permitido, sem persistência | [TBD] após validação de termos |
| adaptador Agritempo Map | obter PNG/JPEG/GIF por produto/área | P1.03 |
| adaptador Agritempo Data | obter estação, clima, estatística e gráfico | P1.03 |
| normalizador | validar schema e semântica temporal/unidade | P1.04 |
| cache/circuit breaker | proteger interface e upstream | P1.04 |
| job ANA/NASA | consultas paginadas ou downloads científicos | [TBD] após P1.05 |
| API/UI consumidora | exposição ao produto final | [N/A] neste épico se ausente no codebase |

## Contract Inventory

| ID | Fonte/contrato | Forma | Acesso observado | Uso em P1 |
|---|---|---|---|---|
| C-P1-01 | `/agritempo-mapas/v1/diario/nacional/{produto}` | `GET` PNG | autorização transitória | mapa nacional |
| C-P1-02 | `/agritempo-mapas/v1/diario/estadual/{uf}/{produto}` | `GET` PNG | autorização transitória | mapa estadual |
| C-P1-03 | `/agritempo-dados/v1/estacao` | `GET` JSON; `idMunicipio`, `uf` | autorização transitória | descoberta de estação |
| C-P1-04 | `/agritempo-dados/v1/clima/{idEstacao}` | `GET` JSON; `dataInicial`, `dataFinal` | autorização transitória | série climática |
| C-P1-05 | `/agritempo-dados/v1/estatisticas-avancadas/{idEstacao}` | `GET` JSON | autorização transitória | agregação validada |
| C-P1-06 | `/agritempo-dados/v1/graficos/estacao/{id}/{inicio}/{fim}` | `GET` JSON ou `204` | autorização transitória | gráfico/estado sem dados |
| C-P1-07 | Hidroweb históricos/telemetria | `GET` JSON paginado | autorização observada | validação/fallback, não núcleo |
| C-P1-08 | ANA Hidro Webservice | OpenAPI/OAuth | documentado, credencial necessária | preferência para integração ANA |
| C-P1-09 | NASA Global zones | `GET` NetCDF | funcional observado | job batch posterior |
| C-P1-10 | NASA Point/Regional | [TBD] | não comprovado no HAR | bloqueado até teste mínimo |
| C-P1-11 | INMET avisos/previsão/estação | `GET` JSON | anônimo observado | complemento estruturado existente |
| C-P1-12 | CPTEC geada | download GIF | público observado | conferência visual somente |

Exemplos de IDs preservados da evidência incluem `GEAD48ABC`, `GEAD120DEF`, `PREC24`, `TMIN96`, `SPI01` e `SPI24`. São códigos de produto, não unidade ou probabilidade.

## ADR / NFR Notes

### ADRs

- ADR-P1-01 — separar adaptadores de imagem, JSON e arquivos científicos: `proposed`.
- ADR-P1-02 — não classificar Agritempo como API aberta até validar acesso e termos: `accepted`.
- ADR-P1-03 — preferir contrato ANA documentado/OAuth ao endpoint interno quando houver equivalência: `proposed`.
- ADR-P1-04 — manter NASA fora do caminho síncrono: `accepted`.
- ADR-P1-05 — linguagem, pacote e interface pública do código experimental: `[TBD]` em P1.03, após inspeção do estado físico.

### NFRs

- Segurança: zero segredo/PII em Git, logs, fixtures e mensagens de erro.
- Privacidade: armazenar somente metadados mínimos e evidência agregada.
- Desempenho: metas finais derivadas de repetição; candidatos iniciais constam na pesquisa.
- Resiliência: timeout por perfil, retry apenas transitório/idempotente, circuit breaker e cache stale explícito.
- Qualidade: schema validation, unidade/data/validade obrigatórias e `null` preservado.
- Observabilidade: status, latência p50/p95/p99, tamanho, idade, cache hit, `no_data`, autenticação e schema drift.
- Acessibilidade: `[N/A]` para documentação/adaptadores; qualquer UI futura deve seguir o padrão do produto.
- Compatibilidade: `[TBD]` até a escolha do runtime em P1.03.
- Licença: bloquear consumo persistente se termos de reutilização não forem confirmados.

## Traceability

| Requisito | Origem | Story | Evidência de conclusão |
|---|---|---|---|
| analisar HARs novos sem vazamento | objetivo + diagnóstico | P1.01 | relatório agregado, scanner e staging limpo |
| priorizar Agritempo funcional | diagnóstico/pesquisa | P1.02–P1.04 | contrato, testes isolados e adaptadores |
| autenticação responsável | pesquisa | P1.02–P1.04 | testes sem segredo capturado e logs redigidos |
| preservar semântica agrícola | diagnóstico | P1.02, P1.04 | catálogo com unidade/natureza/data e testes |
| tratar latência e falhas | pesquisa | P1.04 | testes de timeout/retry/cache/circuit breaker |
| resolver lacunas ANA/NASA | objetivo/pesquisa | P1.05 | chamadas mínimas `200` ou bloqueios documentados |
| não versionar HAR/secrets/PII | objetivo | todas; gate P1.06 | `git status`, ignore e scanner |
| entregar no GitHub | objetivo | P1.06 | commit/push/PR verificados e URL pública segura |

## Definition of Done

- todas as stories obrigatórias aceitas ou uma pendência externa explicitamente aprovada pelo operador;
- contratos e exemplos não contêm valores sensíveis;
- testes proporcionais ao código introduzido passam;
- links internos e JSON/documentos estruturados validam;
- staging não contém `.har`, `.zip`, `.neocortex/`, credencial ou PII;
- alterações alheias no worktree foram preservadas;
- entrega GitHub verificada sem afirmar sucesso antes do push/PR real.
