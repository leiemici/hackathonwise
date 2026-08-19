# Ceagesp — Cotações da Capital

## Contexto

Preços de venda no atacado do Entreposto da Capital (ETSP), pesquisados junto aos permissionários. Não são preços pagos ao produtor.

Cada linha possui produto, classificação, unidade/peso, preço menor, preço comum (mais praticado), preço maior e fator de quilo.

A [página oficial da Ceagesp](https://ceagesp.gov.br/cotacoes/) informa que os valores representam preços de venda no atacado em transações dos permissionários com estabelecimentos compradores. A pesquisa utiliza quantidades recebidas e preços fornecidos pelos comerciantes participantes. Não representa preço pago ao produtor.

## Viabilidade de uso

**Status:** `VIÁVEL COM CONDIÇÕES`.

O POST anônimo e o tempo observado permitem uso real. A resposta, porém, é HTML e exige parser, calendário de datas disponíveis e validação da tabela; `200` sozinho não representa sucesso de negócio.

## Contrato HTTP

```http
POST https://ceagesp.gov.br/cotacoes
Content-Type: application/x-www-form-urlencoded

cot_grupo=LEGUMES&cot_data=12%2F08%2F2026
```

O endpoint respondeu diretamente, sem sessão, com `HTTP 200` e `Content-Type: text/html; charset=UTF-8`. Portanto é acessível anonimamente, mas não é uma API JSON formal.

## Categorias

Valores observados para `cot_grupo`:

- `DIVERSOS`
- `FLORES`
- `FRUTAS`
- `LEGUMES`
- `ORGÂNICOS`
- `PESCADOS`
- `VERDURAS`

## Regra de datas

`cot_data` usa `DD/MM/AAAA`. A interface declara data anterior ao dia corrente, sem finais de semana, e divulgação normalmente às segundas, quartas e sextas-feiras.

O limite efetivo é mais restrito: a página entrega um mapa `categoria → datas disponíveis`, usado para habilitar somente dias que realmente possuem boletim. Na observação de 19/08/2026:

| Categoria | Datas disponíveis expostas |
|---|---|
| `DIVERSOS`, `FRUTAS`, `LEGUMES`, `PESCADOS`, `VERDURAS` | 05, 07, 10, 12, 14 e 17/08/2026 |
| `FLORES` | 05, 07, 12 e 14/08/2026 |
| `ORGÂNICOS` | nenhuma (`null`) |

Consequências para o coletor:

- Não assumir que todo dia útil tem cotação.
- Não assumir que todas as categorias compartilham as mesmas datas.
- Descobrir primeiro a lista de datas exposta pela página ou manter um calendário coletado.
- Um POST com data indisponível retorna `200`, mas sem tabela de cotação; status HTTP sozinho não indica sucesso de negócio.
- O calendário exposto é uma janela recente, não um endpoint histórico completo comprovado.

## Resposta HTML

Quando há dados, a primeira tabela contém:

```text
Produto | Classificação | Uni/Peso | Menor | Comum | Maior | Quilo
```

Preços usam vírgula decimal e devem ser convertidos com locale `pt-BR`. O cabeçalho da tabela repete a categoria e a data solicitadas.

Interpretação:

- `Menor`: limite inferior observado na pesquisa.
- `Comum`: valor mais praticado; é uma medida de moda, não média aritmética.
- `Maior`: limite superior observado.
- A descrição institucional também chama o resultado divulgado de média calculada com base em quantidades recebidas e preços informados. Como a fórmula detalhada não está exposta no contrato HTTP, não reconstruir uma “média oficial” usando apenas `Menor`, `Comum` e `Maior`.
- Nenhum campo representa probabilidade, previsão ou preço garantido de uma negociação futura.

Quando não há dados, a resposta mantém a página de consulta e não inclui a tabela de resultados. Validação recomendada:

1. exigir uma tabela cujo cabeçalho contenha `Produto`, `Menor`, `Comum` e `Maior`;
2. conferir categoria e data devolvidas no cabeçalho;
3. só então aceitar as linhas.

## Desempenho observado

Os três POSTs do HAR levaram aproximadamente 684–801 ms e retornaram 52–55 KB comprimidos na captura. Uma consulta direta produziu cerca de 230 KB de HTML descomprimido. Timeout de 10–15 s é suficiente como margem inicial, com retry apenas para falhas transitórias.

## Relação com PROHORT

A Ceagesp `/cotacoes` detalha classificação e faixa menor/comum/maior da capital. O PROHORT fornece uma matriz comparativa de preços médios entre diversas Ceasas, inclusive unidades CEAGESP, e série diária. São fontes complementares; igualdade de nome do produto não implica mesma classificação, unidade, metodologia ou data.
