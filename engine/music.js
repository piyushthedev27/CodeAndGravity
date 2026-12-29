// engine/music.js — a small deterministic music generator so every video has a real backing track, and every bounce sound is
// IN KEY and ON THE BEAT. Works on any AudioContext (live or OfflineAudioContext).
//   spec.music = { bpm, key:"A", mode:"minor", prog:["Am","F","C","G"], drums:"lofi|bounce|soft|none", arp:true, swing:0.1,
//                  build:true (arp/hats swell over the video), snap:true (snap sfx notes to the key; false = exact melody),
//                  style:"music-box|keys|ambient|guitar|pulse|strings" (arrangement; default pad+soft kick),
//                  soft:true (calm mix, the default; false = old sound), voice:"soft|wood|bounce|bubble" (hit instrument) }
//   E.music.build(ac, bus, dur, spec, rng)   schedules drums, bass, pad, arp for dur seconds
//   E.music.mapEvents(events, spec)          Engine.events (frame times) -> [{t,name,arg}] quantised to 16ths, notes snapped to key
(function () {
  const E = window.Engine;
  const ROOT = { C: 0, 'C#': 1, Db: 1, D: 2, 'D#': 3, Eb: 3, E: 4, F: 5, 'F#': 6, Gb: 6, G: 7, 'G#': 8, Ab: 8, A: 9, 'A#': 10, Bb: 10, B: 11 };
  const PENTA = { major: [0, 2, 4, 7, 9], minor: [0, 3, 5, 7, 10] };
  const QUAL = { '': [0, 4, 7], m: [0, 3, 7], 7: [0, 4, 7, 10], m7: [0, 3, 7, 10], maj7: [0, 4, 7, 11] };
  const bassMidi = r => 40 + (((r - 4) % 12) + 12) % 12;                      // keep bass roots in E2..D#3
  const mtof = m => 440 * Math.pow(2, (m - 69) / 12);
  const parse = c => { const m = /^([A-G][#b]?)(maj7|m7|m|7)?$/.exec(c); if (!m) throw new Error('bad chord ' + c); return { root: ROOT[m[1]], tones: QUAL[m[2] || ''] }; };

  // ── instruments ────────────────────────────────────────────────
  const noiseBuf = ac => ac._noise || (ac._noise = (() => {
    const n = ac.sampleRate, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let x = 987654321;
    for (let i = 0; i < n; i++) { x = (x * 1664525 + 1013904223) >>> 0; d[i] = x / 2147483648 - 1; }
    return b;
  })());
  function hit(ac, dest, t, dur, type, freq, v) {
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = noiseBuf(ac); f.type = type; f.frequency.value = freq;
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0008, t + dur);
    s.connect(f); f.connect(g); g.connect(dest); s.start(t); s.stop(t + dur + 0.02);
  }
  const kick = (ac, d, t, v) => {
    const o = ac.createOscillator(), g = ac.createGain();
    o.frequency.setValueAtTime(135, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.17);
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.34); o.connect(g); g.connect(d); o.start(t); o.stop(t + 0.36);
  };
  const clap = (ac, d, t, v) => { hit(ac, d, t, 0.15, 'bandpass', 1900, v); hit(ac, d, t + 0.011, 0.12, 'bandpass', 1500, v * 0.7); };
  const hat = (ac, d, t, v) => hit(ac, d, t, 0.045, 'highpass', 8500, v);

  function tone(ac, dest, t, freq, len, v, { type = 'triangle', lp = 1200, attack = 0.01, detune = 0, harm = 0 } = {}) {
    const o = ac.createOscillator(), f = ac.createBiquadFilter(), g = ac.createGain();
    o.type = type; o.frequency.value = freq; o.detune.value = detune; f.type = 'lowpass'; f.frequency.value = lp;
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + attack); g.gain.exponentialRampToValueAtTime(0.0008, t + len);
    o.connect(f); f.connect(g); g.connect(dest); o.start(t); o.stop(t + len + 0.05);
    if (harm) tone(ac, dest, t, freq * 2, len * 0.6, v * harm, { type: 'sine', lp, attack });
  }
  const bass = (ac, d, t, m, len, v) => tone(ac, d, t, mtof(m), len, v, { type: 'triangle', lp: 380, attack: 0.012, harm: 0.25 });
  const pluck = (ac, d, t, m, len, v) => {                                   // soft plucked arp: filter closes as it decays
    const o = ac.createOscillator(), f = ac.createBiquadFilter(), g = ac.createGain();
    o.type = 'triangle'; o.frequency.value = mtof(m); f.type = 'lowpass'; f.Q.value = 2;
    f.frequency.setValueAtTime(3200, t); f.frequency.exponentialRampToValueAtTime(500, t + len);
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0008, t + len); o.connect(f); f.connect(g); g.connect(d); o.start(t); o.stop(t + len + 0.05);
  };
  function pad(ac, d, t, midis, len, v) {                                    // warm detuned chord, slow swell, gentle release
    midis.forEach(m => [-8, 8].forEach(det => {
      const o = ac.createOscillator(), f = ac.createBiquadFilter(), g = ac.createGain();
      o.type = 'sawtooth'; o.frequency.value = mtof(m); o.detune.value = det; f.type = 'lowpass'; f.frequency.value = 850;
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + 0.45); g.gain.setValueAtTime(v, t + len - 0.25); g.gain.linearRampToValueAtTime(0.0001, t + len + 0.2);
      o.connect(f); f.connect(g); g.connect(d); o.start(t); o.stop(t + len + 0.25);
    }));
  }


  // ── arrangements: different instruments and rhythm per video (spec.music.style; default = the pad+soft-kick sound above) ──
  // music-box: celesta-like arpeggio, no drums | keys: soft electric-piano stabs + brush hat | ambient: long airy pad + sparkles
  // guitar: strummed plucks | pulse: low 8th-note pulse + soft pad | strings: slow swelling strings, pizzicato bass
  const bell = (ac, d, t, m, len, v) => { tone(ac, d, t, mtof(m), len, v, { type: 'sine', lp: 5000, attack: 0.004 }); tone(ac, d, t, mtof(m) * 2.76, len * 0.3, v * 0.16, { type: 'sine', lp: 6000, attack: 0.004 }); };
  const key = (ac, d, t, m, len, v) => { tone(ac, d, t, mtof(m), len, v, { type: 'triangle', lp: 1800, attack: 0.006 }); tone(ac, d, t, mtof(m) * 2, len * 0.5, v * 0.3, { type: 'sine', lp: 3000, attack: 0.006 }); };
  const chordMidi = (ch, lo) => ch.tones.map(x => { let m = lo + (ch.root + x) % 12; return m; });
  const eachBar = (dur, bar, prog, fn) => { for (let b = 0; b * bar < dur; b++) fn(prog[b % prog.length], b * bar, b); };
  const STYLES = {
    'music-box'(ac, bus, dur, M, rng, prog, beat, bar) {
      eachBar(dur, bar, prog, (ch, t0) => {
        const up = chordMidi(ch, 72), seq = [0, 1, 2, 1, 2, 1, 0, 1];
        seq.forEach((k, i) => { const t = t0 + i * beat * 0.5; if (t < dur) bell(ac, bus, t, up[k % up.length] + (i === 4 ? 12 : 0), beat * 1.4, 0.05); });
        bass(ac, bus, t0, bassMidi(ch.root) + 12, beat * 2, 0.16);
      });
    },
    keys(ac, bus, dur, M, rng, prog, beat, bar) {
      eachBar(dur, bar, prog, (ch, t0) => {
        [0, 1.5, 2.5].forEach((o, j) => { const t = t0 + o * beat; if (t < dur) chordMidi(ch, 60).forEach(m => key(ac, bus, t, m, beat * (j ? 0.9 : 1.6), 0.03)); });
        for (let i = 1; i < 8; i += 2) { const t = t0 + i * beat * 0.5; if (t < dur) hit(ac, bus, t, 0.05, 'highpass', 7000, 0.02); }
        bass(ac, bus, t0, bassMidi(ch.root), beat * 1.8, 0.26);
        bass(ac, bus, t0 + 2.5 * beat, bassMidi(ch.root) + 7, beat * 0.9, 0.18);
      });
    },
    ambient(ac, bus, dur, M, rng, prog, beat, bar) {
      eachBar(dur, bar, prog, (ch, t0) => {
        chordMidi(ch, 48).forEach(m => { const o = ac.createOscillator(), g = ac.createGain(), f = ac.createBiquadFilter();
          o.type = 'sine'; o.frequency.value = mtof(m); f.type = 'lowpass'; f.frequency.value = 900; g.gain.setValueAtTime(0.0001, t0);
          g.gain.linearRampToValueAtTime(0.03, t0 + bar * 0.5); g.gain.linearRampToValueAtTime(0.0001, t0 + bar * 1.05); o.connect(f); f.connect(g); g.connect(bus); o.start(t0); o.stop(t0 + bar * 1.1); });
        const up = chordMidi(ch, 76); for (let i = 0; i < 3; i++) { const t = t0 + (i * 1.3 + rng() * 0.5) * beat; if (t < dur) bell(ac, bus, t, up[Math.floor(rng() * up.length)], beat * 2.5, 0.035); }
        bass(ac, bus, t0, bassMidi(ch.root) + 12, bar * 0.9, 0.12);
      });
    },
    guitar(ac, bus, dur, M, rng, prog, beat, bar) {
      eachBar(dur, bar, prog, (ch, t0) => {
        [0, 1.5, 2, 3.5].forEach((o, j) => { const t = t0 + o * beat; if (t < dur) chordMidi(ch, 52).forEach((m, i, a) => pluck(ac, bus, t + (j % 2 ? a.length - 1 - i : i) * 0.028, m + (i ? 12 : 0), beat * 1.1, 0.045)); });
        bass(ac, bus, t0, bassMidi(ch.root), beat * 1.6, 0.26);
        bass(ac, bus, t0 + 2 * beat, bassMidi(ch.root) + 7, beat * 1.4, 0.2);
      });
    },
    pulse(ac, bus, dur, M, rng, prog, beat, bar) {
      eachBar(dur, bar, prog, (ch, t0) => {
        for (let i = 0; i < 8; i++) { const t = t0 + i * beat * 0.5; if (t < dur) tone(ac, bus, t, mtof(bassMidi(ch.root) + (i % 4 === 3 ? 12 : 0)), beat * 0.45, 0.2, { type: 'triangle', lp: 420, attack: 0.008 }); }
        pad(ac, bus, t0, chordMidi(ch, 60), bar * 0.98, 0.01);
        kick(ac, bus, t0, 0.14); kick(ac, bus, t0 + 2 * beat, 0.1);
      });
    },
    strings(ac, bus, dur, M, rng, prog, beat, bar) {
      eachBar(dur, bar, prog, (ch, t0) => {
        chordMidi(ch, 55).concat(chordMidi(ch, 67)).forEach(m => [-6, 6].forEach(det => { const o = ac.createOscillator(), f = ac.createBiquadFilter(), g = ac.createGain();
          o.type = 'sawtooth'; o.frequency.value = mtof(m); o.detune.value = det; f.type = 'lowpass'; f.frequency.value = 1100; g.gain.setValueAtTime(0.0001, t0);
          g.gain.linearRampToValueAtTime(0.0055, t0 + bar * 0.45); g.gain.linearRampToValueAtTime(0.0001, t0 + bar * 1.08); o.connect(f); f.connect(g); g.connect(bus); o.start(t0); o.stop(t0 + bar * 1.1); }));
        tone(ac, bus, t0, mtof(bassMidi(ch.root)), beat * 0.5, 0.24, { type: 'triangle', lp: 500 });
        tone(ac, bus, t0 + 2 * beat, mtof(bassMidi(ch.root) + 7), beat * 0.5, 0.18, { type: 'triangle', lp: 500 });
      });
    },
  };

  // ── backing track ──────────────────────────────────────────────
  function build(ac, bus, dur, spec, rng) {
    const M = spec.music, beat = 60 / M.bpm, step = beat / 4, bar = beat * 4, prog = M.prog.map(parse), sw = M.swing || 0;
    const calm = M.soft !== false, style = M.drums === 'none' ? 'none' : calm ? 'soft' : M.drums || 'lofi';   // calm: no claps, no arp
    if (calm && M.style && STYLES[M.style]) return STYLES[M.style](ac, bus, dur, M, rng, prog, beat, bar);   // other arrangements (see below)
    const K = { lofi: [0, 10], bounce: [0, 6, 8, 12], soft: [0], none: [] }[style], C = { lofi: [4, 12], bounce: [4, 12], soft: [], none: [] }[style];
    for (let b = 0; b * bar < dur; b++) {
      const ch = prog[b % prog.length], t0 = b * bar, tones = ch.tones.map(x => ch.root + x);
      pad(ac, bus, t0, tones.map(m => 48 + m % 12 + (m % 12 < 5 ? 12 : 0)), bar * 0.98, 0.016);          // chord pad, kept in one octave
      for (let s = 0; s < 16; s++) {
        const t = t0 + s * step + (s % 2 ? sw * step : 0); if (t >= dur) break;
        const lift = M.build ? 0.45 + 0.55 * Math.min(t / dur, 1) : 1;
        if (K.includes(s)) kick(ac, bus, t, style === 'soft' ? 0.22 : 0.38);
        if (C.includes(s)) clap(ac, bus, t, 0.1);
        if (style !== 'none' && s % 2 === 0) hat(ac, bus, t, (s % 4 === 2 ? 0.05 : 0.028) * lift);
        if (style === 'bounce' && s === 15) hat(ac, bus, t, 0.03 * lift);
        if (s === 0) bass(ac, bus, t, bassMidi(ch.root), beat * 1.7, 0.3);
        if (s === 10) bass(ac, bus, t, bassMidi(ch.root) + (rng() < 0.5 ? 12 : 7), beat * 0.9, 0.2);
        if (M.arp && !calm && [0, 3, 6, 8, 11, 14].includes(s)) {
          const idx = [0, 3, 6, 8, 11, 14].indexOf(s), m = 60 + ch.root % 12 + ch.tones[idx % ch.tones.length] + (idx % 2 ? 12 : 0);
          pluck(ac, bus, t, m, beat * 0.9, 0.05 * lift);
        }
      }
    }
  }

  // ── bounce notes: snapped to the key, quantised to 16ths ───────
  const snap = (m, M) => {
    if (M.snap === false) return m;
    const scale = PENTA[M.mode || 'major'], key = ROOT[M.key]; let best = m, bd = 99;
    for (let c = m - 7; c <= m + 7; c++) { const deg = ((c - key) % 12 + 12) % 12; if (scale.includes(deg) && Math.abs(c - m) < bd) { bd = Math.abs(c - m); best = c; } }
    return best;
  };
  // The calm mix is the default (spec.music.soft: false gives the old sound). Hits closer than two 16ths are dropped (not
  // delayed), and each one plays the next tone of the current bar's chord, walking up and down and rising a little over the
  // video, so the hits form a tune. The instrument follows what is on screen (spec.music.voice overrides). Song videos
  // (snap: false) keep every melody note. No noise burst.
  const VOICE = { basket: 'bounce', dominoes: 'wood', plinko: 'wood', breaker: 'wood', paint: 'bubble', flagrace: 'bubble', planetrace: 'bubble', split: 'bubble', swarm: 'bubble', teams: 'bubble', sort: 'wood', doors: 'wood', marble: 'glass', orbit: 'bell' };   // others: 'soft' (chime)
  function softEvents(events, spec) {
    const M = spec.music, grid = 60 / M.bpm / 4, prog = M.prog.map(parse), voice = M.voice || VOICE[spec.physics] || 'soft', out = [];
    const home = 55 + (ROOT[M.key] + 5) % 12, third = M.mode === 'minor' ? 3 : 4;     // key note between G3 and F#4
    let last = -9, lastBig = -9, i = 0;
    events.slice().sort((a, b) => a.f - b.f).forEach(e => {
      const t = e.f / 60; let slot = Math.round(t / grid);
      if (e.name === 'win') return out.push({ t, name: 'softwin', arg: [home, home + third, home + 7, home + 12] });
      const big = e.name === 'shatter';
      if (!big && M.snap === false) {                                                 // melody: one per 16th, wait up to 4 slots
        const free = Math.max(slot, last + 1); if (free - slot > 4) return;
        last = free; return out.push({ t: free * grid, name: 'lead', arg: e.arg });
      }
      if (big) { if (slot - lastBig < 4) return; lastBig = slot; }                    // soft chords: at most one per beat
      else { if (slot - last < 2) return; last = slot; }
      const ch = prog[Math.floor(slot / 16) % prog.length], pool = [], low = 55 + Math.round(7 * Math.min(t / spec.duration, 1));
      for (let m = low; m <= low + 14; m++) if (ch.tones.some(x => (m - ch.root - x) % 12 === 0)) pool.push(m);
      const k = i++ % (2 * pool.length - 2);
      out.push({ t: slot * grid, name: big ? 'bloom' : voice, arg: !big && spec.physics === 'sort' ? snap(e.arg, M) : pool[Math.min(k, 2 * pool.length - 2 - k)] });   // sort: pitch = bar height
    });
    return out;
  }
  function mapEvents(events, spec) {
    if (spec.music.soft !== false) return softEvents(events, spec);
    const M = spec.music, grid = 60 / M.bpm / 4, used = new Set(), out = [];
    events.slice().sort((a, b) => a.f - b.f).forEach(e => {
      const t = e.f / 60;
      if (e.name === 'note' || e.name === 'tick') {
        let slot = Math.round(t / grid);
        if (e.name === 'note') { let n = 0; while (used.has(slot) && n++ < 4) slot++; if (used.has(slot)) return; }
        else if (used.has('t' + slot)) return;                                // ticks: drop extras on the same 16th
        used.add(e.name === 'note' ? slot : 't' + slot);
        out.push({ t: slot * grid, name: e.name, arg: snap(e.arg, M) });
      } else out.push({ t, name: e.name, arg: e.arg });
    });
    return out;
  }

  E.music = { build, mapEvents, snap };
})();
