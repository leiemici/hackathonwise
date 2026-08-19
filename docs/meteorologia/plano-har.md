# Plano pós-HAR — validações que ainda faltam e o que não repetir

Última revisão: 19/08/2026.

Este documento responde duas perguntas: **o que ainda precisa ser validado depois das capturas** e **quando um novo HAR realmente se justifica?** O `diversas.har` cobriu INMET, ANA, NASA POWER, CPTEC e interfaces auxiliares. O `todos.har` posterior resolveu a lacuna de rede do Agritempo e revelou mapas e dados funcionais. Consulte a [auditoria consolidada](auditoria-hars-novos.md).

## Critério

HAR só se paga quando as três condições valem ao mesmo tempo:

1. A fonte é útil para a decisão agrícola (geada, seca, chuva, preço).
2. O contrato de rede **não** é observável de outro jeito — não há OpenAPI, não há CSV, não há URL estática previsível.
3. O conteúdo ainda não foi mapeado, nem aqui nem pelo [levantamento do time](https://github.com/santanalc/lettuce/tree/main/docs/research).

Falhando qualquer uma das três, HAR é retrabalho.

## Matriz de decisão

| Fonte | Capturar HAR? | Por quê |
|---|---|---|
| **Agritempo** | **Não agora** | A captura posterior comprovou 144 mapas `GET 200` e seis chamadas de dados. O que falta é validar acesso isolado, termos, legenda, unidade e estabilidade — não repetir navegação indiscriminadamente |
| INMET — avisos severos | **Não** | `diversas.har` confirmou `avisos/ativos`, consulta por geocode, previsão municipal e estação próxima. Contrato derivado registrado em [`auditoria-diversas-har.md`](auditoria-diversas-har.md) |
| CPTEC — índice de geada | **Não** | Página estática servindo GIF. O HAR mostraria só download de imagem; as URLs já estão extraídas e documentadas |
| CEMADEN | **Não** | Tem Swagger publicado. O bloqueio é credencial, e credencial não se resolve com HAR — se resolve com cadastro |
| ANA / Hidro Webservice | **Não** | OpenAPI 3.0.1 público, 24 rotas. Falta credencial OAuth, não mapeamento |
| INMET — estações e previsão | **Não** | Endpoints horários, diários, previsão municipal e catálogo já documentados pelo time |
| CPTEC — previsão municipal | **Não** | API XML e rotas de 4/7/14 dias já documentadas pelo time |
| Open-Meteo | **Não** | API pública documentada, testada pelo time |
| NASA POWER | **Não** | API REST pública, testada pelo time |
| INPE Queimadas | **Não** | CSV e KML servidos direto |
| ZARC | **Não** | CKAN do MAPA responde anônimo |
| Embrapa AgroAPI | **Não** | Fluxo OAuth2 e módulos já identificados pelo time; falta cadastro |
| SoilGrids, IBGE/SIDRA, GBIF, Wikidata | **Não** | APIs públicas já testadas pelo time |
| Guia Clima (Embrapa MS) | **Não** | Cobertura restrita a estações de Mato Grosso do Sul |
| CEPEA/ESALQ | **Não agora** | Só depois de checar licença e termo de uso. Descobrir uma chamada por HAR não a torna API pública reutilizável |
| CEAGESP, CONAB/PROHORT, CEASA/DW | **Não** | Já capturados e documentados neste repositório — ver [`../api-map.md`](../api-map.md) |

## Sobreposição com o levantamento do time

O levantamento do colega cobre a camada de **clima, solo e produção**; este repositório cobre a camada de **preço**. Há um ponto de encontro: Conab/PROHORT aparece nos dois.

A diferença importa. Lá, o registro é que Conab/PROHORT usa a API CDA do Pentaho com seleção por `dataAccessId`. Aqui, além disso, está documentado que **`doQuery` responde `401` sem sessão** e que é obrigatório carregar antes o recurso Pentaho para obter cookie válido. Quem for escrever o coletor precisa dos dois documentos: o de lá dá o endpoint, o daqui dá a ponte de sessão e os catálogos validados.

Nenhum outro item se sobrepõe.

## O que ainda validar no Agritempo

Não é necessário repetir a varredura completa do portal. A próxima etapa deve usar chamadas mínimas e controladas:

1. obter credencial por fluxo oficial novo, sem reutilizar qualquer valor da captura;
2. chamar uma rota de mapa e uma de dados sem credencial, registrando somente status, MIME e tempo;
3. repetir com credencial recém-gerada apenas se os termos permitirem integração;
4. confirmar expiração/renovação e distinguir `401`, `403`, `204`, timeout e `5xx`;
5. localizar legenda/metadados institucionais para os produtos prioritários, incluindo unidade, data-base, rodada/validade e natureza;
6. repetir uma amostra pequena para obter p95/p99 por família, sem tratar uma sessão como SLA.

Só capture outro HAR se uma interação indispensável continuar sem contrato observável por HTTP, documentação ou download público. Uma nova captura nunca deve incluir aplicativos e sessões alheios ao projeto.

### Antes de qualquer commit

`har/*.har` está no `.gitignore` deste repositório e deve continuar assim. HAR bruto carrega cookie, cabeçalho de sessão e telemetria de terceiros.

O que entra no Git é o **documento derivado**: método, caminho, parâmetros, formato da resposta, tempo de carregamento observado e armadilhas. Nunca o HAR.

## O que fazer depois das capturas

1. Escrever `docs/meteorologia/agritempo.md` no mesmo formato dos documentos de `docs/apis/`: contrato, parâmetros, granularidade, unidade, frequência de atualização, limites de data e atraso de carregamento.
2. Testar os contratos prioritários em chamada isolada e registrar somente status, MIME e latência agregada. O teste decide se o acesso é anônimo, autenticado por fluxo permitido ou inadequado à integração.
3. Atualizar a matriz de [`fontes-clima-risco.md`](fontes-clima-risco.md) quando acesso, termos e semântica estiverem confirmados.
4. Executar uma submissão mínima NASA Point e outra Regional; manter ambas como não comprovadas até resposta funcional.
5. Confirmar os nomes HTTP dos filtros ANA restantes sem contornar autenticação.

Playwright pode ser usado para navegar, aplicar filtro e observar carregamento. Não é solução de extração: a documentação e a integração final ficam em HTTP/API, download ou serviço identificado.

## HARs já recebidos

`diversas.har`, `todos.har` e `testes.har` misturam fontes estudadas com sessões privadas de outros serviços. Não os compartilhe nem tente produzir uma versão “quase sanitizada” removendo apenas cookies: URLs, corpos e cabeçalhos também podem conter dados privados. Os derivados publicáveis são [`auditoria-diversas-har.md`](auditoria-diversas-har.md) e [`auditoria-hars-novos.md`](auditoria-hars-novos.md).
