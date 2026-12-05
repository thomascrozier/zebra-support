// L'écoute des dessins des leçons : un petit synthé dans le navigateur, sans
// fichier son. Chaque bouton .play porte son programme dans data-play :
// {"bpm": 80, "ev": [[temps, [notes MIDI], durée], ...], "clk": [[temps, accent], ...]}
// (temps et durées en battements). Un second appui arrête l'écoute.
(function () {
  "use strict";
  var ctx = null, playing = null;

  function audio() {
    if (!ctx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  function freq(m) { return 440 * Math.pow(2, (m - 69) / 12); }

  // Une note proche d'un piano : un fondamental et deux harmoniques qui s'éteignent.
  function note(out, m, t, dur) {
    var g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.22, t + 0.008);
    g.gain.exponentialRampToValueAtTime(0.08, t + 0.25);
    g.gain.setValueAtTime(0.08, t + Math.max(dur - 0.05, 0.26));
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.35);
    g.connect(out);
    [[1, "triangle", 1], [2, "sine", 0.35], [3, "sine", 0.12]].forEach(function (h) {
      var o = ctx.createOscillator(), hg = ctx.createGain();
      o.type = h[1];
      o.frequency.value = freq(m) * h[0];
      hg.gain.value = h[2];
      o.connect(hg); hg.connect(g);
      o.start(t); o.stop(t + dur + 0.4);
    });
  }

  // Le clic du métronome, plus aigu sur le premier temps.
  function click(out, t, accent) {
    var o = ctx.createOscillator(), g = ctx.createGain();
    o.type = "square";
    o.frequency.value = accent ? 1600 : 1100;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(accent ? 0.12 : 0.07, t + 0.002);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.04);
    o.connect(g); g.connect(out);
    o.start(t); o.stop(t + 0.05);
  }

  function stop() {
    if (!playing) return;
    try { playing.out.gain.setTargetAtTime(0.0001, ctx.currentTime, 0.02); } catch (e) {}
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
    var beat = 60 / (prog.bpm || 80), t0 = ctx.currentTime + 0.08, end = 0;
    var out = ctx.createGain();
    out.gain.value = 1;
    out.connect(ctx.destination);
    (prog.ev || []).forEach(function (e) {
      e[1].forEach(function (m) { note(out, m, t0 + e[0] * beat, e[2] * beat); });
      end = Math.max(end, (e[0] + e[2]) * beat);
    });
    (prog.clk || []).forEach(function (c) {
      click(out, t0 + c[0] * beat, c[1]);
      end = Math.max(end, c[0] * beat);
    });
    button.classList.add("is-playing");
    playing = { button: button, out: out, timer: setTimeout(stop, (end + 0.6) * 1000) };
  }

  document.addEventListener("click", function (ev) {
    var b = ev.target.closest && ev.target.closest("button.play");
    if (b) play(b);
  });
})();
