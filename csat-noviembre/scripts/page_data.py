"""csat.json + rows.json -> data/page-data.json (what the page embeds)"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT/"data"/"csat.json").read_text())
rows = json.loads((ROOT/"data"/"rows.json").read_text())
import re, unicodedata
# MDE for an A/B split of one month of responses: n/2 per arm, 80% power, alpha .05 two-sided
def mde(n, p): return 2.8*math.sqrt(2*p*(1-p)/(n/2)) if n >= 20 else None
def norm(t): return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
def zp(k1, n1, k2, n2):
    q = (k1+k2)/(n1+n2); se = math.sqrt(q*(1-q)*(1/n1+1/n2))
    return 2*(1-0.5*(1+math.erf(abs((k2/n2-k1/n1)/se)/math.sqrt(2)))) if se else None
# Evidence counts quoted in the page: each one is a named, documented rule over rows.json
RULES = {
 "hour_nov":     ("Nov, 1–3★, menciona una hora o más de espera", lambda r: r["month"] == 11 and r["score"] <= 3, r"\b(una|1) ?(hora|hra|h)\b|1hora|mas de 1 ?h|hora y (media|30)|tres horas|casi una hora"),
 "sb_venti_nov": ("Starbucks nov, pagó venti y recibió grande", lambda r: r["month"] == 11 and r["brand"] == "SB", r"venti"),
 "sb_route":     ("Starbucks oct–nov, tienda lejana o rider con varias marcas", lambda r: r["brand"] == "SB" and r["month"] in (10, 11), r"esta a 5 minutos|tienda mas lejana|olivar|3 marcas|3 tiendas en plaza norte"),
 "sb_loyalty":   ("Starbucks oct–nov, estrellas/rewards/beneficios/descuento lunes", lambda r: r["brand"] == "SB" and r["month"] in (10, 11), r"estrellas|reward|beneficio|lunes|starbucks card"),
 "ch_freedel":   ("Chili's oct–nov, delivery gratis desde S/60 o cupón de envío", lambda r: r["brand"] == "CH" and r["month"] in (10, 11), r"60|delivery gratis|descuento de delivery|descuento delivery|chfree|evitar el delivery|descontar el delivery|cupo de descuento|cupon de delivery|faltaba 4|pase el monto"),
 "mt_welcome":   ("Madam Tusan oct–nov, cupón de registro o primera compra", lambda r: r["brand"] == "MT" and r["month"] in (10, 11), r"cupon|20%|inscrib|registr|primera"),
 "soporte":      ("Oct–nov, encuesta usada para pedir soporte", lambda r: r["month"] in (10, 11), None),
 "soporte_nov":  ("Nov, encuesta usada para pedir soporte (cualquier puntaje)", lambda r: r["month"] == 11, None),
 "tiempo_2m":    ("Oct–nov, 1–3★, tema demora", lambda r: r["month"] in (10, 11) and r["score"] <= 3, None),
 "incompleto_2m":("Oct–nov, 1–3★, tema incompleto", lambda r: r["month"] in (10, 11) and r["score"] <= 3, None),
}
THEME_OF = {"soporte": "soporte", "soporte_nov": "soporte", "tiempo_2m": "tiempo", "incompleto_2m": "incompleto"}
EV = {}
for k, (label, f, pat) in RULES.items():
    hits = [r for r in rows if f(r) and r["comment"] and ((re.search(pat, norm(r["comment"])) if pat else THEME_OF[k] in r["themes"]))]
    EV[k] = dict(n=len(hits), rule=label)
    print(k, len(hits))
def slim(s): return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}
out = dict(meta=d["meta"], themes=d["themes"], weeks=d["weeks"],
           portfolio=dict(nov=slim(d["portfolio"]["nov"]), oct=slim(d["portfolio"]["oct"]), p=d["portfolio"]["p"],
                          themes=d["portfolio"]["themes"], themes_oct=d["portfolio"]["themes_oct"],
                          comment_by_score=[round(x, 3) for x in d["portfolio"]["comment_by_score"]],
                          mde=mde(d["portfolio"]["nov"]["n"], d["portfolio"]["nov"]["csat"])),
           ev=EV,
           brands={})
P = d["portfolio"]
def cnt(T, k): return next((t["n"] for t in T["items"] if t["key"] == k), 0)
out["portfolio"]["theme_p"] = {k: zp(cnt(P["themes_oct"], k), P["themes_oct"]["base"], cnt(P["themes"], k), P["themes"]["base"]) for k in d["themes"]}
SB = d["brands"]["SB"]["channels"]
out["sb_channel_p"] = zp(SB["APP"]["k"], SB["APP"]["n"], SB["ONLINE"]["k"], SB["ONLINE"]["n"])
for b, B in d["brands"].items():
    out["brands"][b] = dict(name=B["name"], nov=slim(B["nov"]), oct=slim(B["oct"]), p=B["p"],
                            themes=B["themes"], themes_oct=B["themes_oct"],
                            stores=[slim(s) for s in B["stores"]], series=B["series"],
                            channels={k: slim(v) for k, v in B["channels"].items()},
                            mde=mde(B["nov"]["n"], B["nov"]["csat"]))
out["rows"] = [[r["brand"], r["score"], r["store"], r["date"], r["channel"],
                r["comment"] if r["has_comment"] else "", r["themes"]] for r in rows if r["month"] == 11]
(ROOT/"data"/"page-data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print(len(out["rows"]), "rows;", len(json.dumps(out, ensure_ascii=False))//1024, "KB")
