// L'écoute des dessins des leçons, avec le piano de l'app. Chaque bouton .play
// porte son programme dans data-play :
// {"bpm": 80, "ev": [[temps, [notes MIDI], durée], ...], "clk": [[temps, accent], ...]}
// (temps et durées en battements). Un second appui arrête l'écoute.
//
// Les notes viennent de la banque de sons de l'app (assets/piano/, une note
// sur trois demi-tons, de do2 à do6, enregistrées par tools/render_piano.swift) :
// le navigateur transpose les autres d'un demi-ton au plus. Le clic du
// métronome est le « tac » de l'app. Seules les notes utiles sont chargées,
// au premier appui.
(function () {
  "use strict";
  var BASE = "/assets/piano/", LOW = 36, HIGH = 84, STEP = 3;
  var ctx = null, bus = null, playing = null, buffers = {}, loading = {};

  function audio() {
    if (!ctx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
      // Un compresseur doux : un accord de quatre notes ne sature pas.
      var comp = ctx.createDynamicsCompressor();
      comp.threshold.value = -12;
      comp.knee.value = 12;
      comp.ratio.value = 4;
      bus = ctx.createGain();
      bus.gain.value = 2.2; // les enregistrements sont à -14 dB
      bus.connect(comp);
      comp.connect(ctx.destination);
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  function sampleFor(m) {
    var s = LOW + Math.round((m - LOW) / STEP) * STEP;
    return Math.min(HIGH, Math.max(LOW, s));
  }

  function load(name) {
    if (buffers[name]) return Promise.resolve(buffers[name]);
    if (!loading[name]) {
      loading[name] = fetch(BASE + name)
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })
        .then(function (data) {
          // Safari ancien n'a que la forme à rappels de decodeAudioData.
          return new Promise(function (ok, ko) { ctx.decodeAudioData(data, ok, ko); });
        })
        .then(function (b) { buffers[name] = b; return b; })
        .catch(function () { delete loading[name]; return null; });
    }
    return loading[name];
  }

  // Une note de piano, relâchée en douceur à la fin de sa durée.
  function note(out, m, t, dur) {
    var s = sampleFor(m), buf = buffers[s + ".m4a"];
    if (!buf) return;
    var src = ctx.createBufferSource(), g = ctx.createGain();
    src.buffer = buf;
    src.playbackRate.value = Math.pow(2, (m - s) / 12);
    var end = t + Math.max(dur, 0.15);
    g.gain.setValueAtTime(1, t);
    g.gain.setValueAtTime(1, end);
    g.gain.setTargetAtTime(0.0001, end, 0.12);
    src.connect(g); g.connect(out);
    src.start(t);
    src.stop(Math.min(end + 0.8, t + buf.duration / src.playbackRate.value));
  }

  // Le clic du métronome : plus fort et un peu plus aigu sur le premier temps.
  function click(out, t, accent) {
    var buf = buffers["tac.mp3"];
    if (!buf) return;
    var src = ctx.createBufferSource(), g = ctx.createGain();
    src.buffer = buf;
    src.playbackRate.value = accent ? 1.25 : 1;
    g.gain.value = accent ? 0.5 : 0.25;
    src.connect(g); g.connect(out);
    src.start(t);
  }

  // Les touches du dessin (data-m = note MIDI) s'allument pendant leur note.
  // Ce qui s'allume pour la note m jouée au temps beatT : les touches et les
  // halos des notes (data-m), seulement dans la partie du dessin qui sonne à
  // ce moment (data-seg), et seulement à leurs temps quand ils en ont (data-t).
  function light(token, prog, m, beatT, t, dur) {
    var part = null;
    (prog.seg || []).forEach(function (sg, i) {
      if (beatT >= sg[0] && beatT < sg[1]) part = segEls(token, sg.length > 2 ? sg[2] : i);
    });
    var keys = token.keys.filter(function (k) {
      if (+k.getAttribute("data-m") !== m) return false;
      var times = k.getAttribute("data-t");
      if (times && times.split(" ").map(Number).indexOf(beatT) < 0) return false;
      return !part || part.some(function (p) { return p.contains(k); });
    });
    if (!keys.length) return;
    var on = Math.max(0, (t - ctx.currentTime) * 1000), off = on + Math.max(dur, 0.15) * 1000 - 30;
    token.lights.push(setTimeout(function () { keys.forEach(function (k) { k.classList.add("lit"); }); }, on));
    token.lights.push(setTimeout(function () { keys.forEach(function (k) { k.classList.remove("lit"); }); }, off));
  }

  function segEls(token, i) {
    return token.segs.filter(function (k) { return +k.getAttribute("data-seg") === i; });
  }

  function stop() {
    if (!playing) return;
    playing.lights.forEach(clearTimeout);
    playing.keys.forEach(function (k) { k.classList.remove("lit"); });
    playing.segs.forEach(function (k) { k.classList.remove("is-now"); });
    try { playing.out.gain.setTargetAtTime(0.0001, ctx.currentTime, 0.03); } catch (e) {}
    playing.button.classList.remove("is-playing");
    clearTimeout(playing.timer);
    playing = null;
  }

  function play(button) {
    var same = playing && playing.button === button;
    stop();
    if (same || !audio()) return;
    var prog;
    try { prog = JSON.parse(button.getAttribute("data-play")); } catch (e) { return; }
    var names = {};
    (prog.ev || []).forEach(function (e) {
      e[1].forEach(function (m) { names[sampleFor(m) + ".m4a"] = 1; });
    });
    if ((prog.clk || []).length) names["tac.mp3"] = 1;

    var out = ctx.createGain();
    out.connect(bus);
    var fig = button.closest(".rcard, figure");
    var token = { button: button, out: out, timer: null, lights: [],
                  keys: fig ? [].slice.call(fig.querySelectorAll("[data-m]")) : [],
                  segs: fig ? [].slice.call(fig.querySelectorAll("[data-seg]")) : [] };
    playing = token;
    button.classList.add("is-playing");

    Promise.all(Object.keys(names).map(load)).then(function () {
      if (playing !== token) return; // arrêté pendant le chargement
      var beat = 60 / (prog.bpm || 80), t0 = ctx.currentTime + 0.06, end = 0;
      (prog.ev || []).forEach(function (e) {
        e[1].forEach(function (m) {
          note(out, m, t0 + e[0] * beat, e[2] * beat);
          light(token, prog, m, e[0], t0 + e[0] * beat, e[2] * beat);
        });
        end = Math.max(end, (e[0] + e[2]) * beat);
      });
      (prog.clk || []).forEach(function (c) {
        click(out, t0 + c[0] * beat, c[1]);
        end = Math.max(end, c[0] * beat);
      });
      // La partie du dessin qui sonne (un intervalle, par exemple) est encadrée.
      (prog.seg || []).forEach(function (sg, i) {
        var el = segEls(token, sg.length > 2 ? sg[2] : i);
        var on = Math.max(0, (t0 + sg[0] * beat - ctx.currentTime) * 1000);
        var off = Math.max(0, (t0 + sg[1] * beat - ctx.currentTime) * 1000);
        token.lights.push(setTimeout(function () { el.forEach(function (k) { k.classList.add("is-now"); }); }, on));
        token.lights.push(setTimeout(function () { el.forEach(function (k) { k.classList.remove("is-now"); }); }, off));
      });
      token.timer = setTimeout(stop, (end + 0.8) * 1000);
    });
  }

  document.addEventListener("click", function (ev) {
    var b = ev.target.closest && ev.target.closest("button.play");
    if (b) play(b);
  });
})();
