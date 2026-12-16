"""rows.json -> data/chilis-data.json : Chili's deep dive (oct + nov 2026)"""
import json, math, re, unicodedata, datetime as dt
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = json.loads((ROOT/"data"/"rows.json").read_text())
TH = json.loads((ROOT/"data"/"themes.json").read_text())
CH = [r for r in rows if r["brand"] == "CH" and r["month"] in (10, 11)]

def norm(t): return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
def wilson(k, n, z=1.96):
    if not n: return (0, 0)
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); m = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return ((c-m)/d, (c+m)/d)
def zp(k1, n1, k2, n2):
    q = (k1+k2)/(n1+n2); se = math.sqrt(q*(1-q)*(1/n1+1/n2))
    return 2*(1-0.5*(1+math.erf(abs((k2/n2-k1/n1)/se)/math.sqrt(2)))) if se else None
def summ(rs):
    n = len(rs); k = sum(r["score"] >= 4 for r in rs); lo, hi = wilson(k, n); d = Counter(r["score"] for r in rs)
    return dict(n=n, k=k, csat=k/n if n else 0, lo=lo, hi=hi, dist=[d.get(i, 0) for i in range(1, 6)], ones=d.get(1, 0)/n if n else 0)
def themes(rs):
    det = [r for r in rs if r["score"] <= 3 and r["comment"]]
    c = Counter(t for r in det for t in r["themes"])
    return dict(base=len(det), items=[dict(key=k, n=v, share=v/len(det)) for k, v in c.most_common()])

periods = {"all": CH, "oct": [r for r in CH if r["month"] == 10], "nov": [r for r in CH if r["month"] == 11]}
out = dict(themes=TH, periods={})
for k, rs in periods.items():
    out["periods"][k] = dict(summary=summ(rs), themes=themes(rs))
o, nv = out["periods"]["oct"]["summary"], out["periods"]["nov"]["summary"]
out["p_csat"] = zp(o["k"], o["n"], nv["k"], nv["n"])
out["p_ones"] = zp(o["dist"][0], o["n"], nv["dist"][0], nv["n"])

# What is missing in incomplete orders (multi-label over comments tagged 'incompleto', 1-3 stars)
ITEMS = [("Bebidas", r"gaseosa|bebida|coca|inca|inka"), ("Salsas y cremas", r"salsa|crema"),
         ("Papas y chips", r"papa|chips"), ("Cubiertos", r"cubierto"),
         ("Parte del plato", r"hamburguesa|tacos|alitas|alistas|carne")]
inc = [r for r in CH if r["score"] <= 3 and "incompleto" in r["themes"]]
NOT_MISSING = r"gaseosa deteriorada|cremas derramadas|solo la salsa"  # items that did arrive (damaged/spilled/only part)
mt = lambda r: re.sub(NOT_MISSING, "", norm(r["comment"]))
out["missing"] = dict(base=len(inc), items=[dict(label=l, n=sum(bool(re.search(p, mt(r))) for r in inc)) for l, p in ITEMS])
out["missing"]["unspecified"] = sum(1 for r in inc if not any(re.search(p, mt(r)) for _, p in ITEMS))

# Free-delivery promo: every comment, any score
FD = r"60|delivery gratis|descuento de delivery|descuento delivery|chfree|evitar el delivery|descontar el delivery|cupo de descuento|cupon de delivery|faltaba 4|pase el monto"
fd = [r for r in CH if r["comment"] and re.search(FD, norm(r["comment"]))]
AMT = [  # (regex over normalized comment, kind, value) -> amounts customers cite
    (r"consumi (\d{2,3}) soles", "exact"), (r"pedido es de (\d{2,3})", "exact"), (r"compre (\d{2,3})", "exact"),
    (r"superior a (\d{2,3}) soles", "min"), (r"pedido era mas de (\d{2,3}) soles", "min"),
]
cites = []
for r in fd:
    t = norm(r["comment"]); hit = None
    for pat, kind in AMT:
        m = re.search(pat, t)
        if m: hit = (kind, int(m.group(1))); break
    if not hit and re.search(r"faltaba 4 soles", t): hit = ("min", 60)
    if not hit and re.search(r"pase el monto", t): hit = ("min", 60)
    if r["score"] >= 4: hit = None  # 4-5 stars: does not say the fee was charged
    cites.append(dict(score=r["score"], month=r["month"], text=r["comment"], kind=hit[0] if hit else None, value=hit[1] if hit else None))
out["promo"] = dict(n=len(fd), by_score=[sum(1 for r in fd if r["score"] == s) for s in range(1, 6)], cites=cites,
                    oct=sum(1 for r in fd if r["month"] == 10), nov=sum(1 for r in fd if r["month"] == 11),
                    fee=6.5, threshold=60)

# Stores pooled oct+nov with Wilson CI and dominant theme
st = defaultdict(list)
for r in CH: st[r["store"]].append(r)
stores = []
for s, v in st.items():
    S = summ(v); tc = Counter(t for r in v if r["score"] <= 3 for t in r["themes"])
    stores.append(dict(store=s, **S, top=tc.most_common(1)[0][0] if tc else None,
                       region="Provincia" if any(x in s for x in ("CHICLAYO", "PIURA", "TRUJILLO", "CUZCO")) else "Lima"))
out["stores"] = sorted(stores, key=lambda x: (-x["n"], x["csat"]))

# Month-aligned weekly buckets
def b(d): x = dt.date.fromisoformat(d); return f"{x.month}-{min(4, (x.day-1)//7)}"
weeks = [(m, i) for m in (10, 11) for i in range(5)]
ends = {10: 31, 11: 30}
out["weeks"] = []
for m, i in weeks:
    rs = [r for r in CH if b(r["date"]) == f"{m}-{i}"]
    out["weeks"].append(dict(start=f"2026-{m:02d}-{i*7+1:02d}", end=f"2026-{m:02d}-{min(ends[m], i*7+7):02d}", partial=i == 4,
                             n=len(rs), csat=(sum(r["score"] >= 4 for r in rs)/len(rs)) if rs else None))

# Positive comments that still mention the promo / threshold
out["promo_in_positive"] = sum(1 for r in CH if r["score"] >= 4 and r["comment"] and ("promo" in r["themes"]))
out["positive_commented"] = sum(1 for r in CH if r["score"] >= 4 and r["comment"])

# MDE (A/B split, n/2 per arm, 80% power, alpha .05)
p = out["periods"]["all"]["summary"]["csat"]
out["mde"] = [dict(label=l, n=nn, mde=2.8*math.sqrt(2*p*(1-p)/(nn/2))) for l, nn in
              (("1 mes (nov)", nv["n"]), ("2 meses (oct–nov)", len(CH)), ("Con 400 respuestas", 400), ("Con 1.000 respuestas", 1000))]

out["rows"] = [[r["month"], r["score"], r["store"], r["date"], r["comment"], r["themes"], bool(r["comment"] and re.search(FD, norm(r["comment"])))] for r in CH]
out["promo"]["last"] = max(r["date"] for r in fd if r["score"] <= 3)
out["rules"] = {
    "promo": "Comentario (cualquier puntaje) que menciona S/60, delivery gratis, descuento o cupón de delivery, CHFREE, 'faltaba 4 soles' o 'pasé el monto'",
    "amounts": "Montos citados, solo en quejas 1–3★: 'consumí N soles', 'pedido es de N', 'compré N' = exacto; 'superior a N', 'era más de N' = mínimo; 'faltaba 4 soles, completé' y 'pasé el monto' = al menos S/60. No cuentan 'compra más de 60' ni 'más de 60 no cobran' (citan la regla, no su pedido)",
    "missing": "Sobre comentarios 1–3★ con tema incompleto: bebidas (gaseosa, bebida, coca, inca), salsas y cremas, papas y chips, cubiertos, parte del plato (hamburguesa, tacos, alitas, carne). No cuentan ítems que sí llegaron: 'gaseosa deteriorada', 'cremas derramadas', 'solo la salsa'",
    "union": "Titular: comentarios 1–3★ con tema incompleto o que mencionan la promo de delivery gratis (misma regla que la promo)",
}
(ROOT/"data"/"chilis-data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
A = out["periods"]["all"]["summary"]
print("all", A["n"], round(A["csat"], 3), [round(A["lo"], 3), round(A["hi"], 3)], A["dist"], "p_csat", round(out["p_csat"], 3), "p_ones", round(out["p_ones"], 3))
print("themes all", out["periods"]["all"]["themes"]["base"], [(t["key"], t["n"]) for t in out["periods"]["all"]["themes"]["items"]])
print("missing", out["missing"])
print("promo", out["promo"]["n"], out["promo"]["by_score"], "oct", out["promo"]["oct"], "nov", out["promo"]["nov"])
for c in out["promo"]["cites"]: print("  ", c["kind"], c["value"], c["score"], c["text"][:60])
print("promo in positive", out["promo_in_positive"], "of", out["positive_commented"])
print("mde", [(m["label"], round(m["mde"]*100, 1)) for m in out["mde"]])
print("stores", len(out["stores"]))
