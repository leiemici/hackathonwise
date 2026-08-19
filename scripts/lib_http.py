import json, gzip, io, urllib.request, urllib.parse, unicodedata
UA={"User-Agent":"Mozilla/5.0 (agro-cinturao-verde)","Accept-Encoding":"identity","Accept":"application/json"}
def get(u,t=90,raw=False):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t)
    b=r.read()
    if b[:2]==b"\x1f\x8b": b=gzip.decompress(b)
    s=b.decode("utf-8","replace")
    return s if raw else json.loads(s)
def norm(s):
    return unicodedata.normalize("NFD",s).encode("ascii","ignore").decode().lower().strip()
