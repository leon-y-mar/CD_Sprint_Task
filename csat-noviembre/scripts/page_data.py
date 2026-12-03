"""csat.json + rows.json -> data/page-data.json (what the page embeds)"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT/"data"/"csat.json").read_text())
rows = json.loads((ROOT/"data"/"rows.json").read_text())
def mde(n, p): return 2.8*math.sqrt(2*p*(1-p)/n) if n else None
def slim(s): return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}
out = dict(meta=d["meta"], themes=d["themes"], weeks=d["weeks"],
           portfolio=dict(nov=slim(d["portfolio"]["nov"]), oct=slim(d["portfolio"]["oct"]), p=d["portfolio"]["p"],
                          themes=d["portfolio"]["themes"], themes_oct=d["portfolio"]["themes_oct"],
                          comment_by_score=[round(x, 3) for x in d["portfolio"]["comment_by_score"]],
                          mde=mde(d["portfolio"]["nov"]["n"], d["portfolio"]["nov"]["csat"])),
           brands={})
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
