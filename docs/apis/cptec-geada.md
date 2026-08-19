# CPTEC/INPE — produtos de geada

## Contexto

A página `https://www.cptec.inpe.br/geada` serve produtos visuais de geada. Não há API JSON observada: o contrato útil é download direto de GIFs.

## Viabilidade de uso

**Status: NÃO RECOMENDADA PARA AUTOMAÇÃO NUMÉRICA.** Os arquivos responderam rapidamente e continuam úteis para conferência humana, mas entregam apenas imagens, sem leituras estruturadas. OCR ou conversão de cores criaria uma integração frágil; regras quantitativas devem usar temperatura estruturada de INMET, CEMADEN ou outra fonte com unidade e timestamp explícitos.

## Downloads

### Prognóstico WRF

```text
https://s1.cptec.inpe.br/grafico/Modelos/WRF07/geada/press{H}.gif
```

`H` assume `0`, `12`, `24`, `36`, `48`, `60` ou `72`. A página também referencia `animado.gif`.

### Temperatura mínima observada

```text
https://s1.cptec.inpe.br/grafico/Observados/portal_geada/tmin/{SIGLA}.gif
```

Foram observadas 17 praças, incluindo `SP`, `CG`, `PF` e `FL`. As interações Mais recente, 1 Dia antes e 2 Dias antes apenas trocam arquivos de imagem.

## Classificação

- prognóstico WRF: saída de modelo;
- `tmin`: temperatura mínima observada;
- formato: imagem para conferência humana;
- acesso: download público observado;
- uso numérico automático: não recomendado.

Não aplique OCR nem converta cor/classe em probabilidade. Para regras quantitativas, use temperatura mínima estruturada de estação e preserve data, unidade e procedência.

## Desempenho e disponibilidade

Na sessão de 19/08/2026, nove GIFs e a página responderam com p50 de 77 ms e máximo de 186 ms; sete recursos retornaram `200` e três foram revalidados com `304`.

O link FTP legado de índice de geada respondeu `404`. O host `agricultura.cptec.inpe.br` apresentou TLS instável na verificação; o cliente deve tratar falha de transporte explicitamente, sem rebaixar silenciosamente segurança.

## Licença

A página de conteúdo referencia CC BY-ND 3.0: atribuição obrigatória e sem obra derivada. Confirme o termo aplicável ao produto antes de redistribuir; responder por HTTP não concede licença adicional.
