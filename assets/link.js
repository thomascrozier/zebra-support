// Pages de repli des liens universels de Zebra (document A7 de la refonte, §1 et §2).
//
// Ce que voit quelqu'un qui ouvre https://zebra-musicapp.com/challenge/, /group/
// ou /lesson/ sans avoir Zebra (ou sur un ordinateur). La page suit la langue du
// navigateur (fr, en, es, it, de, l'anglais sinon) : rien dans le lien ne la fixe.
//
// Ce qu'elle lit dans le lien, et rien d'autre :
//   /challenge/?day=AAAA-MM-JJ#score=17-20   le score de l'ami, après le # (jamais envoyé au serveur)
//   /group/?id=note_reading&level=12          le groupe et son niveau
//   /lesson/?id=c2l1                          la leçon
// Un paramètre illisible s'ignore : la page reste celle du type, sans la boîte.
// Rien n'est envoyé nulle part, rien n'est gardé.
(function () {
  "use strict";

  var NBSP = " ";

  var T = {
    fr: {
      challengeTitle: "On te lance un défi",
      challengeTitleNoScore: "On te lance un défi" + NBSP + ": le défi du jour de Zebra",
      beat: "Score à battre",
      score: "{a} sur {b}",
      challengeBody: "Installe Zebra et tente de faire mieux.",
      challengeBodyNoScore: "Installe Zebra et tente-le.",
      again: "Zebra est déjà sur ton iPhone" + NBSP + "? Retouche le lien dans ton message.",
      groupTitle: "On te propose un jeu de Zebra",
      level: "niveau {n}",
      lessonTitle: "On te propose une leçon de Zebra",
      lessonPlace: "Chapitre {c}, leçon {l}",
      openBody: "Installe Zebra, puis retouche le lien pour l'ouvrir.",
      free: "Gratuit, sans pub et sans compte.",
      home: "Découvrir Zebra Music"
    },
    en: {
      challengeTitle: "Someone challenged you",
      challengeTitleNoScore: "Someone challenged you to today's Zebra challenge",
      beat: "Score to beat",
      score: "{a} out of {b}",
      challengeBody: "Install Zebra and try to beat it.",
      challengeBodyNoScore: "Install Zebra and give it a go.",
      again: "Already have Zebra? Tap the link in your message again.",
      groupTitle: "Someone sent you a Zebra game",
      level: "level {n}",
      lessonTitle: "Someone sent you a Zebra lesson",
      lessonPlace: "Chapter {c}, lesson {l}",
      openBody: "Install Zebra, then tap the link again to open it.",
      free: "Free, with no ads and no account.",
      home: "Discover Zebra Music"
    },
    es: {
      challengeTitle: "Te han retado",
      challengeTitleNoScore: "Te han retado al reto diario de Zebra",
      beat: "Puntuación a superar",
      score: "{a} de {b}",
      challengeBody: "Instala Zebra e intenta superarla.",
      challengeBodyNoScore: "Instala Zebra y pruébalo.",
      again: "¿Ya tienes Zebra? Vuelve a tocar el enlace de tu mensaje.",
      groupTitle: "Te proponen un juego de Zebra",
      level: "nivel {n}",
      lessonTitle: "Te proponen una lección de Zebra",
      lessonPlace: "Capítulo {c}, lección {l}",
      openBody: "Instala Zebra y vuelve a tocar el enlace para abrirlo.",
      free: "Gratis, sin anuncios y sin cuenta.",
      home: "Descubre Zebra Music"
    },
    it: {
      challengeTitle: "Ti hanno lanciato una sfida",
      challengeTitleNoScore: "Ti hanno sfidato alla sfida del giorno di Zebra",
      beat: "Punteggio da battere",
      score: "{a} su {b}",
      challengeBody: "Installa Zebra e prova a fare di meglio.",
      challengeBodyNoScore: "Installa Zebra e provala.",
      again: "Hai già Zebra? Tocca di nuovo il link nel tuo messaggio.",
      groupTitle: "Ti propongono un gioco di Zebra",
      level: "livello {n}",
      lessonTitle: "Ti propongono una lezione di Zebra",
      lessonPlace: "Capitolo {c}, lezione {l}",
      openBody: "Installa Zebra, poi tocca di nuovo il link per aprirlo.",
      free: "Gratis, senza pubblicità e senza account.",
      home: "Scopri Zebra Music"
    },
    de: {
      challengeTitle: "Du wurdest herausgefordert",
      challengeTitleNoScore: "Du wurdest zur Tagesherausforderung von Zebra herausgefordert",
      beat: "Zu schlagen",
      score: "{a} von {b}",
      challengeBody: "Installiere Zebra und versuch, besser zu sein.",
      challengeBodyNoScore: "Installiere Zebra und probier es aus.",
      again: "Du hast Zebra schon? Tippe noch einmal auf den Link in deiner Nachricht.",
      groupTitle: "Jemand schickt dir ein Zebra-Spiel",
      level: "Level {n}",
      lessonTitle: "Jemand schickt dir eine Zebra-Lektion",
      lessonPlace: "Kapitel {c}, Lektion {l}",
      openBody: "Installiere Zebra und tippe dann noch einmal auf den Link.",
      free: "Kostenlos, ohne Werbung und ohne Konto.",
      home: "Zebra Music entdecken"
    }
  };

  // Les noms des groupes, recopiés du String Catalog de l'app
  // (clés group_title_<rawValue> de Resources/Localizable.xcstrings, 28/11/2026).
  var GROUPS = {
    keyboard:      { fr: "Le clavier", en: "The keyboard", es: "El teclado", it: "La tastiera", de: "Die Klaviatur" },
    melodies:      { fr: "Petites mélodies", en: "Little melodies", es: "Pequeñas melodías", it: "Piccole melodie", de: "Kleine Melodien" },
    note_reading:  { fr: "Lire les notes", en: "Reading notes", es: "Leer las notas", it: "Leggere le note", de: "Noten lesen" },
    rhythm:        { fr: "Le rythme", en: "Rhythm", es: "El ritmo", it: "Il ritmo", de: "Rhythmus" },
    rhythm_by_ear: { fr: "Le rythme à l'oreille", en: "Rhythm by ear", es: "El ritmo de oído", it: "Il ritmo a orecchio", de: "Rhythmus nach Gehör" },
    intervals:     { fr: "Les intervalles", en: "Intervals", es: "Los intervalos", it: "Gli intervalli", de: "Intervalle" },
    scales:        { fr: "Gammes et armures", en: "Scales and key signatures", es: "Escalas y armaduras", it: "Scale e armature", de: "Tonleitern und Vorzeichen" },
    chords:        { fr: "Les accords", en: "Chords", es: "Los acordes", it: "Gli accordi", de: "Akkorde" },
    ear:           { fr: "L'oreille", en: "Ear training", es: "El oído", it: "L'orecchio", de: "Gehörbildung" },
    sight_reading: { fr: "Lecture à vue", en: "Sight reading", es: "Lectura a primera vista", it: "Lettura a prima vista", de: "Vom-Blatt-Spiel" }
  };

  function pickLanguage() {
    var list = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || "en"];
    for (var i = 0; i < list.length; i++) {
      var code = String(list[i] || "").toLowerCase().split(/[-_]/)[0];
      if (T[code]) return code;
    }
    return "en";
  }

  function fill(template, values) {
    return template.replace(/\{(\w+)\}/g, function (_, k) { return values[k]; });
  }

  function wholeNumber(text, max) {
    if (!/^\d{1,4}$/.test(text || "")) return null;
    var n = parseInt(text, 10);
    return n <= max ? n : null;
  }

  // #score=17-20 : 0 ≤ bonnes ≤ total, total entre 1 et 200. Sinon, pas de score.
  function readScore(hash) {
    var m = /^#?(?:.*&)?score=(\d{1,3})-(\d{1,3})(?:&.*)?$/.exec(hash || "");
    if (!m) return null;
    var a = parseInt(m[1], 10), b = parseInt(m[2], 10);
    if (b < 1 || b > 200 || a > b) return null;
    return { a: a, b: b };
  }

  function query(name) {
    try { return new URLSearchParams(location.search).get(name); } catch (e) { return null; }
  }

  function text(id, value) {
    var el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function showBox(label, value, isName) {
    var box = document.getElementById("box");
    if (!box) return;
    if (value == null) { box.hidden = true; return; }
    box.hidden = false;
    var labelEl = document.getElementById("box-label");
    var valueEl = document.getElementById("box-value");
    valueEl.textContent = value;
    valueEl.className = isName ? "value name" : "value";
    labelEl.textContent = label || "";
    labelEl.hidden = !label;
    // Le nom du groupe en premier, son niveau en dessous ; le score à battre, l'inverse.
    if (isName) box.insertBefore(valueEl, labelEl); else box.insertBefore(labelEl, valueEl);
  }

  function render(lang) {
    var t = T[lang] || T.en;
    var kind = document.body.getAttribute("data-kind");
    document.documentElement.lang = T[lang] ? lang : "en";

    if (kind === "challenge") {
      var score = readScore(location.hash);
      text("title", score ? t.challengeTitle : t.challengeTitleNoScore);
      showBox(t.beat, score ? fill(t.score, score) : null, false);
      text("body", score ? t.challengeBody : t.challengeBodyNoScore);
      text("again", t.again);
    } else if (kind === "group") {
      var names = GROUPS[query("id") || ""];
      var level = wholeNumber(query("level"), 999);
      text("title", t.groupTitle);
      showBox(names && level ? fill(t.level, { n: level }) : "", names ? names[lang] || names.en : null, true);
      text("body", t.openBody);
    } else if (kind === "lesson") {
      var m = /^c(\d{1,2})l(\d{1,2})$/.exec(query("id") || "");
      text("title", t.lessonTitle);
      showBox("", m ? fill(t.lessonPlace, { c: parseInt(m[1], 10), l: parseInt(m[2], 10) }) : null, true);
      text("body", t.openBody);
    }
    text("free", t.free);
    text("home", t.home);
  }

  render(pickLanguage());
  // Le score est dans le fragment : s'il change sans recharger la page, on relit.
  window.addEventListener("hashchange", function () { render(pickLanguage()); });
  // Pour vérifier les cinq langues à la main, depuis la console : zebraLink.render("de").
  window.zebraLink = { render: render };
})();
