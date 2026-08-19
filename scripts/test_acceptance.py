# -*- coding: utf-8 -*-
"""Fixtures/checks obrigatorios do handoff, executaveis."""
import datetime
from decimal import Decimal as D
from domain_rules import *

ok=0; fail=0
def check(nome, cond, detalhe=""):
    global ok, fail
    if cond: ok+=1;  print(f"  \033[32mPASS\033[0m  {nome}" + (f"  \033[90m{detalhe}\033[0m" if detalhe else ""))
    else:    fail+=1; print(f"  \033[31mFAIL\033[0m  {nome}  \033[31m{detalhe}\033[0m")

HOJE = datetime.date(2026,8,19)
print("\n\033[1m1) explore 19/08/2026 + aspersao: alface antes de repolho, couve excluida\033[0m")
r = explorar(1000, HOJE, "aspersao")
ids = [o["cropId"] for o in r["opcoes"]]
check("alface vem antes de repolho", ids[:2]==["alface","repolho"], f"ordem={ids}")
check("couve excluida pela janela", [e["cropId"] for e in r["excluidas"]]==["couve"],
      f"motivo={r['excluidas'][0]['motivo'] if r['excluidas'] else '-'}")
check("alface e repolho marcados condicionais (cultivar de verao)",
      all(o["status"]=="conditional" for o in r["opcoes"]),
      f"{[(o['cropId'],o['status']) for o in r['opcoes']]}")
check("aviso de rotacao entre familias NAO dispara (so 1 brassica compativel)",
      "brassicas_nao_compoem_rotacao_entre_familias" not in r["avisos"], f"avisos={r['avisos']}")
check("pendencias de solo/agua presentes", set(["analise_solo","analise_agua","vazao_outorga"])<=set(r["pendencias"]))
print(f"   \033[90mcolheita alface {r['opcoes'][0]['colheitaInicio']:%d/%m} | repolho {r['opcoes'][1]['colheitaInicio']:%d/%m}\033[0m")

print("\n\033[1m2) sem irrigacao nao elege vencedora\033[0m")
r2 = explorar(1000, HOJE, "none")
check("vencedora e None", r2["vencedora"] is None, f"vencedora={r2['vencedora']}")
check("todas viram conditional", all(o["status"]=="conditional" for o in r2["opcoes"]))

print("\n\033[1m3) 1.000 m2 e 0,1 ha normalizam para a mesma area e mesmo resultado\033[0m")
a1=normalizar_area(1000,"m2"); a2=normalizar_area(0.1,"ha")
check("mesma area em m2", a1==a2==1000, f"{a1} vs {a2}")
check("mesmo plano", explorar(a1,HOJE,"aspersao")["opcoes"][0]["cropId"]==
                     explorar(a2,HOJE,"aspersao")["opcoes"][0]["cropId"])

print("\n\033[1m4) cenario economico simulado bate exatamente\033[0m")
e = economia(area_m2=1000, qtd_colhida_kg=1000, perda_pct=10, preco_atacado_kg=4.00,
             comissao_pct=10, embalagem=100, frete=200, outras=0, investimento=2000)
check("900 kg vendaveis",            e["quantidadeVendavelKg"]==D("900.0"), str(e["quantidadeVendavelKg"]))
check("R$ 3.600,00 bruto",           e["receitaBruta"]==D("3600"),          f"R$ {e['receitaBruta']}")
check("R$ 2.940,00 liquido do canal",e["receitaLiquidaCanal"]==D("2940"),   f"R$ {e['receitaLiquidaCanal']}")
check("R$ 2,94 por kg colhido",      e["precoLiquidoPorKgColhido"]==D("2.94"), f"R$ {e['precoLiquidoPorKgColhido']}")
check("R$ 940,00 resultado bruto",   e["resultadoBruto"]==D("940"),         f"R$ {e['resultadoBruto']}")
check("areaHa = 0.1",                e["areaHa"]==D("0.1"))

print("\n\033[1m5) semantica temporal do clima\033[0m")
atz = datetime.datetime(2026,8,19,0,0); agora = datetime.datetime(2026,8,19,15,0)
s7 = status_clima(HOJE+datetime.timedelta(5),  HOJE, atz, agora)
s8 = status_clima(HOJE+datetime.timedelta(8),  HOJE, atz, agora)
sv = status_clima(HOJE+datetime.timedelta(5),  HOJE, atz, agora+datetime.timedelta(hours=40))
sc = status_clima(HOJE+datetime.timedelta(70), HOJE, atz, agora)
check("+5 dias usa CPTEC como previsao",     s7["usaPrevisao"] and s7["modo"]=="previsao_municipal_cptec")
check("+8 dias NAO usa CPTEC como previsao", not s8["usaPrevisao"] and s8["risco"]=="unknown", s8["modo"])
check("snapshot vencido -> unavailable/unknown", sv["modo"]=="unavailable" and sv["risco"]=="unknown", sv.get("motivo",""))
check("colheita da alface (+70d) cai em contexto historico",
      sc["modo"]=="contexto_historico_climatologia" and sc["risco"]=="unknown")

print("\n\033[1m6) area fora do intervalo falha fechado\033[0m")
check("area 0 rejeitada",       explorar(0,HOJE,"aspersao").get("error")=="area_fora_do_intervalo_suportado")
check("area 60.000 m2 rejeitada",explorar(60000,HOJE,"aspersao").get("error")=="area_fora_do_intervalo_suportado")

print("\n\033[1m7) evaluate cobre as tres culturas separadamente\033[0m")
for cid in ["alface","repolho","couve"]:
    a=avaliar_cultura(cid,HOJE)
    check(f"{cid}: {a['status']}", a["status"] in ("eligible","conditional","not_eligible"),
          a.get("janela") or a.get("motivo"))

print("\n\033[1m8) determinismo: mesma entrada, mesma saida\033[0m")
import json
f=lambda: json.dumps(explorar(1000,HOJE,"aspersao"), default=str, sort_keys=True)
check("10 execucoes identicas", len({f() for _ in range(10)})==1)

print(f"\n{'='*62}\n  \033[1m{ok} passaram, {fail} falharam\033[0m\n{'='*62}\n")
