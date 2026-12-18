# zebra-support

Support, privacy policy and landing page for **Zebra Music** — a playful iOS
music-theory trainer.

- **Live site:** https://zebra-musicapp.com (GitHub Pages, custom domain via `CNAME`)
- **App Store:** https://apps.apple.com/app/id6756319231
- **Contact:** zebra.music@outlook.fr

## Structure
- `tools/build.py` — **génère le site** dans les cinq langues de l'app :
  `python3 tools/build.py`. Le contenu est dans `tools/content/<langue>.py`
  (en, fr, de, es, it). Les pages générées sont commitées : GitHub Pages les
  sert telles quelles. **Ne jamais modifier une page générée à la main.**
- Pages : l'anglais à la racine (`/`, `/read-sheet-music/`…, aussi
  `x-default`), puis `/fr/`, `/de/`, `/es/`, `/it/`. Neuf pages par langue :
  accueil (support et confidentialité en bas, ancres `#support` et
  `#privacy`), lire les notes, clé de fa, rythme, oreille, gammes-accords-armures,
  enfants, MIDI, FAQ.
- `tools/music.py` dessine les leçons (portées, clavier, cartes de rythme) en SVG,
  avec les signes de la police **Bravura** (SIL Open Font License, Steinberg),
  extraits en tracés dans `tools/glyphs.json` : aucune police à charger.
  Dans le contenu, un dessin s'insère par `[[fig:nom]]`.
- `tools/notions.json` — les notions de l'outil des profs (`/fr/professeurs/`) :
  les paliers de chaque groupe de l'app, leurs premier et dernier
  niveaux (`ExerciseGroup+Tiers.swift`) et leur nom dans les cinq langues
  (`group_tier_<groupe>_<n>` du String Catalog). Un palier ajouté dans l'app se
  recopie ici. Une page peut ouvrir l'outil sur une notion :
  `/fr/professeurs/#note_reading-28` (`TEACHER_NOTION` dans `build.py`).
- `sitemap.xml` (avec les `hreflang`) et `robots.txt` (ouvert à tous les
  robots, IA comprises) sont générés aussi.
- `assets/screens/<langue>/` — captures de la version, réduites par
  `build.py` depuis `fastlane/appstore/<version>/captures/iphone-6.3` du dépôt
  de l'app (les deux dépôts doivent être voisins).
- `028f85f96b3f12ff3f36e8d772d10b9c.txt` — clé IndexNow, pour prévenir Bing après une mise à jour :
  `curl "https://api.indexnow.org/indexnow?url=https://zebra-musicapp.com/&key=028f85f96b3f12ff3f36e8d772d10b9c"`.
- `CNAME`, `.nojekyll`, `.well-known/`, `challenge/`, `group/`, `lesson/` :
  voir plus bas, `build.py` n'y touche pas.

### Mettre le site à jour à une nouvelle version
1. Dans `tools/build.py` : `VERSION`, `UPDATED_ISO`, `MIN_IOS` si besoin.
2. Dans chaque `tools/content/<langue>.py` : la ligne `updated` et les
   chiffres qui ont changé (jeux, leçons, niveaux).
3. `python3 tools/build.py`, vérifier, commiter, pousser.
4. Jeton de campagne : `ZEBRA_PT=<jeton> python3 tools/build.py` ajoute
   `pt`/`ct` aux liens App Store (le jeton est dans App Store Connect,
   Analyses, Campagnes).

L'étude qui a guidé cette refonte est dans le dépôt de l'app :
`docs/site/ETUDE-REFERENCEMENT-IA.md`.

---

## Liens universels (refonte, lot A7, lots S1 et S2)

Les liens `https://zebra-musicapp.com/challenge/`, `/group/` et `/lesson/`
ouvrent Zebra quand elle est installée (à partir de la version qui porte
l'entitlement `applinks:zebra-musicapp.com`, la 1.24), et la page de repli du
dossier du même nom sinon. Le format est décrit dans
`docs/refonte/A7-liens-partage.md` (dépôt de l'app), §1 et §2.

```
https://zebra-musicapp.com/challenge/?day=2026-11-24#score=17-20
https://zebra-musicapp.com/group/?id=note_reading&level=12
https://zebra-musicapp.com/lesson/?id=c2l1
```

- **Toujours la barre oblique finale** : `/challenge` sans elle est redirigé
  par GitHub Pages.
- **Le score reste après le `#`** : le navigateur ne l'envoie jamais au
  serveur. `link.js` le lit sur place et n'envoie rien.
- **La langue** suit le navigateur (fr, en, es, it, de, l'anglais sinon).
  Pour voir une autre langue sur son ordinateur, dans la console :
  `zebraLink.render("de")`.
- **Les noms des groupes** sont recopiés dans `link.js` depuis le String
  Catalog de l'app (`group_title_<id>`). Un groupe renommé ou ajouté dans
  l'app se recopie ici.
- **Un nouveau type de lien** (`/set/`, `/level/`) s'ajoute à
  `apple-app-site-association` le jour où la version de l'app qui le lit
  sort, pas avant, avec sa page de repli.

### Le fichier `apple-app-site-association`

Sans extension, dans `.well-known/`. Il dit à iOS que seuls `/challenge/*`,
`/group/*` et `/lesson/*` ouvrent l'app `5CX4DTXM8K.tcrozier.Zebra` ; la page
d'accueil, la politique de confidentialité et le support restent des pages
web. GitHub Pages le sert en `application/octet-stream` (pas d'extension, et
pas de type sur mesure) : la règle Cloudflare ci-dessous le corrige.

**Après chaque changement de ce fichier** : vider le cache de Cloudflare
(étape 3 ci-dessous). Le réseau d'Apple le relit ensuite de lui-même, en
général dans les 24 heures.

### Vérifier après le push

1. **Le fichier est servi, en 200, sans redirection** :

   ```bash
   curl -sI https://zebra-musicapp.com/.well-known/apple-app-site-association
   ```

   Attendu : `HTTP/2 200`, `content-type: application/json` (une fois la
   règle Cloudflare posée ; avant, `application/octet-stream`), et **aucune**
   ligne `location:`. Un `301`, `302` ou `403` est un échec.

2. **C'est bien le bon JSON** :

   ```bash
   curl -s https://zebra-musicapp.com/.well-known/apple-app-site-association | python3 -m json.tool
   ```

3. **Le robot d'Apple n'est pas bloqué par Cloudflare** (même requête, avec
   son nom) :

   ```bash
   curl -sI -A "AASA-Bot/1.0.0" https://zebra-musicapp.com/.well-known/apple-app-site-association
   ```

   Attendu : `200` comme au point 1. Une page de défi Cloudflare (`403`,
   `503` avec `cf-mitigated: challenge`) veut dire que la protection
   anti-robot bloque Apple : voir l'étape 1 de Cloudflare.

4. **Les pages de repli répondent, sans redirection** :

   ```bash
   curl -sI "https://zebra-musicapp.com/challenge/?day=2026-11-24"
   ```

   Pareil pour `/group/?id=note_reading&level=12` et `/lesson/?id=c2l1` :
   `200`, `content-type: text/html`.

5. **L'outil d'Apple : le réseau d'Apple a pris le fichier** (dans les
   24 heures après le push, selon Apple) :

   ```bash
   curl -s https://app-site-association.cdn-apple.com/a/v1/zebra-musicapp.com
   ```

   Attendu : le même JSON qu'au point 2. C'est cette copie que les iPhone
   lisent, pas le site. Un `404` le premier jour peut être normal ; il doit
   disparaître ensuite.

6. **Sur l'iPhone, sans Zebra** : coller un lien de défi dans Notes, le
   toucher. Safari ouvre la page dans la langue du téléphone, avec le score.
   Envoyer le lien dans Messages ou WhatsApp : l'aperçu montre « Zebra Music »
   et l'image du zèbre.

7. **Sur l'iPhone, avec la 1.24** : toucher le même lien dans Notes ou
   Messages ouvre Zebra ; un appui long propose « Ouvrir dans Zebra ». Si
   Safari s'ouvre à la place : Réglages, Développeur, Universal Links,
   Diagnostics, coller le lien, iOS dit s'il le reconnaît et pourquoi.
   Piège connu : si quelqu'un a touché le nom du site en haut de Safari
   depuis un lien universel, iOS ouvre ce domaine dans Safari sur cet
   appareil ; un appui long sur le lien et « Ouvrir dans Zebra » rétablit
   l'app.

### Cloudflare, à régler ensemble

Le domaine passe par Cloudflare (serveurs de noms de Cloudflare, en-tête
`server: cloudflare`). Trois réglages, dans le tableau de bord de
Cloudflare, domaine `zebra-musicapp.com`. Les noms de menus bougent parfois :
chercher le nom du réglage dans la barre de recherche du tableau de bord.

**1. La protection anti-robot ne doit pas bloquer le robot d'Apple.**

1. Ouvrir **Security**, puis **Bots** (ou **Security settings**, filtre
   « Bot traffic »).
2. Regarder si **Bot Fight Mode** est activé. Sur l'offre gratuite, il ne
   peut pas être contourné pour un seul chemin.
   - S'il est désactivé : rien à faire.
   - S'il est activé : lancer la vérification 3 ci-dessus. Si elle répond
     `200`, le laisser. Sinon, le désactiver (le site est statique, sans
     formulaire ni compte : il n'y perd presque rien).
3. Regarder aussi **Security Level** et **Under Attack Mode** : pas de mode
   « I'm Under Attack » sur le domaine.
4. Si une règle de sécurité sur mesure existe (**Security**, **WAF**,
   **Custom rules**) : ajouter, en premier, une règle *Skip* :
   - nom : `Robot d'Apple, apple-app-site-association`
   - champ **URI Path**, opérateur **starts with**, valeur `/.well-known/`
   - action **Skip**, cocher toutes les règles et protections proposées
     (custom rules restantes, Browser Integrity Check, Security Level,
     Rate limiting, etc.)
5. Relancer la vérification 3 : `200`.

**2. L'en-tête `Content-Type: application/json` sur ce seul fichier.**

1. Ouvrir **Rules**, puis **Overview** (ou **Transform Rules**).
2. Créer une règle **Response Header Transform Rule** (« Modify Response
   Header »).
3. Nom : `AASA en JSON`.
4. **If incoming requests match** : *Custom filter expression*, champ
   **URI Path**, opérateur **equals**, valeur
   `/.well-known/apple-app-site-association`.
5. **Then** : **Set static**, en-tête `Content-Type`, valeur
   `application/json`.
6. **Deploy**.
7. Vider le cache (étape 3), puis relancer la vérification 1 :
   `content-type: application/json`.

Si Cloudflare refuse de modifier cet en-tête, ne pas insister : Apple
n'exige que HTTPS, un certificat valide et aucune redirection, et
`application/octet-stream` est accepté en pratique (constat de terrain, pas
une promesse d'Apple). C'est la vérification 5 qui tranche.

**3. Vider le cache après chaque changement du fichier.**

1. Ouvrir **Caching**, puis **Configuration**.
2. **Purge Cache**, puis **Custom Purge**, type **URL**.
3. Coller `https://zebra-musicapp.com/.well-known/apple-app-site-association`
   (et, si les pages ont changé, `https://zebra-musicapp.com/assets/link.js`,
   `https://zebra-musicapp.com/assets/link.css`).
4. **Purge**.

À vérifier aussi en passant : aucune **Redirect Rule** ni **Page Rule** ne
touche `/.well-known/`, `/challenge/`, `/group/` ou `/lesson/`.
