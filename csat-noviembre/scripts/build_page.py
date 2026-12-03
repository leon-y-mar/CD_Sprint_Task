import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
t = (ROOT/"src"/"template.html").read_text(encoding="utf-8")
d = (ROOT/"data"/"page-data.json").read_text(encoding="utf-8").replace("</", "<\\/")
(ROOT/"index.html").write_text(t.replace("/*DATA*/null", d), encoding="utf-8")
print("ok", len(t)+len(d))
