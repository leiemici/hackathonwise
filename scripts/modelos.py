"""Modelos agronomicos para olericultura — aplicados sobre serie horaria Open-Meteo."""
import datetime

def horas_molhamento(h, ini, fim):
    """LWD: UR>=90% OU depressao do ponto de orvalho <=1.5C OU chuva. (padrao NHRH)"""
    n=0; temps=[]
    for i in range(ini, fim):
        ur=h["relative_humidity_2m"][i]; t=h["temperature_2m"][i]
        td=h["dew_point_2m"][i]; ch=h["precipitation"][i]
        if ur>=90 or (t-td)<=1.5 or ch>0.1:
            n+=1; temps.append(t)
    return n, (sum(temps)/len(temps) if temps else None)

def dsv_wallin(lwd, tmed):
    """Wallin/BLITECAST — severidade de requeima (Phytophthora infestans). 0-4/dia."""
    if tmed is None or lwd==0: return 0
    if 7.2<=tmed<=11.6:  tab=[(16,1),(19,2),(22,3),(25,4)]
    elif 11.7<=tmed<=15.0: tab=[(13,1),(16,2),(19,3),(22,4)]
    elif 15.1<=tmed<=26.6: tab=[(11,1),(15,2),(19,3),(23,4)]
    else: return 0
    v=0
    for lim,s in tab:
        if lwd>=lim: v=s
    return v

def risco_mildio_alface(h, ini, fim):
    """Bremia lactucae: esporulacao noturna UR>=90% com T 5-20C; infeccao com molhamento >4h."""
    horas=0
    for i in range(ini,fim):
        ur=h["relative_humidity_2m"][i]; t=h["temperature_2m"][i]
        hora=int(h["time"][i][11:13])
        noite = hora>=20 or hora<=8
        if noite and ur>=90 and 5<=t<=20: horas+=1
    if horas>=8: return "ALTO", horas
    if horas>=4: return "MEDIO", horas
    return "baixo", horas

def risco_geada(tmin, cloud_med, vento_med, alt):
    """Geada de relva ~3-5C abaixo da Tmin do abrigo em noite clara e calma."""
    radiativa = cloud_med<40 and vento_med<6
    trelva = tmin - (4.5 if radiativa else 1.5)
    if trelva<=0 and tmin<=4: return ("CRITICO", trelva)
    if trelva<=2:             return ("ALTO", trelva)
    if trelva<=4:             return ("MEDIO", trelva)
    return ("baixo", trelva)

def risco_pendoamento(tmax, tmin_noite):
    """Alface/rucula: bolting por calor. Tmax>30 ou noite >20C."""
    if tmax>32 or tmin_noite>22: return "ALTO"
    if tmax>28 or tmin_noite>19: return "MEDIO"
    return "baixo"

def vpd_diagnostico(vpd_dia, vpd_noite):
    """Faixa util hortalica: 0.4-1.2 kPa. Alto=queima de bordo. Noturno baixo=tipburn/Ca."""
    alertas=[]
    if vpd_dia>1.6: alertas.append(f"VPD diurno {vpd_dia:.2f} kPa: estresse/fecha estomato")
    if vpd_dia<0.35: alertas.append(f"VPD diurno {vpd_dia:.2f} kPa: transpiracao baixa, favorece fungo")
    if vpd_noite<0.15: alertas.append(f"VPD noturno {vpd_noite:.2f} kPa: risco tipburn (Ca nao migra)")
    return alertas

def gdd(tmax, tmin, base):
    return max(0.0, (min(tmax,35.0)+max(tmin,base))/2 - base)

def janela_pulv(h,i):
    v,ur,vpd,ch = h["wind_speed_10m"][i],h["relative_humidity_2m"][i],h["vapour_pressure_deficit"][i],h["precipitation"][i]
    if ch>0.2: return False,"chuva"
    if v<3:    return False,"vento<3 (inversao termica)"
    if v>10:   return False,f"vento {v:.0f}km/h"
    if ur<55:  return False,f"UR {ur:.0f}%"
    if vpd>1.5:return False,f"VPD {vpd:.2f}"
    return True,f"v{v:.0f} UR{ur:.0f} VPD{vpd:.2f}"
