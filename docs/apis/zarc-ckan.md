# MAPA/CKAN — descoberta de dados ZARC

## Contexto

O catálogo de dados do Ministério da Agricultura usa a API CKAN para localizar datasets do Zoneamento Agrícola de Risco Climático (ZARC).

## Viabilidade de uso

**Status: VIÁVEL PARA DESCOBERTA.** `package_search` é uma integração JSON anônima e reutilizável para localizar recursos oficiais. Ela não entrega diretamente o dado agronômico: o uso em produção só começa após selecionar o recurso correto e validar formato, schema, safra, cultura, município e versão.

## Contrato observado

Base:

```text
https://dados.agricultura.gov.br/api/3/action
```

Consulta verificada em 19/08/2026:

```http
GET /package_search?q=zarc
```

A chamada respondeu `200` com JSON sem chave de API. Esse comportamento pertence ao CKAN do MAPA e não deve ser confundido com regras de autenticação de outros portais federais.

## Uso

`package_search` descobre pacotes e recursos; não é o dataset agrícola final. O consumidor deve:

1. selecionar o pacote correto por identificador e metadados;
2. resolver o recurso publicado pelo pacote;
3. validar formato, schema, safra, cultura, município e versão;
4. preservar a URL e a data de atualização do recurso escolhido.

## Limites

- Apenas a descoberta `package_search` foi verificada nesta revisão.
- Disponibilidade anônima atual não garante ausência futura de limite de taxa.
- Janela de plantio é dado normativo/contextual; não deve ser tratada como previsão meteorológica.
