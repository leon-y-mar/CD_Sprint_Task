"""rows.json -> report data (csat.json) + console summary"""
import json, math, datetime as dt
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
rows = json.loads((ROOT/"data"/"rows.json").read_text())
TH = json.loads((ROOT/"data"/"themes.json").read_text())

BR = {"SB": "Starbucks", "CH": "Chili's", "MT": "Madam Tusan", "PB": "Pinkberry", "WT": "Wanta"}
ORDER = ["SB", "CH", "MT", "PB", "WT"]

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); m = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-m)/d, (c+m)/d)

def ztest(k1, n1, k2, n2):
    if min(n1, n2) == 0: return None
    p = (k1+k2)/(n1+n2); se = math.sqrt(p*(1-p)*(1/n1+1/n2))
    if se == 0: return None
    z = (k2/n2-k1/n1)/se
    return 2*(1-0.5*(1+math.erf(abs(z)/math.sqrt(2))))

def summ(rs):
    n = len(rs); k = sum(r["score"] >= 4 for r in rs); d = Counter(r["score"] for r in rs)
    lo, hi = wilson(k, n)
    return dict(n=n, csat=k/n if n else 0, lo=lo, hi=hi, avg=sum(r["score"] for r in rs)/n if n else 0,
                dist=[d.get(i, 0) for i in range(1, 6)], ones=d.get(1, 0)/n if n else 0,
                comment_rate=sum(r["has_comment"] for r in rs)/n if n else 0, k=k)

def themes_of(rs):
    det = [r for r in rs if r["score"] <= 3]
    withc = [r for r in det if r["has_comment"]]
    c = Counter(t for r in withc for t in r["themes"])
    return dict(base=len(withc), items=[dict(key=t, label=TH[t], n=v, share=v/len(withc)) for t, v in c.most_common()])

nov = [r for r in rows if r["month"] == 11]
octo = [r for r in rows if r["month"] == 10]
out = dict(meta=dict(source="Google Drive · Noviembre/{marca}/XX CSAT 1-5.xlsx (24 archivos)",
                     period="1–30 nov 2026", baseline="1–31 oct 2026",
                     excluded=sum(r["month"] == 12 for r in rows), total_rows=len(rows),
                     scale="CSAT = % de respuestas 4–5 (top-2-box) sobre escala 1–5"),
           themes=TH, brands={})

out["portfolio"] = dict(nov=summ(nov), oct=summ(octo), p=ztest(summ(octo)["k"], len(octo), summ(nov)["k"], len(nov)),
                        themes=themes_of(nov), themes_oct=themes_of(octo))
# comment rate by score (Nov+Oct)
both = nov+octo
out["portfolio"]["comment_by_score"] = [sum(r["has_comment"] for r in both if r["score"] == s)/max(1, sum(1 for r in both if r["score"] == s)) for s in range(1, 6)]
# weekly series (ISO weeks Oct1..Nov30)
# month-aligned 7-day buckets: days 1-7, 8-14, 15-21, 22-28, 29-end (partial)
def wk(d):
    x = dt.date.fromisoformat(d); return (x.month, min(4, (x.day - 1)//7))
weeks = [(m, i) for m in (10, 11) for i in range(5)]
ends = {10: 31, 11: 30}
out["weeks"] = [dict(w=f"{m}-{i}", start=f"2026-{m:02d}-{i*7+1:02d}", end=f"2026-{m:02d}-{min(ends[m], i*7+7):02d}",
                     partial=(i == 4)) for m, i in weeks]

for b in ORDER:
    bn = [r for r in nov if r["brand"] == b]; bo = [r for r in octo if r["brand"] == b]
    sn, so = summ(bn), summ(bo)
    stores = defaultdict(list)
    for r in bn: stores[r["store"]].append(r)
    st = sorted([dict(store=s, **summ(v)) for s, v in stores.items()], key=lambda x: (-x["n"], x["csat"]))
    series = []
    for w in weeks:
        wr = [r for r in both if r["brand"] == b and wk(r["date"]) == w]
        series.append(dict(n=len(wr), csat=(sum(r["score"] >= 4 for r in wr)/len(wr)) if wr else None))
    ch = {}
    for c in ("APP", "ONLINE"):
        cr = [r for r in bn if r["channel"] == c]
        if cr: ch[c] = summ(cr)
    quotes = [dict(score=r["score"], text=r["comment"], store=r["store"], date=r["date"], themes=r["themes"])
              for r in bn if r["has_comment"]]
    out["brands"][b] = dict(name=BR[b], nov=sn, oct=so, p=ztest(so["k"], so["n"], sn["k"], sn["n"]),
                            themes=themes_of(bn), themes_oct=themes_of(bo), stores=st, series=series,
                            channels=ch, quotes=quotes,
                            praise_speed=sum(r["praise_speed"] for r in bn), praise_ease=sum(r["praise_ease"] for r in bn),
                            promoters_commented=sum(1 for r in bn if r["score"] >= 4 and r["has_comment"]))

(ROOT/"data"/"csat.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

P = out["portfolio"]
print("PORTFOLIO nov", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in P["nov"].items()})
print("PORTFOLIO oct", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in P["oct"].items()}, "p", P["p"])
print("comment by score", [round(x, 2) for x in P["comment_by_score"]])
print("themes nov base", P["themes"]["base"], [(t["key"], t["n"], round(t["share"], 2)) for t in P["themes"]["items"]])
print("themes oct base", P["themes_oct"]["base"], [(t["key"], t["n"], round(t["share"], 2)) for t in P["themes_oct"]["items"]])
for b in ORDER:
    B = out["brands"][b]
    print(f"\n== {b} nov n={B['nov']['n']} csat={B['nov']['csat']:.2f} [{B['nov']['lo']:.2f},{B['nov']['hi']:.2f}] avg={B['nov']['avg']:.2f} dist={B['nov']['dist']} | oct n={B['oct']['n']} csat={B['oct']['csat']:.2f} p={B['p']}")
    print("  themes", B["themes"]["base"], [(t["key"], t["n"]) for t in B["themes"]["items"]])
    print("  oct themes", B["themes_oct"]["base"], [(t["key"], t["n"]) for t in B["themes_oct"]["items"]])
    print("  channels", {k: (v["n"], round(v["csat"], 2)) for k, v in B["channels"].items()})
    print("  stores", [(s["store"], s["n"], round(s["csat"], 2)) for s in B["stores"] if s["n"] >= 3])
    print("  series", [(s["n"], None if s["csat"] is None else round(s["csat"], 2)) for s in B["series"]])
    print("  praise speed/ease", B["praise_speed"], B["praise_ease"])
