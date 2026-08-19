# INPE Queimadas — downloads de focos

## Contexto

O Programa Queimadas do INPE publica arquivos de focos de incêndio para download. A superfície observada é um diretório de arquivos, não uma API de consulta JSON.

## Viabilidade de uso

**Status: VIÁVEL EM LOTE.** Os CSVs públicos têm formato apropriado para ingestão periódica e uso real fora do fluxo interativo. A integração deve descobrir o arquivo publicado, registrar checksum e validar schema e cobertura antes da carga; a listagem de diretório não oferece, por si só, versionamento ou SLA de API.

## Contrato observado

Diretório diário do Brasil:

```text
https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/diario/Brasil/
```

A listagem respondeu `200` em 19/08/2026 e disponibilizou recursos CSV. O provedor também publica formatos geoespaciais em outras áreas do catálogo.

## Regras de ingestão

1. Descobrir o arquivo pela data/escopo publicados, sem montar nomes não comprovados.
2. Baixar de forma idempotente e registrar URL, tamanho, data e checksum.
3. Validar cabeçalho, coordenadas, timestamp, satélite e cobertura antes de carregar.
4. Deduplicar pelo identificador disponível ou por chave composta documentada no arquivo.
5. Tratar a ausência de arquivo como estado distinto de “zero focos”.

## Limites

- Download público não equivale a API versionada.
- A revisão não mediu latência, retenção histórica nem frequência de publicação.
- Foco detectado por satélite não representa sozinho intensidade, área queimada ou dano agrícola.
