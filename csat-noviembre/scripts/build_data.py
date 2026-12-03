"""Parse raw CSAT exports, code themes, compute metrics -> data/csat.json"""
import re, json, math, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
raw = (ROOT / "data" / "raw.txt").read_text(encoding="utf-8")

ROW = re.compile(
    r'(?P<c>.*?),(?P<b>CH|MT|PB|SB|WT),(?P<t>(?:CH|MT|PB|SB) ?\d+[^,]*),'
    r'(?P<ch>ONLINE|APP),(?P<d>\d{1,2}/\d{1,2}/\d{4}),(?P<s>[1-5])(?= |$)'
)

rows = []
for block in raw.split("### ")[1:]:
    head, body = block.split("\n", 1)
    brand, score = head.split()
    body = body.strip()
    n = 0
    for m in ROW.finditer(body):
        c = m["c"].strip()
        if c.startswith('"') and c.endswith('"'):
            c = c[1:-1]
        c = c.replace('""', '"').strip()
        mo, da, yr = map(int, m["d"].split("/"))
        assert m["b"] == brand and m["s"] == score, (head, m.group(0))
        rows.append(dict(brand=brand, store=m["t"].strip(), channel=m["ch"],
                         date=f"{yr}-{mo:02d}-{da:02d}", month=mo, score=int(score), comment=c))
        n += 1
    print(head, n)

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")

# Theme taxonomy (multi-label, keyword rules, reviewed manually)
THEMES = {
    "tiempo":      ("Demora / tiempo de entrega", r"demor|tard|lento|lentitud|espera|esperando|1 ?h|una hora|hora y|minutos|min\b|no llega|nunca lleg|no ha llegado|sin llegar|aun no|no avanza|muy largo|rapido|rapidez|puntual|a tiempo|no va a llegar|no llego mi pedido|no llego el producto|^no llego$|no entregaron|tiempo de entrega|asignen|asignado|asignan|tres horas"),
    "incompleto":  ("Pedido incompleto / faltantes", r"incomplet|falt|no (me )?(vino|vinieron|llego|llegaron|trajeron|mandaron|enviaron|dieron|recibi|han llegado|han colocado)|olvid|solo me (llego|entregaron)|sin (azucar|canitas)|ni (cuchara|sorbetes)|me llego 14|no pusieron|no colocaron|no reni|no me lo trajeron|no le lso dieron|no\\.me vino|no me pusieron|me vino salsa"),
    "error":       ("Pedido errado / mal preparado", r"equivoc|otra gaseosa|gaseosa correcta|otra cosa|no es lo que|incorrect|no era|diferente|no corresponde|tamano|grande y pag|venti|cualquier cosa|lo pedi sin|semi crocante|mezclado|stevia|no fueron los correctos|no licuadas|en lugar de|con crema batida|no tenia mucha crema|sin crema|no estuvo correctamente|helada con hielo|que no eran|chocolucuma|me dieron un plato|me pusieron barquillo|robado|no son|reemplaz|red velvet|mal$|comida mal"),
    "calidad":     ("Calidad / temperatura del producto", r"fri[oa]s?\b|frio|sabor|crud|quemad|acid|aguad|duro|cocido|aceite|helada\b|deteriorad|papel|dulces|redujo|chico|mitad|malograda"),
    "empaque":     ("Empaque / derrames", r"derram|desparram|roto|rota|aplastad|abiert|bolsa"),
    "promo":       ("Promos, cupones y costo de delivery", r"cupon|codigo|descuento|dscto|delivery gratis|gratis|60 soles|s/ ?60|mas de 60|promo|cobra|cobro|caro|precio de delivery|6\.50|6\+|monto|bono|chfree|ofertas|34\.9|2\.90|mayores a 100|20 ?nuevos|20%|50%"),
    "plataforma":  ("App / web / pagos", r"web|pagina|interfaz|\bapp\b|\bapo\b|aplicacion|aplicativo|password|pagar|pago\b|pagos|tarjeta|targeta|trajeta|yape|plin|sistema|registr|direccion cuando|se bloquea|se borra|escoger el local|desplaz|pasarela|sms|consentimiento|recargar|eliminar la direccion|lugar de donde|sitio web|didactico|facil|sencill|facilisimo|practico|agil|amigable"),
    "tracking":    ("Tracking y comunicación del pedido", r"seguimiento|actualiz|estado|entregado|hora estimada|tiempo estimado|no dicen el tiempo|visibilidad|nadie llama|numero|preparando|ya estaba afuera|ya estaba aqui|esta afuera|sale que llego|que hago|recorrido|no figura|hora .*listo|preguntaron la hora|canales de comunicacion|me llamaron|llamaron"),
    "rider":       ("Repartidor / ruteo", r"repartidor|motorizado|rider|courrier|driver|otras direcciones|otra direccion|tienda (del olivar|mas lejana)|3 marcas|tercer punto|dando vueltas|sin moverse|mal la direccion|su moto|trato del delivery|personal de delivery|chico del delivery"),
    "loyalty":     ("Rewards / fidelización", r"(?<!galletas de )estrellas|reward|beneficio|bebidas gratis|starbucks card|lunes|micumple|clientes registrados|bonus"),
    "catalogo":    ("Catálogo y personalización", r"personaliz|opcion|no hay|no hubo|cool foam|cold foam|galletas|muffin|cuchareables|escoger que|escoger salsas|proteic|variedad|encuentro|encontre|merch|modificacion|cantidad azucar|agregar comentarios|correccion|picante"),
    "soporte":     ("Encuesta usada como canal de soporte", r"quiero cambiar|puedo recoger|equive|agregar mi dni|necesito (ayuda|cancelar)|deseo cancelar|quisiera cancelar|a la espera|me la enviaran|que hago|como se soluciona|piensan que es un pedido|quiero cambiarlo"),
    "atencion":    ("Atención / servicio general", r"atencion|servicio|amable|amabilidad|esmero|ayuda|reclamo|devolucion|reintegro|cancel"),
}
NEG_ONLY = {"tiempo"}  # positive mentions of speed counted separately
POS_SPEED = r"(?<!sea mas )rapid|puntual|a tiempo|buen tiempo|hora aproximada"
POS_EASE = r"facil|sencill|practico|agil|amigable|didactico|clara|buena estructura"

for r in rows:
    t = norm(r["comment"])
    r["has_comment"] = bool(t) and t != "[mensaje personal no relacionado]"
    themes = []
    if r["has_comment"]:
        for k, (_, pat) in THEMES.items():
            if re.search(pat, t):
                themes.append(k)
        # speed praise in high scores is not a "delay" complaint
        if r["score"] >= 4 and "tiempo" in themes and re.search(POS_SPEED, t) and not re.search(r"demor|lento|tard", t):
            themes.remove("tiempo")
        if r["score"] >= 4 and "plataforma" in themes and re.search(POS_EASE, t) and not re.search(r"no |bloquea|falla", t):
            themes.remove("plataforma")
    # manual overrides after review of false positives
    if re.search(r"faltaba 4 soles|no recibi el cupon", t) and "incompleto" in themes: themes.remove("incompleto")
    if re.search(r"^no llego (mi pedido|el producto)$|^no llego$", t):
        themes = [x for x in themes if x != "incompleto"] + (["tiempo"] if "tiempo" not in themes else [])
    if re.search(r"galletas de estrellas", t) and "loyalty" in themes: themes.remove("loyalty")
    r["themes"] = themes
    r["praise_speed"] = r["has_comment"] and r["score"] >= 4 and bool(re.search(POS_SPEED, t))
    r["praise_ease"] = r["has_comment"] and r["score"] >= 4 and bool(re.search(POS_EASE, t))

(ROOT / "data" / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "data" / "themes.json").write_text(json.dumps({k: v[0] for k, v in THEMES.items()}, ensure_ascii=False), encoding="utf-8")
print("total rows", len(rows))
