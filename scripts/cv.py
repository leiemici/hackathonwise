#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cv — boletim agroclimatico em tempo real para olericultura.
   Todas as fontes sao APIs publicas SEM chave.

   cv Ibiuna                 boletim do municipio
   cv Ibiuna --cultura Alface
   cv --cinturao             painel dos 16 municipios do Cinturao Verde
   cv -23.65 -47.22          por coordenada
"""
import sys, json, os, datetime, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_http import get
from modelos import horas_molhamento, dsv_wallin, risco_mildio_alface, risco_geada, \
                    risco_pendoamento, vpd_diagnostico, gdd, janela_pulv
from culturas import CULTURAS
import urllib.parse

H = ("temperature_2m,relative_humidity_2m,dew_point_2m,precipitation,vapour_pressure_deficit,"
     "wind_speed_10m,cloud_cover,soil_temperature_6cm,soil_moisture_3_to_9cm")
D = ("temperature_2m_max,temperature_2m_min,precipitation_sum,et0_fao_evapotranspiration,"
     "precipitation_probability_max,uv_index_max")

def geo(nome):
    g = get(f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(nome)}"
            "&count=10&language=pt&country=BR")
    r = next((x for x in g.get("results", []) if x.get("feature_code","").startswith("PPL")), g["results"][0])
    return r["latitude"], r["longitude"], f'{r["name"]}/{r.get("admin1","")}', r.get("elevation") or 0

def boletim(lat, lon, nome, alt, cultura=None):
    c = get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&hourly={H}&daily={D}&past_days=3&forecast_days=14"
            "&timezone=America%2FSao_Paulo&current=temperature_2m,relative_humidity_2m,wind_speed_10m")
    h, d, cur = c["hourly"], c["daily"], c["current"]
    hoje = datetime.date.today()
    cul = CULTURAS.get(cultura) if cultura else None

    print(f"\n\033[1m{nome}\033[0m  {alt:.0f} m  ({lat:.3f}, {lon:.3f})   {datetime.datetime.now():%d/%m %H:%M}")
    print(f"agora: {cur['temperature_2m']}°C  UR {cur['relative_humidity_2m']}%  vento {cur['wind_speed_10m']} km/h"
          f"   |   solo 6cm {h['soil_temperature_6cm'][72]}°C  umidade 3-9cm {h['soil_moisture_3_to_9cm'][72]}")
    if cul:
        print(f"\033[1mcultura: {cultura}\033[0m  ótimo {cul['topt'][0]}-{cul['topt'][1]}°C  "
              f"crítico >{cul['tmax_crit']}°C  Kc {cul['kc'][1]}  raiz {cul['raiz']}cm  ciclo {cul['ciclo_gdd']} GDD")
        print(f"  \033[90m{cul['obs']}\033[0m")
    print("-"*104)
    print(f"{'DATA':<11}{'Tmin':>6}{'Tmax':>6}{'chuva':>7}{'ET0':>6}{'IRRIG':>7}{'LWD':>5}{'DSV':>5}{'GDD':>6}  ALERTAS")
    acu = 0; gsum = 0; irr_tot = 0
    for i, dia in enumerate(d["time"]):
        dt = datetime.date.fromisoformat(dia)
        if dt < hoje: continue
        i0 = i*24; jn0, jn1 = i0+18, min(i0+33, len(h["time"]))
        if jn1 <= jn0: break
        lwd, tl = horas_molhamento(h, jn0, jn1)
        acu += dsv_wallin(lwd, tl)
        tmax, tmin = d["temperature_2m_max"][i], d["temperature_2m_min"][i]
        cloud = st.mean(h["cloud_cover"][jn0:jn1]); vento = st.mean(h["wind_speed_10m"][jn0:jn1])
        gel, trelva = risco_geada(tmin, cloud, vento, alt)
        mil, _ = risco_mildio_alface(h, jn0, jn1)
        kc = cul["kc"][1] if cul else 1.0
        irr = max(0.0, d["et0_fao_evapotranspiration"][i]*kc - d["precipitation_sum"][i])
        irr_tot += irr
        g = gdd(tmax, tmin, cul["tbase"] if cul else 10); gsum += g
        vpd = st.mean(h["vapour_pressure_deficit"][i0+10:i0+17])
        a = []
        if gel in ("CRITICO","ALTO"): a.append(f"\033[31mGEADA (relva {trelva:.1f}°C)\033[0m")
        tc = cul["tmax_crit"] if cul else 32
        if tmax > tc: a.append(f"\033[31mcalor {tmax:.0f}°C > crítico\033[0m")
        if cul and cul["bolting"] and tmax > tc: a.append("\033[31mpendoamento\033[0m")
        if lwd >= 10: a.append(f"\033[33mmolhamento {lwd}h\033[0m")
        if mil == "ALTO": a.append("\033[33mmíldio\033[0m")
        if vpd > 2.2: a.append(f"VPD {vpd:.1f}")
        if irr > 5: a.append(f"\033[36mirrigar {irr:.1f}mm\033[0m")
        if not a: a.append("\033[32mlivre\033[0m")
        print(f"{dt:%d/%m %a} {tmin:>6.1f}{tmax:>6.1f}{d['precipitation_sum'][i]:>7.1f}"
              f"{d['et0_fao_evapotranspiration'][i]:>6.1f}{irr:>7.1f}{lwd:>5}{acu:>5}{g:>6.1f}  " + " ".join(a))
    print("-"*104)
    print(f"14 dias: GDD {gsum:.0f}" + (f" de {cul['ciclo_gdd']} do ciclo ({gsum/cul['ciclo_gdd']*100:.0f}%)" if cul else "")
          + f"  |  irrigacao total {irr_tot:.0f} mm  |  DSV requeima {acu}"
          + ("  \033[31m>= 18: iniciar fungicida\033[0m" if acu >= 18 else ""))
    print("\n\033[1mJANELAS DE PULVERIZACAO (72h)\033[0m")
    base = 72; jan=[]; at=None
    for i in range(base, min(base+72, len(h["time"]))):
        ok,_ = janela_pulv(h,i)
        if ok and at is None: at=i
        if not ok and at is not None:
            if i-at>=2: jan.append((at,i))
            at=None
    for a,b in jan: print(f"  \033[32m{h['time'][a][5:16].replace('T',' ')} -> {h['time'][b-1][11:16]}  ({b-a}h)\033[0m")
    if not jan: print("  \033[31mnenhuma janela ideal\033[0m")
    print()

def main():
    a = [x for x in sys.argv[1:]]
    cultura = None
    if "--cultura" in a:
        i=a.index("--cultura"); cultura=a[i+1]; a=a[:i]+a[i+2:]
    if not a or a[0] in ("-h","--help"): print(__doc__); print("culturas:", ", ".join(CULTURAS)); return
    if a[0]=="--cinturao":
        print('modo --cinturao indisponivel nesta arvore: requer a serie completa dos 16 municipios'); return
    if len(a)>=2 and a[0].lstrip("-").replace(".","").isdigit():
        boletim(float(a[0]), float(a[1]), "coordenada", 0, cultura)
    else:
        lat,lon,nome,alt = geo(" ".join(a)); boletim(lat,lon,nome,alt,cultura)

main()
