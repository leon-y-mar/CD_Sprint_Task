"""Inyecta data/chilis-data.json en src/chilis.html -> chilis/index.html."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((root / "data/chilis-data.json").read_text())
html = (root / "src/chilis.html").read_text()
assert "/*DATA*/null" in html
out = root / "chilis/index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")))
print(out, out.stat().st_size)
