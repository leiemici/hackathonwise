# -*- coding: utf-8 -*-
"""Gera climate-snapshot-2026-08-19 real para Jundiapeba/Mogi das Cruzes."""
import sys, os, json, datetime, xml.etree.ElementTree as ET, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_http import get
UA={"User-Agent":"Mozilla/5.0 (agro-hackathon)"}
LAT, LON = -23.54528, -46.26139   # centroide Jundiapeba (Open-Meteo geonames 3459457)
CPTEC_ID, IBGE = 3306, 3530607
CONSULTA = "2026-08-19"

snap={"id":"climate-snapshot-2026-08-19","version":1,"locality":{
        "name":"Jundiapeba, Mogi das Cruzes - SP","lat":LAT,"lon":LON,
        "spatialSupport":"centroide de distrito (aproximado)","ibge":IBGE,"cptecId":CPTEC_ID},
      "fetchedAt":f"{CONSULTA}T15:00:00-03:00","sources":[]}

# --- CPTEC (previsao municipal oficial)
raw=urllib.request.urlopen(urllib.request.Request(
    f"https://servicos.cptec.inpe.br/XML/cidade/{CPTEC_ID}/previsao.xml",headers=UA),timeout=40).read()
root=ET.fromstring(raw.decode("iso-8859-1"))
atualizacao=root.findtext("atualizacao")
prev=[{"dia":p.findtext("dia"),"tempo":p.findtext("tempo"),
       "maxima":float(p.findtext("maxima")),"minima":float(p.findtext("minima"))}
      for p in root.findall("previsao")]
validade=(datetime.datetime.fromisoformat(atualizacao)+datetime.timedelta(hours=36)).isoformat()
snap["sources"].append({"sourceId":"cptec-previsao-municipal","official":True,
  "url":f"https://servicos.cptec.inpe.br/XML/cidade/{CPTEC_ID}/previsao.xml",
  "observedAt":atualizacao,"validUntil":validade,"horizon":f"{len(prev)}d",
  "spatialSupport":"municipio","kind":"forecast","data":prev})

# --- Open-Meteo (previsao de grade + variaveis agronomicas)
om=get(f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
       "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,et0_fao_evapotranspiration,"
       "precipitation_probability_max&hourly=relative_humidity_2m,dew_point_2m,temperature_2m,precipitation"
       "&forecast_days=14&past_days=7&timezone=America%2FSao_Paulo",90)
snap["sources"].append({"sourceId":"open-meteo-forecast","official":False,
  "url":"https://api.open-meteo.com/v1/forecast","observedAt":f"{CONSULTA}T15:00:00-03:00",
  "validUntil":(datetime.datetime.fromisoformat(f"{CONSULTA}T15:00:00")+datetime.timedelta(hours=12)).isoformat(),
  "horizon":"14d","spatialSupport":"grade ~11 km","kind":"forecast",
  "model":"ECMWF IFS / DWD ICON (best_match)",
  "data":{"daily":om["daily"]}})

# --- NASA POWER climatologia (o unico caminho REST para o periodo de COLHEITA)
cl=get("https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M,T2M_MAX,T2M_MIN,"
       f"PRECTOTCORR,RH2M&community=AG&longitude={LON}&latitude={LAT}&format=JSON",120)
p=cl["properties"]["parameter"]
snap["sources"].append({"sourceId":"nasa-power-climatology","official":True,
  "url":"https://power.larc.nasa.gov/api/temporal/climatology/point","observedAt":"climatologia multianual",
  "validUntil":None,"horizon":"climatologia","spatialSupport":"grade 0.5 deg","kind":"historical_context",
  "note":"contexto historico — NAO e previsao. Unica base licita para o periodo de colheita (out-nov).",
  "data":{m:{k:round(p[k][m],2) for k in p} for m in ["AUG","SEP","OCT","NOV","DEC"]}})

J="climate-snapshot-2026-08-19.json"; T="climate-snapshot-2026-08-19.ts"
json.dump(snap,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data","climate-snapshot-2026-08-19.json"),"w"),ensure_ascii=False,indent=1)
ts="// gerado por gerar_snapshot.py em "+CONSULTA+" — server-only, nao importar no cliente\n"
ts+="export const CLIMATE_SNAPSHOT_2026_08_19 = "+json.dumps(snap,ensure_ascii=False,indent=2)+" as const;\n"
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","src","domain","climate-snapshot-2026-08-19.ts"),"w").write(ts)
print("snapshot gerado.")
for s in snap["sources"]:
    print(f"  {s['sourceId']:<28} kind={s['kind']:<18} obs={str(s['observedAt'])[:19]:<19} valido ate {str(s['validUntil'])[:19]}")
print(f"\n  CPTEC atualizacao: {atualizacao}  ->  {len(prev)} dias de previsao")
print(f"  arquivos: data/{J} e src/domain/{T}")
