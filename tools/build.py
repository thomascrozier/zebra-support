#!/usr/bin/env python3
"""Génère les pages du site zebra-musicapp.com dans les cinq langues de l'app.

    python3 tools/build.py

Le contenu vit dans tools/content/<langue>.py, les gabarits ici. Le script
écrit les pages HTML à leur place (racine pour l'anglais, /fr/, /de/, /es/,
/it/), les captures réduites dans assets/screens/, puis sitemap.xml et
robots.txt. GitHub Pages sert le résultat tel quel : on commite les pages
générées. Ne pas modifier les pages à la main, elles seraient écrasées.

Les pages de repli des liens universels (/challenge/, /group/, /lesson/) et
.well-known/ ne sont pas touchées.
"""
import html
import importlib.util
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "tools", "content")
SITE = "https://zebra-musicapp.com"
APP_ID = "6756319231"

# Jeton de fournisseur d'App Store Connect (Analyses > Campagnes > « Générer un
# lien »). Vide : les liens vers l'App Store partent sans jeton de campagne.
PROVIDER_TOKEN = os.environ.get("ZEBRA_PT", "")

UPDATED_ISO = "2026-12-04"
VERSION = "1.24"
MIN_IOS = "17.6"

# Captures de la 1.24, iPhone 6,3 pouces, générées par scripts/app_store_assets.sh
# dans le dépôt de l'app. Chemin relatif : les deux dépôts sont voisins.
SHOTS_SRC = os.path.join(ROOT, "..", "..", "Zebra-iOS", "Zebra", "fastlane",
                         "appstore", VERSION, "captures", "iphone-6.3")

LANGS = ["en", "fr", "de", "es", "it"]
if os.environ.get("ZEBRA_LANGS"):  # pour essayer une partie des langues
    LANGS = os.environ["ZEBRA_LANGS"].split(",")
STORE_LOCALE = {"en": "en-US", "fr": "fr-FR", "de": "de-DE", "es": "es-ES", "it": "it-IT"}
STORE_CC = {"en": "us", "fr": "fr", "de": "de", "es": "es", "it": "it"}
OG_LOCALE = {"en": "en_US", "fr": "fr_FR", "de": "de_DE", "es": "es_ES", "it": "it_IT"}

# Les pages, dans l'ordre du menu. Chaque langue donne son adresse (slug).
PAGE_KEYS = ["home", "read", "bass", "rhythm", "ear", "theory", "kids", "midi", "faq"]

APPLE_SVG = ('<svg viewBox="0 0 384 512" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>')


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, os.path.join(CONTENT, lang + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.C


def esc(s):
    return html.escape(s, quote=True)


def page_path(lang, key, C):
    """Chemin servi, avec la barre oblique finale ("/", "/fr/cle-de-fa/")."""
    prefix = "/" if lang == "en" else "/%s/" % lang
    slug = C["pages"][key]["slug"]
    return prefix if not slug else "%s%s/" % (prefix, slug)


def store_url(lang, campaign):
    url = "https://apps.apple.com/%s/app/zebra-read-music-theory/id%s" % (STORE_CC[lang], APP_ID)
    if PROVIDER_TOKEN:
        url += "?pt=%s&ct=%s&mt=8" % (PROVIDER_TOKEN, campaign)
    return url


def badge(lang, C, campaign, cls="appstore"):
    return ('<a class="%s" href="%s">%s<span><span class="small">%s</span>'
            '<span class="big">App Store</span></span></a>') % (
        cls, esc(store_url(lang, campaign)), APPLE_SVG, esc(C["ui"]["badge_small"]))


def shot(lang, name, alt):
    return ('<figure class="shot"><img src="/assets/screens/%s/%s.jpg" width="540" height="1174" '
            'loading="lazy" alt="%s" /></figure>') % (lang, name, esc(alt))


def app_jsonld(lang, C, url):
    data = {
        "@context": "https://schema.org",
        "@type": "MobileApplication",
        "name": "Zebra",
        "alternateName": "Zebra Music",
        "url": SITE + "/",
        "description": C["app_description"],
        "operatingSystem": "iOS %s+" % MIN_IOS,
        "applicationCategory": "EducationalApplication",
        "applicationSubCategory": "Music education",
        "softwareVersion": VERSION,
        "dateModified": UPDATED_ISO,
        "inLanguage": ["en", "fr", "de", "es", "it"],
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        "downloadUrl": "https://apps.apple.com/app/id%s" % APP_ID,
        "installUrl": "https://apps.apple.com/app/id%s" % APP_ID,
        "image": SITE + "/assets/app-icon.png",
        "screenshot": SITE + "/assets/screens/%s/03_jeux.jpg" % lang,
        "publisher": {"@type": "Organization", "name": "Zebra Music", "url": SITE + "/",
                      "email": "zebra.music@outlook.fr"},
        "mainEntityOfPage": url,
    }
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def faq_jsonld(faq):
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
                           for q, a in faq]}
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def strip_tags(s):
    import re
    return re.sub(r"<[^>]+>", "", s)


def render(lang, key, C, ALL):
    P = C["pages"][key]
    ui = C["ui"]
    path = page_path(lang, key, C)
    url = SITE + path
    campaign = "site-%s-%s" % (lang, key)

    alternates = "\n".join(
        '<link rel="alternate" hreflang="%s" href="%s%s" />' % (l, SITE, page_path(l, key, ALL[l]))
        for l in LANGS)
    alternates += '\n<link rel="alternate" hreflang="x-default" href="%s%s" />' % (
        SITE, page_path("en", key, ALL["en"]))

    nav_topics = "".join(
        '<a href="%s"%s>%s</a>' % (page_path(lang, k, C), ' aria-current="page"' if k == key else "",
                                   esc(C["pages"][k]["nav"]))
        for k in PAGE_KEYS if k != "home")
    lang_links = "".join(
        '<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (
            page_path(l, key, ALL[l]), l, l, ' aria-current="true"' if l == lang else "",
            ALL[l]["ui"]["lang_name"])
        for l in LANGS)

    facts = "".join('<li><strong>%s</strong> %s</li>' % (esc(a), esc(b)) for a, b in ui["facts"])

    body = []
    # En-tête de la page : la question en titre, la réponse tout de suite.
    hero_shot = shot(lang, P["shot"], P.get("shot_alt", P["h1"])) if P.get("shot") else ""
    body.append('<section class="hero"><div class="wrap hero-grid"><div>')
    if key != "home":
        body.append('<p class="crumbs"><a href="%s">Zebra</a> › %s</p>' % (
            page_path(lang, "home", C), esc(P["nav"])))
    body.append('<h1>%s</h1>' % P["h1"])
    body.append('<p class="lead">%s</p>' % P["lead"])
    body.append('<div class="pill-row">%s<span class="price-pill">%s</span></div>' % (
        badge(lang, C, campaign), esc(ui["price_pill"])))
    body.append('<p class="updated">%s</p>' % esc(ui["updated"]))
    body.append('</div>%s</div></section>' % hero_shot)

    if key == "home":
        body.append('<section class="tight"><div class="wrap"><div class="stats">%s</div></div></section>' %
                    "".join('<div class="stat"><div class="num">%s</div><div class="lbl">%s</div></div>' % (
                        esc(n), esc(l)) for n, l in ui["stats"]))

    for sec in P["sections"]:
        h2, content = sec[0], sec[1]
        extra = sec[2] if len(sec) > 2 else None
        inner = '<h2>%s</h2>%s' % (h2, content)
        if extra:
            inner = '<div class="split"><div>%s</div>%s</div>' % (inner, shot(lang, extra[0], extra[1]))
        body.append('<section><div class="wrap prose">%s</div></section>' % inner)

    if key == "home":
        cards = "".join(
            '<a class="topic" href="%s"><h3>%s</h3><p>%s</p></a>' % (
                page_path(lang, k, C), esc(C["pages"][k]["nav"]), esc(C["pages"][k]["card"]))
            for k in PAGE_KEYS if k not in ("home", "faq"))
        body.append('<section><div class="wrap"><h2 class="sec-title">%s</h2><div class="topics">%s</div></div></section>' % (
            esc(ui["topics_title"]), cards))

    faq = P.get("faq", [])
    if faq:
        items = "".join('<details%s><summary>%s</summary><div>%s</div></details>' % (
            " open" if i == 0 else "", esc(q), a) for i, (q, a) in enumerate(faq))
        body.append('<section><div class="wrap prose"><h2>%s</h2><div class="faq">%s</div></div></section>' % (
            esc(P.get("faq_title", ui["faq_title"])), items))

    body.append('<section><div class="wrap prose"><h2>%s</h2><ul class="facts">%s</ul></div></section>' % (
        esc(ui["facts_title"]), facts))

    if key == "home":
        body.append(C["support_html"])

    body.append('<section><div class="final"><h2>%s</h2><p>%s</p>%s</div></section>' % (
        esc(ui["final_title"]), esc(ui["final_text"]), badge(lang, C, campaign + "-bas")))

    jsonld = app_jsonld(lang, C, url)
    if faq:
        jsonld += "\n" + faq_jsonld(faq)

    og_image = SITE + "/assets/og-home.jpg"
    return TEMPLATE.format(
        lang=lang, title=esc(P["title"]), description=esc(P["description"]), url=url,
        alternates=alternates, og_locale=OG_LOCALE[lang], og_image=og_image,
        jsonld=jsonld, home=page_path(lang, "home", C), nav_topics=nav_topics,
        lang_links=lang_links, cta=esc(ui["cta"]), store=esc(store_url(lang, campaign + "-menu")),
        body="\n".join(body), footer=C["footer_html"], css=CSS, menu=esc(ui["menu"]),
        langs_label=esc(ui["langs_label"]), app_id=APP_ID)


TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title}</title>
<meta name="description" content="{description}" />
<link rel="canonical" href="{url}" />
{alternates}
<meta name="theme-color" content="#FF5E00" />
<meta name="apple-itunes-app" content="app-id={app_id}" />
<link rel="icon" type="image/png" href="/assets/app-icon.png" />
<link rel="apple-touch-icon" href="/assets/app-icon.png" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Zebra Music" />
<meta property="og:locale" content="{og_locale}" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{description}" />
<meta property="og:image" content="{og_image}" />
<meta property="og:url" content="{url}" />
<meta name="twitter:card" content="summary_large_image" />
{jsonld}
<style>{css}</style>
</head>
<body>
<header class="nav">
  <div class="nav-inner">
    <a class="brand" href="{home}"><img src="/assets/app-icon.png" alt="" width="36" height="36" /><span>Zebra Music</span></a>
    <a class="nav-cta" href="{store}">{cta}</a>
    <details class="menu"><summary>{menu}</summary>
      <div class="menu-panel"><nav>{nav_topics}</nav>
      <p class="langs-label">{langs_label}</p><nav class="lang-row">{lang_links}</nav></div>
    </details>
  </div>
</header>
<main>
{body}
</main>
{footer}
</body>
</html>
"""

CSS = """
:root{--orange:#FF5E00;--amber:#FFA600;--bg:#14100d;--bg-2:#1c1713;--card:#221c17;--card-2:#2a221c;--line:rgba(255,166,0,.14);--text:#f4ede6;--muted:#b6a99b;--grad:linear-gradient(135deg,var(--amber),var(--orange));--radius:20px}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.65;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:var(--amber);text-decoration:none}a:hover{text-decoration:underline}
h1,h2,h3{line-height:1.2;margin:0}
section{padding:44px 16px}section.tight{padding-top:0}
.wrap{max-width:1080px;margin:0 auto}
header.nav{position:sticky;top:0;z-index:50;backdrop-filter:saturate(180%) blur(14px);-webkit-backdrop-filter:saturate(180%) blur(14px);background:rgba(20,16,13,.82);border-bottom:1px solid var(--line)}
.nav-inner{max-width:1080px;margin:0 auto;display:flex;align-items:center;gap:12px;padding:10px 16px;position:relative}
.brand{display:flex;align-items:center;gap:10px;color:var(--text);font-weight:700;font-size:18px}
.brand:hover{text-decoration:none}.brand img{border-radius:9px}
.nav-cta{margin-left:auto;background:var(--grad);color:#1a1208!important;padding:8px 16px;border-radius:999px;font-weight:700;font-size:14px;white-space:nowrap}
.nav-cta:hover{text-decoration:none;filter:brightness(1.05)}
.menu summary{list-style:none;cursor:pointer;color:var(--muted);font-weight:600;font-size:15px;padding:8px 12px;border:1px solid var(--line);border-radius:999px}
.menu summary::-webkit-details-marker{display:none}
.menu[open] summary{color:var(--text)}
.menu-panel{position:absolute;top:100%;right:16px;left:16px;max-width:640px;margin:6px 0 0 auto;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;box-shadow:0 20px 50px rgba(0,0,0,.5)}
.menu-panel>nav:first-child{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:2px}
.menu-panel>nav:first-child a{color:var(--text);padding:8px 10px;border-radius:10px;font-size:15px}
.menu-panel>nav:first-child a:hover,.menu-panel>nav:first-child a[aria-current]{background:var(--card-2);text-decoration:none}
.langs-label{color:var(--muted);font-size:13px;margin:12px 0 0 10px}
.lang-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.lang-row a{border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:14px;color:var(--muted)}
.lang-row a[aria-current]{color:var(--text);border-color:rgba(255,166,0,.5)}
.hero{padding-top:44px}
.hero-grid{display:grid;grid-template-columns:1.25fr .75fr;gap:40px;align-items:center}
.crumbs{color:var(--muted);font-size:14px;margin:0 0 10px}
.hero h1{font-size:44px;font-weight:800;letter-spacing:-1px;margin-bottom:16px}
.lead{font-size:19px;color:var(--text);opacity:.92;margin:0 0 26px}
.updated{color:var(--muted);font-size:13px;margin:14px 0 0}
.shot{margin:0;text-align:center}
.shot img{width:100%;max-width:300px;height:auto;border-radius:22px;box-shadow:0 20px 50px rgba(0,0,0,.55);border:1px solid var(--line)}
.appstore{display:inline-flex;align-items:center;gap:12px;background:#000;color:#fff!important;padding:12px 20px 12px 16px;border-radius:14px;border:1px solid rgba(255,255,255,.18)}
.appstore:hover{text-decoration:none;filter:brightness(1.15)}
.appstore svg{width:26px;height:26px;fill:#fff}
.appstore .small{font-size:11px;line-height:1;opacity:.85;display:block;margin-bottom:3px}
.appstore .big{font-size:20px;font-weight:600;line-height:1}
.pill-row{display:flex;gap:14px;flex-wrap:wrap;align-items:center}
.price-pill{font-size:14px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:8px 14px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:20px;text-align:center}
.stat .num{font-size:30px;font-weight:800;background:var(--grad);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.stat .lbl{font-size:13px;color:var(--muted)}
.prose{max-width:820px}
.prose h2,.sec-title{font-size:28px;font-weight:800;letter-spacing:-.4px;margin-bottom:14px}
.prose h3{font-size:19px;margin:22px 0 8px}
.prose p,.prose li{color:#e6ddd4;font-size:17px}
.prose ul,.prose ol{padding-left:22px}
.prose table{width:100%;border-collapse:collapse;margin:14px 0;font-size:16px;display:block;overflow-x:auto}
.prose th,.prose td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
.prose th{background:var(--card);color:var(--text)}
.split{display:grid;grid-template-columns:1fr 260px;gap:36px;align-items:start}
.note{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--orange);border-radius:12px;padding:14px 16px;margin:16px 0}
.topics{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.topic{display:block;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:20px;color:var(--text)}
.topic:hover{text-decoration:none;background:var(--card-2);border-color:rgba(255,166,0,.4)}
.topic h3{font-size:18px;margin-bottom:6px;color:var(--amber)}
.topic p{color:var(--muted);font-size:15px;margin:0}
.faq details{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin-bottom:10px}
.faq summary{cursor:pointer;font-weight:700;font-size:17px}
.faq details>div{color:#e6ddd4;margin-top:8px}
.faq details>div p{margin:0 0 8px}
.facts{list-style:none;padding:0!important;display:grid;grid-template-columns:repeat(2,1fr);gap:8px 24px}
.facts li{border-bottom:1px solid var(--line);padding:6px 0;font-size:16px!important}
.facts strong{color:var(--amber);margin-right:6px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:28px;margin-bottom:18px}
.panel h2{font-size:22px;margin-bottom:12px}.panel p{color:var(--muted);margin:0 0 10px}
.contact-btn{display:inline-block;background:var(--grad);color:#1a1208;font-weight:700;padding:11px 22px;border-radius:999px}
.final{text-align:center;background:var(--grad);border-radius:28px;padding:48px 24px;color:#1a1208;margin:0 auto;max-width:1080px}
.final h2{font-size:30px;font-weight:800;margin-bottom:10px}
.final p{font-size:18px;opacity:.85;margin:0 auto 24px;max-width:520px}
.final .appstore{background:#1a1208}
footer.site{border-top:1px solid var(--line);padding:32px 16px;color:var(--muted);font-size:14px}
.foot-inner{max-width:1080px;margin:0 auto}
.foot-inner a{color:var(--muted)}
.foot-cols{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-bottom:18px}
.foot-cols a{display:block;padding:2px 0}
@media (max-width:860px){.hero-grid,.split{grid-template-columns:1fr;gap:24px}.hero h1{font-size:34px}.lead{font-size:18px}.topics{grid-template-columns:1fr 1fr}.stats{grid-template-columns:repeat(2,1fr)}.shot img{max-width:240px}.foot-cols{grid-template-columns:1fr 1fr}}
@media (max-width:560px){.topics,.facts{grid-template-columns:1fr}.prose h2,.sec-title{font-size:24px}.brand span{display:none}}
"""


def footer_html(lang, C, ALL):
    ui = C["ui"]
    topics = "".join('<a href="%s">%s</a>' % (page_path(lang, k, C), esc(C["pages"][k]["nav"]))
                     for k in PAGE_KEYS if k != "home")
    langs = "".join('<a href="%s" hreflang="%s" lang="%s">%s</a>' % (
        page_path(l, "home", ALL[l]), l, l, ALL[l]["ui"]["lang_name"]) for l in LANGS)
    return ('<footer class="site"><div class="foot-inner"><div class="foot-cols">'
            '<div><strong>Zebra Music</strong>%s</div><div><strong>%s</strong>%s</div>'
            '<div><strong>%s</strong><a href="%s#support">%s</a><a href="%s#privacy">%s</a>'
            '<a href="mailto:zebra.music@outlook.fr">zebra.music@outlook.fr</a></div></div>'
            '<p>%s</p></div></footer>') % (
        topics, esc(ui["langs_label"]), langs, esc(ui["help"]), page_path(lang, "home", C),
        esc(ui["support"]), page_path(lang, "home", C), esc(ui["privacy"]), esc(ui["copyright"]))


def make_shots():
    """Réduit les captures de la 1.24 (1206 px) à 540 px en JPEG, par langue."""
    out_root = os.path.join(ROOT, "assets", "screens")
    if not os.path.isdir(SHOTS_SRC):
        print("captures introuvables (%s) : on garde celles déjà générées" % SHOTS_SRC)
        return
    for lang in LANGS:
        src = os.path.join(SHOTS_SRC, STORE_LOCALE[lang])
        dst = os.path.join(out_root, lang)
        os.makedirs(dst, exist_ok=True)
        for f in sorted(os.listdir(src)):
            if not f.endswith(".png"):
                continue
            out = os.path.join(dst, f[:-4] + ".jpg")
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "72",
                            "-Z", "1174", os.path.join(src, f), "--out", out],
                           check=True, capture_output=True)


def write(path, text):
    full = os.path.join(ROOT, path.lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(text)
    return full


def sitemap(ALL):
    urls = []
    for key in PAGE_KEYS:
        for lang in LANGS:
            alts = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>' % (
                l, SITE, page_path(l, key, ALL[l])) for l in LANGS)
            alts += '<xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>' % (
                SITE, page_path("en", key, ALL["en"]))
            urls.append("<url><loc>%s%s</loc><lastmod>%s</lastmod>%s</url>" % (
                SITE, page_path(lang, key, ALL[lang]), UPDATED_ISO, alts))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n%s\n</urlset>\n') % "\n".join(urls)


ROBOTS = """# zebra-musicapp.com : tout est public, y compris pour les moteurs et les IA.
User-agent: *
Content-Signal: search=yes, ai-input=yes, ai-train=yes
Allow: /

Sitemap: https://zebra-musicapp.com/sitemap.xml
"""


def main():
    ALL = {l: load(l) for l in LANGS}
    for l in LANGS:
        missing = [k for k in PAGE_KEYS if k not in ALL[l]["pages"]]
        if missing:
            sys.exit("%s : pages manquantes %s" % (l, missing))
    make_shots()
    # Image d'aperçu pour les réseaux : la capture des jeux en anglais suffit.
    og = os.path.join(ROOT, "assets", "og-home.jpg")
    if not os.path.exists(og):
        shutil.copy(os.path.join(ROOT, "assets", "screens", "en", "03_jeux.jpg"), og)
    written = []
    for lang in LANGS:
        C = ALL[lang]
        C["footer_html"] = footer_html(lang, C, ALL)
        for key in PAGE_KEYS:
            written.append(write(page_path(lang, key, C), render(lang, key, C, ALL)))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(sitemap(ALL))
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(ROBOTS)
    print("%d pages, sitemap.xml, robots.txt" % len(written))


if __name__ == "__main__":
    main()
