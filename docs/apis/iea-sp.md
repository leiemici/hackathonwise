# IEA-SP — preços e levantamento subjetivo

## Contexto

O portal do Instituto de Economia Agrícola de São Paulo expôs três consultas HTTP. Elas retornam HTML e dependem do estado da página; não são APIs JSON públicas.

Base observada: `https://infoiea.agricultura.sp.gov.br`.

## Viabilidade de uso

**Status: BAIXA PRIORIDADE / FRÁGIL.** As consultas funcionaram, mas todas retornam HTML e dependem de token, cookies ou estado ASP.NET. O custo de manutenção é alto em comparação com uma fonte estruturada. Usar somente quando o indicador específico do IEA-SP for requisito do produto e não houver contrato equivalente; cada coleta deve abrir sessão nova e validar campos ocultos, opções e tabela resultante.

## Contratos observados

| Método e rota | Contexto | Resposta |
|---|---|---|
| `POST /BancoDeDados/PrecosDiarios/Recebidos` | preços diários recebidos por produto, EDR e intervalo | HTML parcial |
| `POST /nia1/precos_medios.aspx` | preços médios por produto e período mensal | página ASP.NET |
| `POST /nia1/subjetiva.aspx` | levantamento subjetivo por produto, ano, região e saída | página ASP.NET |

### Preços diários recebidos

Parâmetros lógicos observados:

- `produtos`;
- `edrs`;
- `startDate` e `endDate`;
- `pageNumber`;
- `X-Requested-With`;
- `__RequestVerificationToken` transitório.

A interface ofereceu 52 produtos, 41 EDRs e o total do Estado de São Paulo. O token anti-CSRF precisa vir de uma sessão nova; não deve ser fixado nem recuperado de HAR.

### Preços médios e levantamento subjetivo

As páginas ASP.NET dependem de `__VIEWSTATE`, `__VIEWSTATEGENERATOR`, `__EVENTTARGET` e campos de formulário. Os controles observados incluem:

- preços médios: 102 produtos e período mensal;
- levantamento subjetivo: 120 produtos, intervalo anual, níveis Estado/RA/EDR, regiões e formato de saída.

Esses parâmetros são estado de interface, não contrato estável. O cliente precisa carregar a página, conservar cookies/campos ocultos e submeter somente opções presentes no formulário atual.

## Desempenho observado

Medições da sessão de 19/08/2026:

| Rota | n | Status | Latência | Tamanho de resposta |
|---|---:|---|---:|---:|
| `/BancoDeDados/PrecosDiarios/Recebidos` | 2 | `200` | 130–159 ms | 9.063–9.074 B |
| `/nia1/precos_medios.aspx` | 2 | `200` | 35–43 ms | 46.973–48.347 B |
| `/nia1/subjetiva.aspx` | 10 | `200` | 28–361 ms | 77.830–161.393 B |

## Semântica e limites

- “Preço recebido pelo produtor”, “preço médio” e preço atacadista PROHORT/Ceagesp são medidas diferentes.
- Os campos de saída do levantamento subjetivo não devem receber semântica inferida sem a legenda/metodologia institucional.
- `200` confirma a resposta HTML, não a presença de linhas válidas.
- Mudanças de controles, `VIEWSTATE` e tokens podem quebrar o coletor sem alteração de URL.
