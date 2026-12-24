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
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "tools", "content")
SITE = "https://zebra-musicapp.com"
APP_ID = "6756319231"

# Jeton de fournisseur d'App Store Connect (Analyses > Campagnes > « Générer un
# lien »), le nombre après pt=. Public : il figure en clair dans chaque lien.
PROVIDER_TOKEN = os.environ.get("ZEBRA_PT", "128360830")

# Pages produit personnalisées de l'App Store (docs/PAGES-PRODUIT.md du dépôt de
# l'app) : page du site -> ppid. Les autres pages mènent à la fiche normale.
# « kids » attend que la page Enfants soit approuvée.
PPID_PIANO = "67399bd2-6539-44aa-a07e-83b07311e725"
PPID_SOLFEGE = "e7af88fe-0518-4574-bc57-e16b77c01ed8"
STORE_PAGE = {"piano": PPID_PIANO, "midi": PPID_PIANO,
              "ear": PPID_SOLFEGE, "theory": PPID_SOLFEGE}

# Date de la dernière mise à jour du SITE (sitemap, données structurées) :
# jamais une date à venir.
UPDATED_ISO = "2026-12-19"
# VERSION : celle dont on montre les captures. LIVE_VERSION : celle que
# l'App Store sert vraiment (données structurées). La 1.25 a été servie depuis
# le 14/12/2026, la 1.25.1 depuis le 16/12/2026, la 1.25.3 depuis le
# 19/12/2026.
VERSION = "1.25"
LIVE_VERSION = "1.25.3"
MIN_IOS = "17.6"

# Noël 2026 : à retirer après le 31/12/2026 (avec C["xmas"] dans chaque
# tools/content/<langue>.py). L'encart de l'accueil n'apparaît que si l'App
# Store sert la 1.25.1 (LIVE_VERSION) et si le build tourne au plus tard le
# 31/12 : sinon il annoncerait un événement absent ou fini.
XMAS_UNTIL = "2026-12-31"


def xmas_on():
    live = tuple(int(n) for n in LIVE_VERSION.split("."))
    return live >= (1, 25, 1) and datetime.date.today().isoformat() <= XMAS_UNTIL


# Captures de la version, iPhone 6,3 pouces, générées par scripts/app_store_assets.sh
# dans le dépôt de l'app. Chemin relatif : les deux dépôts sont voisins.
SHOTS_SRC = os.path.join(ROOT, "..", "..", "Zebra-iOS", "Zebra", "fastlane",
                         "appstore", VERSION, "captures", "iphone-6.3")
# Écrans qui ne sont plus dans la fiche mais servent au site : pris dans les
# pages produit de la même version, nommés « <page>-<écran> ».
PAGES_SRC = os.path.join(ROOT, "..", "..", "Zebra-iOS", "Zebra", "fastlane",
                         "appstore", "pages-produit", VERSION)
PAGE_SHOTS = [("piano", "05_deux_cles"), ("solfege", "07_lecons"), ("enfants", "08_bilan")]

LANGS = ["en", "fr", "de", "es", "it"]
if os.environ.get("ZEBRA_LANGS"):  # pour essayer une partie des langues
    LANGS = os.environ["ZEBRA_LANGS"].split(",")
STORE_LOCALE = {"en": "en-US", "fr": "fr-FR", "de": "de-DE", "es": "es-ES", "it": "it-IT"}
STORE_CC = {"en": "us", "fr": "fr", "de": "de", "es": "es", "it": "it"}
OG_LOCALE = {"en": "en_US", "fr": "fr_FR", "de": "de_DE", "es": "es_ES", "it": "it_IT"}

# Les pages, dans l'ordre du menu. Chaque langue donne son adresse (slug).
# Les profs juste après l'accueil : sur téléphone, la fin du menu ne se voit pas
# sans faire défiler (Thomas, 18/12/2026 : « elle est dure à trouver »).
PAGE_KEYS = ["home", "teachers", "read", "bass", "piano", "rhythm", "ear", "theory", "kids", "midi", "faq", "support", "privacy"]
# Les pages du menu ; Support et Confidentialité sont dans le pied de page.
NAV_KEYS = [k for k in PAGE_KEYS if k not in ("support", "privacy")]
LEGAL_KEYS = ("support", "privacy")
# La notion déjà choisie dans l'outil des profs quand on y vient d'une page :
# groupe et premier niveau, lus dans tools/notions.json.
TEACHER_NOTION = {"home": "", "read": "note_reading-1", "bass": "note_reading-28", "piano": "melodies-17",
                  "rhythm": "rhythm-1", "ear": "ear-1", "theory": "scales-1", "kids": "keyboard-1"}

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
    # campaign = "site-<langue>-<page>[-menu|-bas|…]"
    ppid = STORE_PAGE.get(campaign.split("-")[2])
    if ppid:
        url += ("&" if "?" in url else "?") + "ppid=" + ppid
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
        "softwareVersion": LIVE_VERSION,
        "dateModified": UPDATED_ISO,
        "inLanguage": ["en", "fr", "de", "es", "it"],
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        "downloadUrl": "https://apps.apple.com/app/id%s" % APP_ID,
        "installUrl": "https://apps.apple.com/app/id%s" % APP_ID,
        "image": SITE + "/assets/app-icon.png",
        "screenshot": SITE + "/assets/screens/%s/03_jeux.jpg" % lang,
        "publisher": {"@id": SITE + "/#organization"},
        "mainEntityOfPage": url,
    }
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def brand_jsonld(lang):
    """Identité de marque : l'organisation et le site, reliés par @id."""
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#organization",
         "name": "Zebra Music", "alternateName": "Zebra", "url": SITE + "/",
         "logo": SITE + "/assets/app-icon.png", "email": "zebra.music@outlook.fr",
         "sameAs": ["https://apps.apple.com/app/id%s" % APP_ID]},
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
         "name": "Zebra Music", "alternateName": "Zebra", "inLanguage": lang,
         "publisher": {"@id": SITE + "/#organization"}}]}
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def breadcrumb_jsonld(lang, key, C, url):
    """Fil d'Ariane à deux niveaux : accueil de la langue, puis la page."""
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Zebra",
         "item": SITE + page_path(lang, "home", C)},
        {"@type": "ListItem", "position": 2, "name": C["pages"][key].get("nav") or C["ui"]["nav"][key],
         "item": url}]}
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
                                   esc(ui["nav"][k]))
        for k in NAV_KEYS)
    lang_links = "".join(
        '<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (
            page_path(l, key, ALL[l]), l, l, ' aria-current="true"' if l == lang else "",
            ALL[l]["ui"]["lang_name"])
        for l in LANGS)

    facts = "".join('<li><strong>%s</strong> %s</li>' % (esc(a), esc(b)) for a, b in ui["facts"])

    body = []
    if key in LEGAL_KEYS:
        # Support et Confidentialité : une page simple, rien d'autre.
        body.append('<section class="hero"><div class="wrap prose"><p class="crumbs"><a href="%s">Zebra</a> › %s</p>'
                    '<h1>%s</h1></div></section>' % (page_path(lang, "home", C), esc(P["nav"]), esc(P["h1"])))
        body.append('<section class="tight"><div class="wrap prose legal">%s</div></section>' % P["html"])
        return TEMPLATE.format(
            lang=lang, title=esc(P["title"]), description=esc(P["description"]), url=url,
            alternates=alternates, og_locale=OG_LOCALE[lang], og_image=SITE + "/assets/og-home.jpg",
            jsonld="", home=page_path(lang, "home", C), nav_topics=nav_topics,
            lang_links=lang_links, cta=esc(ui["cta"]), store=esc(store_url(lang, campaign + "-menu")),
            body="\n".join(body), footer=C["footer_html"], audio_v=AUDIO_V, lang_js=LANG_JS, css=CSS, menu=esc(ui["menu"]),
            langs_label=esc(ui["langs_label"]), app_id=APP_ID, globe=GLOBE_SVG,
            lang_current=esc(ui["lang_name"]))
    # En-tête de la page : la question en titre, la réponse tout de suite.
    # La page des profs montre son outil à la place de la capture et du bouton
    # App Store (il reste dans l'en-tête et en bas de page).
    tool = key == "teachers"
    hero_shot = shot(lang, P["shot"], P.get("shot_alt", P["h1"])) if P.get("shot") else ""
    if tool:
        hero_shot = teacher_links_html(lang, C)
    body.append('<section class="hero"><div class="wrap hero-grid%s"><div>' % (" hero-tool" if tool else ""))
    if key != "home":
        body.append('<p class="crumbs"><a href="%s">Zebra</a> › %s</p>' % (
            page_path(lang, "home", C), esc(P["nav"])))
    body.append('<h1>%s</h1>' % P["h1"])
    body.append('<p class="lead">%s</p>' % P["lead"])
    if not tool:
        body.append('<div class="pill-row">%s<span class="price-pill">%s</span></div>' % (
            badge(lang, C, campaign), esc(ui["price_pill"])))
        body.append('<p class="updated">%s</p>' % esc(ui["updated"]))
    body.append('</div>%s</div></section>' % hero_shot)

    if key == "home":
        body.append('<section class="tight"><div class="wrap"><div class="stats">%s</div></div></section>' %
                    "".join('<div class="stat"><div class="num">%s</div><div class="lbl">%s</div></div>' % (
                        esc(n), esc(l)) for n, l in ui["stats"]))
        body.append(teacher_band_html(lang, key, C))

    sections = list(P["sections"])
    if key == "home" and xmas_on() and "xmas" in C:  # Noël 2026 : à retirer après le 31/12/2026
        sections.insert(0, C["xmas"])
    for sec in sections:
        h2, content = sec[0], sec[1]
        extra = sec[2] if len(sec) > 2 else None
        inner = '<h2>%s</h2>%s' % (h2, content)
        if extra:
            inner = '<div class="split%s"><div>%s</div>%s</div>' % (
                " mid" if tool else "", inner, shot(lang, extra[0], extra[1]))
        # Les leçons (pages de notion) sont des cartes, comme dans l'app.
        cls = "wrap prose lesson" if key not in ("home", "faq") and "[[fig:" in content else "wrap prose"
        body.append('<section><div class="%s">%s</div></section>' % (cls, inner))

    if key == "home":
        body.append(reviews_html(lang))

    if key == "home":
        cards = "".join(
            '<a class="topic" href="%s"><h3>%s</h3><p>%s</p></a>' % (
                page_path(lang, k, C), esc(C["pages"][k]["nav"]), esc(C["pages"][k]["card"]))
            for k in NAV_KEYS if k not in ("home", "faq"))
        body.append('<section><div class="wrap"><h2 class="sec-title">%s</h2><div class="topics">%s</div></div></section>' % (
            esc(ui["topics_title"]), cards))

    if key != "home" and key in TEACHER_NOTION:
        body.append(teacher_band_html(lang, key, C))

    faq = P.get("faq", [])
    if faq:
        items = "".join('<details%s><summary>%s</summary><div>%s</div></details>' % (
            " open" if i == 0 and not tool else "", esc(q), a) for i, (q, a) in enumerate(faq))
        body.append('<section><div class="wrap prose"><h2>%s</h2><div class="faq">%s</div></div></section>' % (
            esc(P.get("faq_title", ui["faq_title"])), items))

    if not tool:
        body.append('<section><div class="wrap prose"><h2>%s</h2><ul class="facts">%s</ul></div></section>' % (
            esc(ui["facts_title"]), facts))

    if key == "home" and lang == "en":
        # Les anciennes adresses (#privacy, #support) mènent aux nouvelles pages.
        body.append('<script>(function(){var h=location.hash;if(h==="#privacy")location.replace("/privacy/");'
                    'else if(h==="#support"||h==="#contact")location.replace("/support/");})();</script>')

    body.append('<section><div class="final"><h2>%s</h2><p>%s</p>%s</div></section>' % (
        esc(P.get("final_title", ui["final_title"])), esc(P.get("final_text", ui["final_text"])),
        badge(lang, C, campaign + "-bas")))

    jsonld = app_jsonld(lang, C, url) + "\n" + brand_jsonld(lang)
    if key != "home":
        jsonld += "\n" + breadcrumb_jsonld(lang, key, C, url)
    if faq:
        jsonld += "\n" + faq_jsonld(faq)

    og_image = SITE + "/assets/og-home.jpg"
    return TEMPLATE.format(
        lang=lang, title=esc(P["title"]), description=esc(P["description"]), url=url,
        alternates=alternates, og_locale=OG_LOCALE[lang], og_image=og_image,
        jsonld=jsonld, home=page_path(lang, "home", C), nav_topics=nav_topics,
        lang_links=lang_links, cta=esc(ui["cta"]), store=esc(store_url(lang, campaign + "-menu")),
        body=with_figures("\n".join(body), lang), footer=C["footer_html"], audio_v=AUDIO_V, lang_js=LANG_JS, css=CSS, menu=esc(ui["menu"]),
        langs_label=esc(ui["langs_label"]), app_id=APP_ID, globe=GLOBE_SVG,
        lang_current=esc(ui["lang_name"]))


# Les avis de l'App Store, tirés par tools/fetch_reviews.py. Chacun reste dans sa
# langue d'origine (on ne traduit pas les mots d'un joueur), signé de son pseudonyme.
REVIEWS_UI = {
    "fr": ("Ce qu'en disent les joueurs", "Lire les avis sur l'App Store"),
    "en": ("What players say", "Read the reviews on the App Store"),
    "de": ("Das sagen Spieler", "Alle Bewertungen im App Store"),
    "es": ("Lo que dicen los jugadores", "Leer las opiniones en el App Store"),
    "it": ("Cosa dicono i giocatori", "Leggi le recensioni sull'App Store"),
}


def reviews_html(lang):
    path = os.path.join(ROOT, "tools", "reviews.json")
    if not os.path.exists(path):
        return ""
    reviews = [r for r in json.load(open(path, encoding="utf-8")) if r.get("show")]
    if not reviews:
        return ""
    # La langue de la page d'abord, puis les plus récents.
    reviews = sorted(reviews, key=lambda r: r["lang"] != lang)[:6]
    title, link = REVIEWS_UI[lang]
    cards = "".join(
        '<figure class="review" lang="%s"><div class="stars" aria-label="%d/5">%s</div>'
        '<blockquote><strong>%s</strong><p>%s</p></blockquote>'
        '<figcaption>%s · App Store %s</figcaption></figure>' % (
            r["lang"], r["stars"], "★" * r["stars"] + "☆" * (5 - r["stars"]),
            esc(r["title"]), esc(r["text"]), esc(r["author"]), r["country"].upper())
        for r in reviews)
    url = "https://apps.apple.com/%s/app/id%s?see-all=reviews" % (STORE_CC[lang], APP_ID)
    return ('<section><div class="wrap"><h2 class="sec-title">%s</h2><div class="reviews">%s</div>'
            '<p class="reviews-more"><a href="%s">%s</a></p></div></section>') % (
        esc(title), cards, esc(url), esc(link))


def with_figures(text, lang):
    """Remplace chaque [[fig:nom]] par son dessin (tools/music.py)."""
    import re
    return re.sub(r"\[\[fig:([a-z_]+)\]\]", lambda m: music.figure(m.group(1), lang), text)


# L'outil des profs : une notion donne
# https://zebra-musicapp.com/group/?id=<groupe>&level=<n>, que l'app (1.24 et
# plus) ouvre à ce niveau si l'élève l'a déjà atteint, sinon là où il en est.
# Un jeu encore fermé chez l'élève ne s'ouvre pas.
# Les noms des groupes sont lus dans assets/link.js (recopiés du String Catalog),
# les notions dans tools/notions.json : les paliers de l'app, avec leur premier
# et leur dernier niveau (GroupTier.levels, figés) et leur nom (group_tier_<groupe>_<n>).
def group_names():
    import re
    src = open(os.path.join(ROOT, "assets", "link.js"), encoding="utf-8").read()
    block = src[src.index("var GROUPS = {"):]
    block = block[:block.index("};")]
    out = []
    for gid, body in re.findall(r"(\w+):\s*\{([^}]*)\}", block):
        out.append((gid, dict(re.findall(r"(\w\w):\s*\"([^\"]*)\"", body))))
    return out


def teacher_links_html(lang, C):
    ui = C["teacher_tool"]
    with open(os.path.join(ROOT, "tools", "notions.json"), encoding="utf-8") as fh:
        notions = json.load(fh)
    names = dict(group_names())
    if set(names) != set(notions):
        sys.exit("notions.json et link.js n'ont pas les mêmes groupes")
    options = "".join('<optgroup label="%s">%s</optgroup>' % (
        esc(names[gid][lang]),
        "".join('<option value="%s-%d" data-last="%d">%s</option>' % (
            gid, n["level"], n["last"], esc(n[lang])) for n in tiers))
        for gid, tiers in notions.items())
    return ('<div class="linkmaker" data-copied="%s"><div class="pick"><label>%s<select name="notion">%s</select></label>'
            '<label>%s<select name="level"></select></label></div>'
            '<output><strong></strong><span></span></output>'
            '<div class="actions"><button type="button" class="contact-btn copy">%s</button>'
            '<button type="button" class="contact-btn send" hidden>%s</button></div><p>%s</p></div>%s') % (
        esc(ui["copied"]), esc(ui["label"]), options, esc(ui["level"]), esc(ui["copy"]), esc(ui["send"]), ui["note"], TEACHER_JS)


# Une adresse « …/professeurs/#note_reading-28 » arrive avec sa notion choisie.
# On se place sur l'outil une fois la page chargée : plus tôt, sa hauteur n'est
# pas encore connue et l'on pouvait tomber en bas.
TEACHER_JS = """<script>(function(){var b=document.currentScript.previousElementSibling;
var s=b.querySelector("[name=notion]"),l=b.querySelector("[name=level]"),w=l.parentNode.firstChild.textContent,w=document.documentElement.lang==="de"?w:w.toLowerCase(),n=b.querySelector("output strong"),a=b.querySelector("output span"),c=b.querySelector(".copy"),p=b.querySelector(".send");
function show(){var o=s.options[s.selectedIndex];n.textContent=o.parentNode.label+" · "+o.textContent+" · "+w+" "+l.value;
a.textContent="https://zebra-musicapp.com/group/?id="+s.value.split("-")[0]+"&level="+l.value;}
function levels(){var i=+s.value.split("-")[1],z=+s.options[s.selectedIndex].dataset.last;l.textContent="";for(;i<=z;i++)l.add(new Option(i,i));show();}
function fromHash(){var h=location.hash.slice(1);for(var i=0;i<s.options.length;i++)if(s.options[i].value===h){s.selectedIndex=i;levels();return true;}}
function place(){b.scrollIntoView({block:"center"});}
s.addEventListener("change",levels);l.addEventListener("change",show);levels();
if(fromHash())window.addEventListener("load",place);window.addEventListener("hashchange",function(){if(fromHash())place();});
function select(){var r=document.createRange();r.selectNodeContents(a);var g=getSelection();g.removeAllRanges();g.addRange(r);}
var label=c.textContent;
c.addEventListener("click",function(){if(!navigator.clipboard){select();return;}
navigator.clipboard.writeText(a.textContent).then(function(){c.textContent=b.dataset.copied;setTimeout(function(){c.textContent=label;},1500);},select);});
if(navigator.share){p.hidden=false;p.addEventListener("click",function(){navigator.share({text:n.textContent,url:a.textContent}).catch(function(){});});}
})();</script>"""


def teacher_band_html(lang, key, C):
    """« Tu es prof ? » : mène à l'outil, avec la notion de la page choisie."""
    question, action = C["teacher_tool"]["band"]
    notion = TEACHER_NOTION[key]
    return ('<section class="tight"><div class="wrap%s"><a class="teacher-band" href="%s%s">'
            '<span><strong>%s</strong> %s</span><svg viewBox="0 0 8 14" width="8" height="14" aria-hidden="true">'
            '<path d="M1 1l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2"/></svg></a></div></section>') % (
        "" if key == "home" else " prose", page_path(lang, "teachers", C), "#" + notion if notion else "",
        esc(question), esc(action))


GLOBE_SVG = ('<svg class="globe" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" '
             'stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9.5"/>'
             '<path d="M2.5 12h19M12 2.5c2.6 2.7 3.9 5.8 3.9 9.5s-1.3 6.8-3.9 9.5c-2.6-2.7-3.9-5.8-3.9-9.5S9.4 5.2 12 2.5z"/></svg>')


# Version du script d'écoute, dans son adresse : le site le sert avec 4 h de
# cache, et sans elle un navigateur garde l'ancien son après une mise à jour.
import hashlib  # noqa: E402
AUDIO_V = hashlib.sha1(open(os.path.join(ROOT, "assets", "audio.js"), "rb").read()).hexdigest()[:8]

# La langue du navigateur. Les pages anglaises (la racine du site) envoient
# vers la même page en français, allemand, espagnol ou italien quand c'est la
# langue préférée du navigateur, sauf si le visiteur a déjà choisi une langue
# dans le menu du globe (retenu dans localStorage). Les robots, qui lisent la
# page en anglais ou sans JavaScript, voient toujours chaque langue à sa place.
LANG_JS = """<script>(function(){try{
if(document.documentElement.lang!=="en"||localStorage.getItem("zebra-lang"))return;
var ls=navigator.languages||[navigator.language||""];
for(var i=0;i<ls.length;i++){var l=String(ls[i]).slice(0,2).toLowerCase();
if(l==="en")return;
if(["fr","de","es","it"].indexOf(l)>=0){var a=document.querySelector('link[rel=alternate][hreflang="'+l+'"]');
if(a)location.replace(new URL(a.href).pathname+location.search+location.hash);return;}}
}catch(e){}})();</script>"""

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
{lang_js}
<style>{css}</style>
</head>
<body>
<header class="site-head">
  <div class="head-row">
    <a class="brand" href="{home}"><img src="/assets/app-icon.png" alt="" width="36" height="36" /><span>Zebra Music</span></a>
    <details class="lang-menu"><summary aria-label="{langs_label}">{globe}<span>{lang_current}</span><svg class="chev" viewBox="0 0 10 6" width="10" height="6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></summary>
      <nav class="lang-list">{lang_links}</nav>
    </details>
    <a class="head-cta" href="{store}">{cta}</a>
  </div>
  <nav class="topnav" aria-label="{menu}"><div class="topnav-inner">{nav_topics}</div></nav>
</header>
<main>
{body}
</main>
{footer}
<script src="/assets/audio.js?v={audio_v}" defer></script>
<script>document.addEventListener("click",function(e){{var a=e.target.closest&&e.target.closest(".lang-list a[lang]");if(a){{try{{localStorage.setItem("zebra-lang",a.getAttribute("lang"));}}catch(x){{}}}}document.querySelectorAll("details.lang-menu[open]").forEach(function(d){{if(!d.contains(e.target))d.open=false;}});}});</script>
</body>
</html>
"""

CSS = """
:root{--accent:#E85400;--accent-2:#FF7A1A;--amber:#FFA600;--bg:#FFFBF6;--bg-2:#FFF3E6;--card:#FFFFFF;--line:#EEDFCF;--text:#2A1E14;--muted:#6B5A4A;--link:#B8420A;--grad:linear-gradient(135deg,var(--amber),#FF5E00);--radius:16px}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.6;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:var(--link)}a:hover{color:var(--accent)}
h1,h2,h3{line-height:1.2;margin:0;color:var(--text)}
section{padding:36px 16px}
.wrap{max-width:1040px;margin:0 auto}
/* En-tête : une ligne marque / langue / bouton, puis le menu, toujours visible */
.site-head{position:sticky;top:0;z-index:50;background:rgba(255,251,246,.96);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.head-row{max-width:1040px;margin:0 auto;display:flex;align-items:center;gap:10px;padding:10px 16px 6px}
.brand{display:flex;align-items:center;gap:10px;color:var(--text);font-weight:800;font-size:18px;text-decoration:none;margin-right:auto}
.brand:hover{color:var(--text)}.brand img{border-radius:9px}
.lang-menu{position:relative;z-index:60}
.lang-menu summary{list-style:none;display:flex;align-items:center;gap:6px;cursor:pointer;color:var(--text);font-size:15px;font-weight:600;padding:7px 12px;border:1px solid var(--line);border-radius:999px;background:var(--card)}
.lang-menu summary::-webkit-details-marker{display:none}
.lang-menu summary:hover{border-color:var(--accent)}
.lang-menu .chev{opacity:.6}
.lang-list{position:absolute;z-index:61;right:0;top:calc(100% + 6px);background:var(--card);border:1px solid var(--line);border-radius:12px;padding:6px;min-width:170px;box-shadow:0 12px 30px rgba(60,30,0,.12);display:flex;flex-direction:column}
.lang-list a{padding:8px 12px;border-radius:8px;color:var(--text);text-decoration:none;font-size:15px}
.lang-list a:hover{background:var(--bg-2)}
.lang-list a[aria-current]{font-weight:700;color:var(--accent)}
.head-cta{background:var(--accent);color:#fff;padding:8px 16px;border-radius:999px;font-weight:700;font-size:14px;text-decoration:none;white-space:nowrap}
.head-cta:hover{background:#C94800;color:#fff}
.topnav{overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none}
.topnav::-webkit-scrollbar{display:none}
.topnav-inner{max-width:1040px;margin:0 auto;display:flex;gap:4px;padding:2px 12px 8px;white-space:nowrap}
.topnav a{color:var(--muted);text-decoration:none;font-size:15px;font-weight:600;padding:6px 10px;border-radius:8px}
.topnav a:hover{color:var(--text);background:var(--bg-2)}
.topnav a[aria-current]{color:var(--accent);background:var(--bg-2)}
/* Haut de page */
.hero{padding-top:32px}
.hero-grid{display:grid;grid-template-columns:1.3fr .7fr;gap:36px;align-items:center}
.crumbs{color:var(--muted);font-size:14px;margin:0 0 8px}
.crumbs a{color:var(--muted)}
.hero h1{font-size:40px;font-weight:800;letter-spacing:-.6px;margin-bottom:14px}
.lead{font-size:19px;margin:0 0 22px}
.updated{color:var(--muted);font-size:13px;margin:12px 0 0}
.shot{margin:0;text-align:center}
.shot img{width:100%;max-width:260px;height:auto;border-radius:22px;box-shadow:0 14px 34px rgba(60,30,0,.18)}
.appstore{display:inline-flex;align-items:center;gap:10px;background:#000;color:#fff!important;padding:10px 18px 10px 14px;border-radius:12px;text-decoration:none}
.appstore:hover{background:#222}
.appstore svg{width:24px;height:24px;fill:#fff}
.appstore .small{font-size:11px;line-height:1;opacity:.85;display:block;margin-bottom:3px}
.appstore .big{font-size:19px;font-weight:600;line-height:1}
.pill-row{display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.price-pill{font-size:14px;color:var(--muted);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:7px 14px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:16px;text-align:center}
.stat .num{font-size:28px;font-weight:800;color:var(--accent)}
.stat .lbl{font-size:14px;color:var(--muted)}
/* Texte et leçons */
.prose{max-width:800px}
.prose h2,.sec-title{font-size:26px;font-weight:800;letter-spacing:-.3px;margin-bottom:12px}
.prose h3{font-size:19px;margin:20px 0 8px}
.prose p,.prose li{font-size:17px}
.prose ul,.prose ol{padding-left:22px}
.prose li{margin-bottom:4px}
.prose table{width:100%;border-collapse:collapse;margin:14px 0;font-size:16px;background:var(--card);border-radius:12px;overflow:hidden;box-shadow:0 0 0 1px var(--line)}
.prose th,.prose td{border-bottom:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
.prose th{background:var(--bg-2);font-weight:700}
.prose tr:last-child td{border-bottom:0}
.lesson{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:24px;margin-top:4px}
.lesson-fig{margin:16px 0;padding:12px 8px;background:var(--bg);border:1px solid var(--line);border-radius:12px;overflow-x:auto;text-align:center}
.lesson-fig .row{display:flex;flex-wrap:wrap;gap:8px 14px;justify-content:center;align-items:flex-end}
.lesson-fig svg{max-width:100%;height:auto}
.lesson-fig figcaption{font-size:14px;color:var(--muted);margin-top:6px}
.remember{background:#FFF1E4;border-left:4px solid var(--accent);border-radius:10px;padding:12px 16px;margin:16px 0}
.remember strong:first-child{display:block;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--accent);margin-bottom:2px}
.note{background:#FFF1E4;border-left:4px solid var(--accent);border-radius:10px;padding:12px 16px;margin:16px 0}
.rcards{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:16px 0}
.rcard{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 6px;text-align:center;display:flex;flex-direction:column;align-items:center}
.rcard svg{width:100%;max-width:120px;height:auto}
.rcard strong{font-size:15px}.rcard span{font-size:14px;color:var(--muted)}
.play{display:inline-flex;align-items:center;gap:8px;margin-top:10px;background:var(--card);color:var(--accent);border:1px solid var(--accent);border-radius:999px;padding:6px 14px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}
.play:hover{background:#FFF1E4}
.play.is-playing{background:var(--accent);color:#fff}
.play .i-pause,.play .l-pause,.play.is-playing .i-play,.play.is-playing .l-play{display:none}
.play.is-playing .i-pause,.play.is-playing .l-pause{display:inline}
.rcard .play{margin-top:8px}
.keys .lit{fill:#FF9500;transition:fill .05s}
.keys text.lit{fill:#fff}
.halo{fill:#FF9500;opacity:0;transition:opacity .08s}
.halo.lit{opacity:.45}
.lesson-fig svg[data-seg]{border-radius:10px;transition:box-shadow .15s,background-color .15s}
.lesson-fig svg.is-now{box-shadow:0 0 0 2px var(--accent);background:#FFF1E4}
.hero-tool{grid-template-columns:1fr 1fr}
.linkmaker{display:grid;gap:14px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:20px;min-width:0}
.linkmaker .pick{display:grid;grid-template-columns:minmax(0,1fr) 92px;gap:12px;align-items:end}
.linkmaker label{display:flex;flex-direction:column;gap:6px;font-weight:700;font-size:17px;min-width:0}
.linkmaker select{font:inherit;font-weight:400;font-size:17px;width:100%;min-width:0;padding:11px 10px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--text)}
.linkmaker output{display:block;background:var(--bg-2);border-radius:10px;padding:10px 12px;overflow-wrap:anywhere}
.linkmaker output strong{display:block;font-size:16px}
.linkmaker output span{font-size:14px;color:var(--muted)}
.linkmaker .actions{display:flex;flex-wrap:wrap;gap:10px}
.linkmaker button{border:1px solid var(--accent);cursor:pointer;font:inherit;font-weight:700}
.linkmaker button[hidden]{display:none}
.linkmaker .send{background:var(--card);color:var(--accent)}
.linkmaker .send:hover{background:#FFF1E4;color:var(--accent)}
.linkmaker p{margin:0;font-size:15px;color:var(--muted)}
.teacher-band{display:flex;align-items:center;justify-content:space-between;gap:14px;background:#FFF1E4;border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px;color:var(--text);font-size:17px;text-decoration:none}
.teacher-band:hover{border-color:var(--accent);color:var(--text)}
.teacher-band svg{flex:none;color:var(--accent)}
.reviews{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.review{margin:0;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px}
.review .stars{color:#F5A300;font-size:18px;letter-spacing:2px}
.review blockquote{margin:6px 0 10px}
.review blockquote p{margin:4px 0 0;font-size:16px}
.review figcaption{color:var(--muted);font-size:14px}
.reviews-more{margin:12px 0 0}
.split{display:grid;grid-template-columns:1fr 240px;gap:32px;align-items:start}
.split.mid{align-items:center}
.topics{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.topic{display:block;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px;color:var(--text);text-decoration:none}
.topic:hover{border-color:var(--accent);color:var(--text)}
.topic h3{font-size:17px;margin-bottom:4px;color:var(--accent)}
.topic p{color:var(--muted);font-size:15px;margin:0}
.faq details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin-bottom:8px}
.faq summary{cursor:pointer;font-weight:700;font-size:17px}
.faq details>div{margin-top:6px}
.faq details>div p{margin:0 0 6px}
.facts{list-style:none;padding:0!important;display:grid;grid-template-columns:repeat(2,1fr);gap:0 24px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:8px 18px!important}
.facts li{border-bottom:1px solid var(--line);padding:8px 0;font-size:16px!important;margin:0}
.facts strong{margin-right:6px}
.legal h2{font-size:20px;margin:22px 0 8px}.legal p{font-size:17px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:24px;margin-bottom:16px}
.panel h2{font-size:22px;margin-bottom:10px}.panel p{color:var(--muted);margin:0 0 10px}
.contact-btn{display:inline-block;background:var(--accent);color:#fff;font-weight:700;padding:10px 20px;border-radius:999px;text-decoration:none}
.contact-btn:hover{color:#fff;background:#C94800}
.final{text-align:center;background:var(--bg-2);border:1px solid var(--line);border-radius:20px;padding:36px 20px;margin:0 auto;max-width:1040px}
.final h2{font-size:26px;font-weight:800;margin-bottom:8px}
.final p{font-size:17px;color:var(--muted);margin:0 auto 20px;max-width:520px}
footer.site{border-top:1px solid var(--line);padding:28px 16px;color:var(--muted);font-size:14px;background:var(--bg-2)}
.foot-inner{max-width:1040px;margin:0 auto}
.foot-inner a{color:var(--muted);text-decoration:none}.foot-inner a:hover{color:var(--accent)}
.foot-cols{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-bottom:14px}
.foot-cols strong{color:var(--text)}
.foot-cols a{display:block;padding:2px 0}
@media (max-width:860px){.reviews{grid-template-columns:1fr}.hero-grid,.split{grid-template-columns:minmax(0,1fr);gap:20px}.hero h1{font-size:31px}.lead{font-size:18px}.topics{grid-template-columns:1fr 1fr}.stats{grid-template-columns:repeat(2,1fr)}.shot img{max-width:210px}.foot-cols{grid-template-columns:1fr 1fr}.rcards{grid-template-columns:repeat(3,1fr)}}
@media (max-width:900px){.topnav{-webkit-mask-image:linear-gradient(90deg,#000 82%,transparent);mask-image:linear-gradient(90deg,#000 82%,transparent)}.topnav-inner{padding-right:40px}}
@media (max-width:560px){.prose th,.prose td{padding:8px;font-size:15px;-webkit-hyphens:auto;hyphens:auto;overflow-wrap:anywhere}.topics,.facts{grid-template-columns:1fr}.prose h2,.sec-title{font-size:23px}.brand span{display:none}.lesson{padding:16px}.rcards{grid-template-columns:repeat(2,1fr)}}
"""


def footer_html(lang, C, ALL):
    ui = C["ui"]
    topics = "".join('<a href="%s">%s</a>' % (page_path(lang, k, C), esc(C["pages"][k]["nav"]))
                     for k in NAV_KEYS if k != "home")
    langs = "".join('<a href="%s" hreflang="%s" lang="%s">%s</a>' % (
        page_path(l, "home", ALL[l]), l, l, ALL[l]["ui"]["lang_name"]) for l in LANGS)
    return ('<footer class="site"><div class="foot-inner"><div class="foot-cols">'
            '<div><strong>Zebra Music</strong>%s</div><div><strong>%s</strong>%s</div>'
            '<div><strong>%s</strong><a href="%s">%s</a><a href="%s">%s</a>'
            '<a href="mailto:zebra.music@outlook.fr">zebra.music@outlook.fr</a></div></div>'
            '<p>%s</p></div></footer>') % (
        topics, esc(ui["langs_label"]), langs, esc(ui["help"]), page_path(lang, "support", C),
        esc(ui["support"]), page_path(lang, "privacy", C), esc(ui["privacy"]), esc(ui["copyright"]))


def make_shots():
    """Réduit les captures de la version (1206 px) à 540 px en JPEG, par langue."""
    out_root = os.path.join(ROOT, "assets", "screens")
    if not os.path.isdir(SHOTS_SRC):
        print("captures introuvables (%s) : on garde celles déjà générées" % SHOTS_SRC)
        return
    def reduce(src_png, out):
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "72",
                        "-Z", "1174", src_png, "--out", out],
                       check=True, capture_output=True)
    for lang in LANGS:
        src = os.path.join(SHOTS_SRC, STORE_LOCALE[lang])
        dst = os.path.join(out_root, lang)
        os.makedirs(dst, exist_ok=True)
        made = set()
        for f in sorted(os.listdir(src)):
            if not f.endswith(".png"):
                continue
            reduce(os.path.join(src, f), os.path.join(dst, f[:-4] + ".jpg"))
            made.add(f[:-4] + ".jpg")
        for page, name in PAGE_SHOTS:
            png = os.path.join(PAGES_SRC, page, "captures", "iphone-6.3", STORE_LOCALE[lang], name + ".png")
            if not os.path.isfile(png):
                sys.exit("capture de page introuvable : %s" % png)
            reduce(png, os.path.join(dst, "%s-%s.jpg" % (page, name)))
            made.add("%s-%s.jpg" % (page, name))
        # Une capture d'une version précédente ne reste pas en ligne par oubli.
        for f in os.listdir(dst):
            if f.endswith(".jpg") and f not in made:
                os.remove(os.path.join(dst, f))


CHANGED = set()  # chemins dont le HTML a changé pendant ce build


def write(path, text):
    full = os.path.join(ROOT, path.lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    try:
        with open(full, encoding="utf-8") as fh:
            unchanged = fh.read() == text
    except OSError:
        unchanged = False
    if not unchanged:
        CHANGED.add(path)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(text)
    return full


def old_lastmods():
    """Les <lastmod> du sitemap en place, par chemin."""
    try:
        with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as fh:
            xml = fh.read()
    except OSError:
        return {}
    pat = r"<url><loc>%s([^<]*)</loc><lastmod>([^<]*)</lastmod>" % re.escape(SITE)
    return dict(re.findall(pat, xml))


def sitemap(ALL):
    urls = []
    old = old_lastmods()
    today = datetime.date.today().isoformat()
    for key in PAGE_KEYS:
        for lang in LANGS:
            alts = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>' % (
                l, SITE, page_path(l, key, ALL[l])) for l in LANGS)
            alts += '<xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>' % (
                SITE, page_path("en", key, ALL["en"]))
            path = page_path(lang, key, ALL[lang])
            # Page inchangée : on garde sa date ; modifiée ou neuve : aujourd'hui.
            lastmod = today if path in CHANGED or path not in old else old[path]
            urls.append("<url><loc>%s%s</loc><lastmod>%s</lastmod>%s</url>" % (
                SITE, path, lastmod, alts))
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
    # Calculé AVANT d'ouvrir le fichier : l'ouvrir en écriture le vide, et les
    # dates des pages inchangées se perdaient.
    xml = sitemap(ALL)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(xml)
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(ROBOTS)
    print("%d pages, sitemap.xml, robots.txt" % len(written))


if __name__ == "__main__":
    main()
