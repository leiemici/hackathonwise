# -*- coding: utf-8 -*-
"""Funcoes determinísticas do MVP. Espelho executavel do contrato do handoff.
   Sem LLM, sem I/O, sem aleatoriedade. Mesma entrada -> mesma saida."""
from decimal import Decimal as D, ROUND_HALF_UP
import datetime

RULES_VERSION = "rules.v1"

# ---------- crop-profiles.v1 ----------
CROP_PROFILES = {
 "alface": dict(id="alface", nome="Alface", familia="Asteraceae",
   janelas=[("principal",4,6,60,90),("cultivar_verao",8,2,60,80)],
   espacamento="0,25 x 0,25 m", densidade_max=16.0,
   source="embrapa-circular-47", produtividade=None),
 "repolho": dict(id="repolho", nome="Repolho", familia="Brassicaceae",
   janelas=[("principal",4,6,85,95),("cultivar_verao",8,2,85,90)],
   espacamento="0,80 x 0,40 m", densidade_max=3.1,
   source="embrapa-circular-47", produtividade=None),
 "couve": dict(id="couve", nome="Couve", familia="Brassicaceae",
   janelas=[("principal",4,6,70,90)],
   espacamento="0,90 x 0,50 m", densidade_max=2.2,
   source="embrapa-circular-47", produtividade=None),
}
VOLUME_FGV = ["alface","repolho","couve"]   # desempate: volume regional

def _na_janela(mes, ini, fim):
    return ini <= mes <= fim if ini <= fim else (mes >= ini or mes <= fim)

def normalizar_area(valor, unidade):
    """m2 e ha convergem para a MESMA representacao inteira em m2."""
    if unidade == "m2":  m2 = D(str(valor))
    elif unidade == "ha": m2 = D(str(valor)) * 10000
    else: raise ValueError(f"unidade_invalida:{unidade}")
    if m2 != m2.to_integral_value():
        m2 = m2.quantize(D("1"), rounding=ROUND_HALF_UP)
    return int(m2)

def avaliar_cultura(crop_id, data_plantio):
    p = CROP_PROFILES[crop_id]; mes = data_plantio.month
    for tipo, ini, fim, dmin, dmax in p["janelas"]:
        if _na_janela(mes, ini, fim):
            cond = (tipo == "cultivar_verao")
            return dict(cropId=crop_id, nome=p["nome"], familia=p["familia"],
                status="conditional" if cond else "eligible",
                janela=tipo, cicloMinDias=dmin, cicloMaxDias=dmax,
                colheitaInicio=data_plantio + datetime.timedelta(days=dmin),
                colheitaFim=data_plantio + datetime.timedelta(days=dmax),
                pendencias=(["confirmar_cultivar_verao"] if cond else []),
                sourceIds=[p["source"]])
    return dict(cropId=crop_id, nome=p["nome"], familia=p["familia"],
                status="not_eligible", motivo="fora_da_janela_suportada",
                sourceIds=[p["source"]])

def explorar(area_m2, data_plantio, irrigacao):
    if not (0 < area_m2 <= 50_000):
        return dict(error="area_fora_do_intervalo_suportado", rulesVersion=RULES_VERSION)
    avals = [avaliar_cultura(c, data_plantio) for c in CROP_PROFILES]
    compat = [a for a in avals if a["status"] in ("eligible","conditional")]
    excl   = [a for a in avals if a["status"] == "not_eligible"]
    if not compat:
        return dict(status="insufficient_evidence", excluidas=excl, rulesVersion=RULES_VERSION)
    compat.sort(key=lambda a: (a["colheitaInicio"], VOLUME_FGV.index(a["cropId"])))
    avisos = []
    familias = [a["familia"] for a in compat]
    if len(set(familias)) < len(familias):
        avisos.append("brassicas_nao_compoem_rotacao_entre_familias")
    sem_agua = irrigacao in ("none","unknown")
    if sem_agua:
        avisos.append("sem_irrigacao_definida_nenhuma_vencedora")
        for a in compat: a["status"] = "conditional"
    return dict(status="ok", vencedora=(None if sem_agua else compat[0]["cropId"]),
        motivoDestaque="mais_cedo_entre_compativeis_pelas_regras_disponiveis",
        opcoes=compat, excluidas=excl, avisos=avisos,
        pendencias=["analise_solo","analise_agua","vazao_outorga"],
        rulesVersion=RULES_VERSION)

# ---------- economia (centavos, sem float) ----------
def c(v): return int((D(str(v))*100).quantize(D("1"), rounding=ROUND_HALF_UP))
def r(cent): return D(cent)/100

def economia(*, area_m2, qtd_colhida_kg, perda_pct, preco_atacado_kg,
             comissao_pct=0, embalagem=0, frete=0, outras=0,
             tributos_pct=0, desconto_interm_pct=0, investimento=0):
    vendavel = D(str(qtd_colhida_kg)) * (1 - D(str(perda_pct))/100)
    bruta_c  = int((vendavel * D(str(preco_atacado_kg)) * 100).quantize(D("1"), ROUND_HALF_UP))
    ded = (int((D(bruta_c)*D(str(comissao_pct))/100).quantize(D("1"),ROUND_HALF_UP))
         + int((D(bruta_c)*D(str(tributos_pct))/100).quantize(D("1"),ROUND_HALF_UP))
         + int((D(bruta_c)*D(str(desconto_interm_pct))/100).quantize(D("1"),ROUND_HALF_UP))
         + c(embalagem) + c(frete) + c(outras))
    liq_c = bruta_c - ded
    return dict(areaHa=D(area_m2)/10000, quantidadeVendavelKg=vendavel,
        receitaBruta=r(bruta_c), deducoes=r(ded), receitaLiquidaCanal=r(liq_c),
        precoLiquidoPorKgColhido=(r(liq_c)/D(str(qtd_colhida_kg))).quantize(D("0.01"), ROUND_HALF_UP),
        investimento=r(c(investimento)), resultadoBruto=r(liq_c - c(investimento)),
        rulesVersion=RULES_VERSION)

# ---------- validade temporal de snapshot ----------
def status_clima(data_alvo, hoje, cptec_atualizacao, agora):
    dias = (data_alvo - hoje).days
    if dias < 0:  return dict(modo="observacao_historica", usaPrevisao=False, risco="unknown")
    venc = cptec_atualizacao + datetime.timedelta(hours=36)
    if agora > venc:
        return dict(modo="unavailable", usaPrevisao=False, risco="unknown",
                    motivo="snapshot_cptec_vencido_36h")
    if dias <= 7:
        return dict(modo="previsao_municipal_cptec", usaPrevisao=True, risco="calculavel")
    return dict(modo="contexto_historico_climatologia", usaPrevisao=False, risco="unknown",
                motivo="alem_do_horizonte_de_previsao")
