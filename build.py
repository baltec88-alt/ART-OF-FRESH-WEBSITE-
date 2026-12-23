"""Builds public/index.html from template.html and products.csv."""
import csv, html, pathlib
here = pathlib.Path(__file__).parent
IG, SHOPEE, DATE = "https://ig.me/m/art.of.fresh", "https://shopee.ph/art.of.fresh", "20 December 2026"
e = html.escape
rows = list(csv.DictReader((here / "products.csv").open(encoding="utf-8")))

def card(p):
    return (f'<li><a href="{IG}"><figure><img src="img/{e(p["image"])}.jpg" alt="{e(p["brand"])} {e(p["name"])} bottle" '
            f'width="700" height="760" loading="lazy"></figure><b>{e(p["brand"])}</b>'
            f'<span>{e(p["name"])}, {e(p["size"])}</span><strong>₱{int(p["price"]):,}</strong></a></li>')

def line(p):
    return f'<li><b>{e(p["brand"])}</b><span>{e(p["name"])}</span><strong>₱{int(p["price"]):,}</strong></li>'

pick = lambda g, f: "".join(f(p) for p in rows if p["group"] == g)
out = (here / "template.html").read_text(encoding="utf-8")
for k, v in {"HER": pick("her", card), "HIM": pick("him", card), "REPLICA": pick("replica", line),
             "IG": IG, "SHOPEE": SHOPEE, "DATE": DATE}.items():
    out = out.replace("{{" + k + "}}", v)
(here / "public" / "index.html").write_text(out, encoding="utf-8")
