# Regras determinísticas — espelho executável do handoff

`scripts/domain_rules.py` implementa as funções que o handoff define como não delegáveis ao modelo de linguagem: elegibilidade de cultura, normalização de área, economia do plano e validade temporal do snapshot.

`scripts/test_acceptance.py` executa os fixtures de aceite do handoff. **25 checks, todos verdes em 19/08/2026.**

```bash
python3 scripts/test_acceptance.py
```

## Cobertura dos fixtures

| Check do handoff | Estado |
|---|---|
| `explore` em 19/08/2026 com aspersão retorna alface antes de repolho | verde |
| Couve excluída pela janela de plantio | verde |
| Alface e repolho marcados condicionais (cultivar de verão) | verde |
| Sem irrigação não elege vencedora | verde |
| 1.000 m² e 0,1 ha normalizam para a mesma área e o mesmo resultado | verde |
| Cenário simulado: 900 kg, R$ 3.600, R$ 2.940, R$ 2,94/kg, R$ 940 | verde |
| Plantio em +8 dias não usa CPTEC como previsão | verde |
| Snapshot vencido retorna `unavailable`/`unknown`, não nível baixo | verde |
| Área fora de 0–50.000 m² falha fechado | verde |
| `evaluate` cobre as três culturas separadamente | verde |
| Mesma entrada produz a mesma saída em 10 execuções | verde |

## Decisões de implementação

**Dinheiro em centavos inteiros, nunca float.** O cenário do handoff (R$ 2,94/kg colhido) não fecha em ponto flutuante. `domain_rules.py` usa `Decimal` com `ROUND_HALF_UP` e converte para centavos antes de qualquer soma.

**Área normalizada para inteiro em m².** `1000 m²` e `0,1 ha` convergem para a mesma representação antes de qualquer cálculo, o que garante o fixture de equivalência.

**Ordenação por menor início de colheita, desempate por volume regional FGV.** Em 19/08 a alface (60–80 dias) precede o repolho (85–90 dias) pela regra, não por juízo agronômico. O campo `motivoDestaque` carrega essa ressalva no contrato de saída.

**Falha fechada em toda fronteira.** Área inválida, ausência de janela compatível e snapshot vencido retornam erro tipado ou `unknown`. Nenhum caminho devolve um nível de risco baixo por omissão de dado.

## Consequência da janela de colheita

Registrada aqui porque afeta a tela de risco inteira:

| Cultura | Plantio | Colheita |
|---|---|---|
| Alface (cultivar de verão) | 19/08/2026 | 18/10 a 07/11/2026 |
| Repolho (cultivar de verão) | 19/08/2026 | 12/11 a 17/11/2026 |
| Couve | não elegível na janela | — |

A previsão mais longa disponível alcança 02/09/2026. Nenhum dia de colheita é coberto por previsão. O risco climático do ciclo é climatologia — e a interface deve dizer isso.
