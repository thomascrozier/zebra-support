#!/usr/bin/env python3
"""Récupère les avis écrits de Zebra sur l'App Store (flux public d'Apple).

    python3 tools/fetch_reviews.py

Écrit tools/reviews.json. Chaque avis garde son texte d'origine, son auteur
(le pseudonyme affiché sur l'App Store), sa note, sa date et son pays. Les avis
déjà présents gardent leur champ "show" : c'est Thomas qui choisit ce qui
s'affiche. Un avis neuf de 4 ou 5 étoiles arrive avec "show": true, les autres
avec false. Puis relancer tools/build.py.
"""
import json
import os
import urllib.request

APP_ID = "6756319231"
COUNTRIES = ["fr", "de", "us", "gb", "es", "it", "ch", "at", "be", "ca", "mx", "nl", "au"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reviews.json")
LANG_OF = {"fr": "fr", "be": "fr", "ca": "fr", "ch": "de", "de": "de", "at": "de",
           "us": "en", "gb": "en", "au": "en", "es": "es", "mx": "es", "it": "it", "nl": "en"}


def fetch(country):
    url = "https://itunes.apple.com/%s/rss/customerreviews/id=%s/sortBy=mostRecent/json" % (country, APP_ID)
    with urllib.request.urlopen(url, timeout=20) as r:
        feed = json.load(r).get("feed", {})
    entries = feed.get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    out = []
    for e in entries:
        if "im:rating" not in e:
            continue
        out.append({
            "id": e["id"]["label"],
            "country": country,
            "lang": LANG_OF.get(country, "en"),
            "stars": int(e["im:rating"]["label"]),
            "author": e["author"]["name"]["label"],
            "date": e["updated"]["label"][:10],
            "title": e["title"]["label"],
            "text": e["content"]["label"],
        })
    return out


def main():
    old = {}
    if os.path.exists(OUT):
        old = {r["id"]: r for r in json.load(open(OUT, encoding="utf-8"))}
    found = []
    for c in COUNTRIES:
        try:
            found += fetch(c)
        except Exception as exc:  # un pays sans réponse n'arrête pas les autres
            print("%s : %s" % (c, exc))
    reviews = []
    for r in found:
        r["show"] = old[r["id"]]["show"] if r["id"] in old else r["stars"] >= 4
        reviews.append(r)
    reviews.sort(key=lambda r: r["date"], reverse=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(reviews, fh, ensure_ascii=False, indent=2)
    print("%d avis, %d affichés" % (len(reviews), sum(r["show"] for r in reviews)))


if __name__ == "__main__":
    main()
