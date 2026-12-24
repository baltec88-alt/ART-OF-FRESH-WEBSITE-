"""Builds the front page, one page per perfume, the sitemap and the response headers.

Inputs: template.html, perfume.html, products.csv and settings.csv.

Cloudflare runs this on every publish. If something in the lists is wrong it stops with a plain
message, nothing is published, and the version already online stays up.
"""
import base64, csv, hashlib, html, json, pathlib, re, shutil, sys, unicodedata
from urllib.parse import quote

here = pathlib.Path(__file__).parent
public = here / "public"
problems = []
SITE = "https://artoffreshph.com"
SCENTS = ("Fresh", "Floral", "Fruity", "Woody", "Spicy", "Sweet", "Musky")


def read(name, columns):
    with (here / name).open(encoding="utf-8-sig", newline="") as f:
        table = csv.DictReader(f)
        missing = [c for c in columns if c not in (table.fieldnames or [])]
        if missing:
            sys.exit(f"{name}: missing column(s) {', '.join(missing)}")
        # Row 1 is the header. Blank rows are ignored.
        return [(n, {k: (v or "").strip() for k, v in row.items() if k})
                for n, row in enumerate(table, 2) if any(v for v in row.values() if isinstance(v, str))]


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower().replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def check_products(rows):
    seen, shown = set(), []
    for n, p in rows:
        say = lambda text: problems.append(f"products.csv row {n} ({p['brand']} {p['name']}): {text}")
        p["status"] = p["status"].lower() or "available"
        if p["for"] not in ("her", "him", "both", "home"):
            say("for must be her, him, both or home")
        if p["type"] not in ("", "tester", "set"):
            say("type must be empty, tester or set")
        if p["scent"] not in ("", *SCENTS):
            say(f"scent must be empty or one of {', '.join(SCENTS)}")
        if p["pick"] not in ("", "best", "new"):
            say("pick must be empty, best or new")
        if p["shopee"] and not re.fullmatch(r"https://shopee\.ph/[\w.%/-]+", p["shopee"]):
            say("shopee must be empty or a https://shopee.ph/ link without a ? in it")
        if p["status"] not in ("available", "sold out", "hidden"):
            say("status must be available, sold out or hidden")
        for c in ("brand", "name"):
            if not p[c]:
                say(f"{c} is empty")
        price = re.sub(r"[₱,\s]", "", p["price"])
        if not price and not p["image"]:
            p["price"] = ""  # shown as "Ask for price"
        elif not re.fullmatch(r"[0-9]+", price) or not 50 <= int(price) <= 100000:
            say(f"price '{p['price']}' must be a whole peso amount from 50 to 100,000")
        else:
            p["price"] = int(price)
        if p["mall_price"] and not (p["mall_price"].isdigit() and p["price"] and int(p["mall_price"]) > p["price"]):
            say("mall_price must be empty or a whole peso amount above our price")
        if p["image"]:
            if not re.fullmatch(r"[a-z0-9-]+", p["image"]):
                say("image must be a file name in small letters, numbers and dashes, without .webp")
            else:
                for f in (f"{p['image']}.webp", f"{p['image']}-s.webp"):
                    if not (public / "img" / f).is_file():
                        say(f"picture public/img/{f} does not exist")
        if p["photo"] and not (re.fullmatch(r"[a-z0-9-]+", p["photo"]) and (public / "img/shelf" / f"{p['photo']}.webp").is_file()):
            say(f"picture public/img/shelf/{p['photo']}.webp does not exist")
        key = (p["brand"].lower(), p["name"].lower(), p["size"].lower(), p["type"])
        if key in seen:
            say("listed twice")
        seen.add(key)
        p["slug"] = slug(" ".join((p["brand"], p["name"], p["size"], p["type"])))
        if p["status"] != "hidden":
            shown.append(p)
    slugs = [p.get("slug") for p in shown]
    for s in {s for s in slugs if slugs.count(s) > 1}:
        problems.append(f"products.csv: two rows would share the page /p/{s}")
    return shown


def check_settings(rows):
    s = {p["setting"]: p["value"] for _, p in rows}
    for k in ("prices_as_of", "bottles_sold", "five_star_reviews", "instagram_chat", "shopee_shop",
              "payment_methods", "delivery_couriers", "contact_phone", "contact_email"):
        if not s.get(k):
            problems.append(f"settings.csv: {k} is missing")
    # Order buttons may only ever lead to these places, or to WhatsApp on contact_phone.
    for k, start in (("instagram_chat", "https://ig.me/m/"), ("shopee_shop", "https://shopee.ph/")):
        if s.get(k) and not re.fullmatch(re.escape(start) + r"[\w.]+", s[k]):
            problems.append(f"settings.csv: {k} must start with {start}")
    if s.get("contact_phone") and not re.fullmatch(r"09\d{9}", s["contact_phone"].replace(" ", "")):
        problems.append("settings.csv: contact_phone must be an 11-digit mobile number starting with 09")
    if s.get("contact_email") and not re.fullmatch(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", s["contact_email"]):
        problems.append("settings.csv: contact_email is not a complete email address")
    # Names only. This repository is public, so stop anything that looks like an account or phone number.
    for k in ("payment_methods", "delivery_couriers"):
        if re.search(r"\d(?:[ -]?\d){4,}", s.get(k, "")):
            problems.append(f"settings.csv: {k} must hold names only, never account or phone numbers")
    return s


products = check_products(read("products.csv", ["brand", "name", "size", "price", "mall_price", "status", "for", "type", "scent", "pick", "image", "photo", "description", "shopee"]))
settings = check_settings(read("settings.csv", ["setting", "value"]))
# Rows with a picture become the photo cards. Replica rows with a description become the Replica list.
featured = {g: [p for p in products if p["image"] and p["for"] == g] for g in ("her", "him")}
featured["replica"] = [p for p in products if "Replica" in p["brand"] and p["description"] and not p["image"]]
for g, rows in featured.items():
    if not rows:
        problems.append(f"products.csv: at least one '{g}' featured perfume must be showing")
if problems:
    sys.exit("NOT PUBLISHED. Please fix:\n- " + "\n- ".join(problems))

e = html.escape


def full_name(p):
    return p["name"] + (f', {p["size"]}' if p["size"] else "")


def title(p):
    return f'{p["brand"]} {full_name(p)}' + (" (tester)" if p["type"] == "tester" else "")


tel = "+63" + settings["contact_phone"].replace(" ", "")[1:]


def whatsapp(message):
    return f"https://wa.me/{tel[1:]}?text={quote(message)}"


def order_link(p):
    if p["status"] == "sold out":
        return whatsapp(f"Hi Art of Fresh! When will the {title(p)} be back in stock?")
    if p["price"] == "":
        return whatsapp(f"Hi Art of Fresh! How much is the {title(p)}, and is it available?")
    return whatsapp(f'Hi Art of Fresh! I’d like to order the {title(p)} for ₱{p["price"]:,}. Is it available?')


def item(p, inner, attrs=""):
    """One perfume: the picture and name open its own page, the button opens WhatsApp."""
    out = p["status"] == "sold out"
    word = "Ask" if out or p["price"] == "" else "Order"
    return (f'<li{" class=out" if out else ""}{attrs}><a href="p/{p["slug"]}">{inner}</a>'
            f'<a class="wa" href="{e(order_link(p))}" aria-label="{word}: {e(title(p))}, on WhatsApp">{word}</a></li>')


def price(p):
    if p["price"] == "" and p["status"] != "sold out":
        return "<strong class=ask>Ask for price</strong>"
    if p["status"] == "sold out":
        return "<strong>Sold out</strong>"
    mall = f' <s><small>Mall</small> ₱{int(p["mall_price"]):,}</s>' if p["mall_price"] else ""
    return f'<strong>₱{p["price"]:,}{mall}</strong>'


def card(p):
    img = f'img/{p["image"]}'
    return item(p, f'<figure><img src="{img}.webp" srcset="{img}-s.webp 400w, {img}.webp 700w" '
                   f'sizes="(max-width:900px) 45vw, 290px" alt="{e(p["brand"])} {e(p["name"])} bottle" '
                   f'width="700" height="760" loading="lazy"></figure><b>{e(p["brand"])}</b>'
                   f'<span>{e(full_name(p))}</span>'
                   f'{"<q>" + e(p["description"]) + "</q>" if p["description"] else ""}{price(p)}')


def line(p):
    return item(p, f'<b>{e(p["name"])}</b><span>{e(p["description"])}</span>{price(p)}')


def picture(p):
    return f'img/shelf/{p["photo"]}.webp' if p["photo"] else f'img/{p["image"]}-s.webp' if p["image"] else ""


def kind(p):
    ml = re.fullmatch(r"([\d.]+)ml", p["size"])
    return p["type"] or ("small" if ml and float(ml[1]) <= 30 else "")


KINDS = {"tester": "Tester", "set": "Set", "small": "Small size"}


def row(p):
    tag = KINDS.get(kind(p))
    data = "".join(f' data-{k}="{e(str(v))}"' for k, v in
                   {"b": p["brand"], "f": p["for"], "s": p["scent"], "t": kind(p), "p": p["price"], "k": p["pick"]}.items() if v)
    src = picture(p)
    img = f'<img src="{src}" alt="" width="360" height="{360 if p["photo"] else 391}" loading="lazy">' if src else ""
    return item(p, f'{img}<b>{e(p["brand"])}</b><span>{e(full_name(p))}{f" <u>{tag}</u>" if tag else ""}</span>{price(p)}', data)


names = lambda k: "".join(f"<li>{e(n.strip())}</li>" for n in settings[k].split(";") if n.strip())
pick = lambda g, f: "".join(f(p) for p in featured[g])
everything = sorted(products, key=lambda p: (not picture(p), p["brand"].lower(), p["name"].lower(), p["type"]))
options = lambda values: "".join(f"<option>{e(v)}</option>" for v in values)
out = (here / "template.html").read_text(encoding="utf-8")
for k, v in {"HER": pick("her", card), "HIM": pick("him", card), "REPLICA": pick("replica", line),
             "ALL": "".join(row(p) for p in everything), "COUNT": str(len(everything)),
             "BRANDS": options(sorted({p["brand"] for p in everything}, key=str.lower)),
             "SCENTS": options(s for s in SCENTS if any(p["scent"] == s for p in products)),
             "IG": e(settings["instagram_chat"]), "SHOPEE": e(settings["shopee_shop"]), "DATE": e(settings["prices_as_of"]),
             "SOLD": e(settings["bottles_sold"]), "STARS": e(settings["five_star_reviews"]),
             "PAY": names("payment_methods"), "COURIERS": names("delivery_couriers"),
             "PHONE": e(settings["contact_phone"]), "TEL": tel,
             "WA": e(whatsapp("Hi Art of Fresh! I’d like to order a perfume.")),
             "WA_REPLICA": e(whatsapp("Hi Art of Fresh! I’d like to ask about Maison Margiela Replica.")),
             "WA_TRADE": e(whatsapp("Hi Art of Fresh! I’d like to ask about wholesale prices.")),
             "EMAIL": e(settings["contact_email"])}.items():
    out = out.replace("{{" + k + "}}", v)


# Stamp each picture and font link with its contents, so browsers never reuse an outdated copy.
def stamp(m):
    return f"{m[0]}?v={hashlib.md5((public / m[0]).read_bytes()).hexdigest()[:8]}"


out = re.sub(r"\b(?:img|fonts)/[\w-]+\.(?:webp|png|woff2)", stamp, out)
(public / "index.html").write_text(out, encoding="utf-8")


# One page per perfume, so each can be found on Google, shared, and counted in the visit figures.
def perfume_page(p):
    src, name = picture(p), title(p)
    facts = {"For": {"her": "Her", "him": "Him", "both": "Everyone"}.get(p["for"]), "Scent group": p["scent"],
             "Size": p["size"], "Type": KINDS.get(kind(p))}
    alike = [q for q in everything if q is not p and q["for"] in (p["for"], "both") and p["for"] != "home"
             and (q["brand"] == p["brand"] or (p["scent"] and q["scent"] == p["scent"]))]
    alike.sort(key=lambda q: (q["brand"] != p["brand"], not picture(q)))
    cost = f' for ₱{p["price"]:,}' if p["price"] and p["status"] != "sold out" else ""
    data = {"@context": "https://schema.org", "@type": "Product", "name": name, "url": f'{SITE}/p/{p["slug"]}',
            "brand": {"@type": "Brand", "name": p["brand"]}}
    if src:
        data["image"] = f"{SITE}/{src}"
    if p["price"]:
        data["offers"] = {"@type": "Offer", "price": p["price"], "priceCurrency": "PHP", "url": data["url"],
                          "availability": "https://schema.org/" + ("OutOfStock" if p["status"] == "sold out" else "InStock"),
                          "seller": {"@type": "Organization", "name": "Art of Fresh"}}
    values = {"TITLE": e(name), "SUMMARY": e(f"{name}{cost} from Art of Fresh, Philippines. Order on WhatsApp or Shopee."),
              "URL": data["url"], "SHARE": f'{SITE}/{src or "img/share.jpg"}',
              "DATA": json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"),
              "PICTURE": f'<img src="/{src}" alt="{e(name)}" width="360" height="{360 if p["photo"] else 391}">' if src else "",
              "BARE": "" if src else " bare", "BRAND": e(p["brand"]), "NAME": e(full_name(p)), "PRICE": price(p),
              "QUOTE": f'<p class="say">{e(p["description"])}</p>' if p["description"] else "",
              "FACTS": "".join(f"<div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in facts.items() if v),
              "ORDER": e(order_link(p)), "WORD": "Order on WhatsApp" if cost else "Ask on WhatsApp",
              "SHOPEE": e(p["shopee"] or settings["shopee_shop"]), "SHOPEE_WORD": "Buy on Shopee" if p["shopee"] else "Visit our Shopee shop",
              "PAY": e(settings["payment_methods"].replace(";", ",")), "DATE": e(settings["prices_as_of"]),
              "ALIKE": "<h2>You may also like</h2><ul>" + "".join(
                  f'<li><a href="/p/{q["slug"]}"><b>{e(q["brand"])}</b><span>{e(full_name(q))}</span>{price(q)}</a></li>'
                  for q in alike[:4]) + "</ul>" if alike else ""}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], perfume_template)


perfume_template = re.sub(r"\b(?:img|fonts)/[\w-]+\.(?:webp|png|woff2)", stamp, (here / "perfume.html").read_text(encoding="utf-8"))
shutil.rmtree(public / "p", ignore_errors=True)
(public / "p").mkdir()
for p in products:
    (public / "p" / f'{p["slug"]}.html').write_text(perfume_page(p), encoding="utf-8")
(public / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{SITE}/{path}</loc></url>\n" for path in ["", *(f'p/{p["slug"]}' for p in products)])
    + "</urlset>\n", encoding="utf-8")


# Tell browsers to run only the exact styles and script written here, plus Cloudflare's own visit counter.
def hashes(tag):
    found = set()
    for page in ("index.html", "404.html", f'p/{products[0]["slug"]}.html'):
        for body in re.findall(rf"<{tag}>(.*?)</{tag}>", (public / page).read_text(encoding="utf-8"), re.S):
            found.add("'sha256-" + base64.b64encode(hashlib.sha256(body.encode()).digest()).decode() + "'")
    return " ".join(sorted(found))


policy = (f"default-src 'none'; script-src {hashes('script')} https://static.cloudflareinsights.com; style-src {hashes('style')}; img-src 'self'; font-src 'self'; "
          "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests")
(public / "_headers").write_text(f"""/*
  Content-Security-Policy: {policy}
  Strict-Transport-Security: max-age=15552000
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), clipboard-write=()
""", encoding="utf-8")
print(f"Built the page with {len(products)} perfumes.")
