// engine/runtime.js — the ONE loop/audio/recorder shared by every simulation.
// A sim = specs/<ver>/<name>.json  ->  theme (engine/themes/<theme>.js) + physics (engine/physics/<physics>.js).
// Recording contract kept for record_playwright.py: #btn-record, startAmbient(), forceStopRecording(), SIM_DURATION_SEC.
// URL: player.html?spec=v4/07_pentagon_refract[&manual=1]   manual=1 -> no rAF, QA/renderer drives Engine.advance(n).
(function () {
  'use strict';
  let W = 1080, H = 1920; const DT = 1000 / 60;
  const E = window.Engine = { W, H, DT, themes: {}, physics: {}, frame: 0, events: [], ready: false, error: null };

  const q = new URLSearchParams(location.search);
  const specName = q.get('spec');
  const manual = q.get('manual') === '1';

  // Seeded RNG: same spec -> identical animation every run (live, QA and offline render).
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      let t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  E.mulberry32 = mulberry32;
  E.rng = mulberry32(1);

  E.hexToHue = function (hex) {
    const n = parseInt(hex.replace('#', ''), 16);
    const r = (n >> 16 & 255) / 255, g = (n >> 8 & 255) / 255, b = (n & 255) / 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
    if (!d) return 0;
    const h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return (h * 60 + 360) % 360;
  };

  // ── Synth: takes any AudioContext (live OR OfflineAudioContext) so the renderer can replay E.events ──
  E.synth = {
    ping(ac, dest, t, hue) {
      const o = ac.createOscillator(), g = ac.createGain();
      o.type = 'sine'; o.frequency.value = 200 + (hue / 360) * 680;
      o.connect(g); g.connect(dest);
      g.gain.setValueAtTime(0.18, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.55);
      o.start(t); o.stop(t + 0.55);
    },
    note(ac, dest, t, midi) {                         // bell/kalimba pluck: fundamental + 2 partials, bright attack, 1 s tail
      const f = 440 * Math.pow(2, (midi - 69) / 12);
      [[1, 0.22, 1.0], [2, 0.09, 0.7], [3.01, 0.04, 0.4], [4.2, 0.015, 0.25]].forEach(([m, a, len]) => {
        const o = ac.createOscillator(), g = ac.createGain();
        o.type = 'sine'; o.frequency.value = f * m; o.connect(g); g.connect(dest);
        g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(a, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0006, t + len); o.start(t); o.stop(t + len + 0.05);
      });
    },
    tick(ac, dest, t, midi) {                         // short soft blip (plinko pegs)
      const o = ac.createOscillator(), g = ac.createGain();
      o.type = 'triangle'; o.frequency.value = 440 * Math.pow(2, (midi - 69) / 12); o.connect(g); g.connect(dest);
      g.gain.setValueAtTime(0.15, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.12); o.start(t); o.stop(t + 0.13);
    },
    shatter(ac, dest, t) {                            // noise burst + falling glass pings
      const n = Math.floor(ac.sampleRate * 0.35), buf = ac.createBuffer(1, n, ac.sampleRate), d = buf.getChannelData(0);
      let x = 12345; for (let i = 0; i < n; i++) { x = (x * 1664525 + 1013904223) >>> 0; d[i] = (x / 2147483648 - 1) * Math.exp(-i / (n * 0.25)); }
      const src = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
      src.buffer = buf; f.type = 'highpass'; f.frequency.value = 2500; g.gain.value = 0.25;
      src.connect(f); f.connect(g); g.connect(dest); src.start(t);
      [88, 84, 79].forEach((m, i) => E.synth.note(ac, dest, t + i * 0.05, m));
    },
    win(ac, dest, t) { [60, 64, 67, 72, 76].forEach((m, i) => E.synth.note(ac, dest, t + i * 0.09, m)); },
    // calm mix voices (engine/music.js picks one per video): rounded sine tones, no clanging partials, no noise
    blip(ac, dest, t, midi, vol, len, from = 1, attack = 0.02) {          // from: start pitch as a multiple of the note, glides to it
      const o = ac.createOscillator(), g = ac.createGain(), f = 440 * Math.pow(2, (midi - 69) / 12);
      o.type = 'sine'; o.frequency.setValueAtTime(f * from, t); o.frequency.exponentialRampToValueAtTime(f, t + 0.06); o.connect(g); g.connect(dest);
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + attack); g.gain.exponentialRampToValueAtTime(0.0006, t + len); o.start(t); o.stop(t + len + 0.05);
    },
    soft(ac, dest, t, midi, vol = 1, len = 0.6) { E.synth.blip(ac, dest, t, midi, 0.1 * vol, len); E.synth.blip(ac, dest, t, midi + 12, 0.015 * vol, len / 2); },   // chime
    lead(ac, dest, t, midi) { E.synth.soft(ac, dest, t, midi, 2.2); },    // song melody: same chime, louder
    wood(ac, dest, t, midi) { E.synth.blip(ac, dest, t, midi, 0.13, 0.28, 1, 0.008); E.synth.blip(ac, dest, t, midi + 24, 0.012, 0.05, 1, 0.008); },   // marimba knock
    bounce(ac, dest, t, midi) { E.synth.blip(ac, dest, t, midi, 0.13, 0.3, 1.6, 0.01); },     // round ball thump
    bubble(ac, dest, t, midi) { E.synth.blip(ac, dest, t, midi, 0.11, 0.22, 0.7); },          // small rising pop
    glass(ac, dest, t, midi) { E.synth.blip(ac, dest, t, midi + 12, 0.07, 0.18, 1, 0.006); E.synth.blip(ac, dest, t, midi + 19, 0.018, 0.09, 1, 0.006); },   // light glass clink
    bell(ac, dest, t, midi) { E.synth.blip(ac, dest, t, midi - 12, 0.11, 1.1, 1, 0.03); E.synth.blip(ac, dest, t, midi, 0.03, 0.8, 1, 0.03); },     // low soft bell
    bloom(ac, dest, t, midi) { E.synth.soft(ac, dest, t, midi, 1.1, 1.2); E.synth.soft(ac, dest, t, midi - 12, 1.1, 1.2); },
    softwin(ac, dest, t, midis) { midis.forEach((m, i) => E.synth.soft(ac, dest, t + i * 0.14, m, 1, 1.1)); },
    drone(ac, dest, t, freqs) {
      freqs.forEach((freq, i) => {
        const o = ac.createOscillator(), g = ac.createGain();
        const lfo = ac.createOscillator(), lg = ac.createGain();
        o.type = 'sawtooth'; o.frequency.value = freq;
        lfo.frequency.value = 0.1 + i * 0.06; lg.gain.value = 0.035;
        lfo.connect(lg); lg.connect(g.gain);
        o.connect(g); g.connect(dest);
        g.gain.setValueAtTime(0, t);
        g.gain.linearRampToValueAtTime(0.05, t + 3 + i);
        o.start(t); lfo.start(t);
      });
    }
  };

  // ── Audio chain shared by live playback and offline render: bus -> (dry + reverb) -> compressor -> master -> outputs ──
  function makeIR(ac) {                                    // synthetic 1.6 s room reverb (deterministic noise)
    const n = Math.floor(ac.sampleRate * 1.6), ir = ac.createBuffer(2, n, ac.sampleRate); let x = 24681357;
    for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < n; i++) { x = (x * 1664525 + 1013904223) >>> 0; d[i] = (x / 2147483648 - 1) * Math.pow(1 - i / n, 3); } }
    return ir;
  }
  function makeBus(ac, outs) {
    const bus = ac.createGain(), comp = ac.createDynamicsCompressor(), master = ac.createGain(), conv = ac.createConvolver(), wet = ac.createGain();
    comp.threshold.value = -20; comp.knee.value = 12; comp.ratio.value = 3; comp.attack.value = 0.005; comp.release.value = 0.15;
    master.gain.value = 0.9; conv.buffer = makeIR(ac); wet.gain.value = 0.22;
    bus.connect(comp); bus.connect(conv); conv.connect(wet); wet.connect(comp); comp.connect(master); outs.forEach(o => master.connect(o));
    return { bus, master, wet };
  }
  // backing track + (for offline) all logged sfx. mix: undefined | 'music' | 'events' (used to balance levels)
  function scheduleAudio(ac, bus, dur, mix) {
    const spec = E.spec, rng = mulberry32((spec.seed || 1) + 99);
    if (spec.music) { if (mix !== 'events') E.music.build(ac, bus, dur, spec, rng); }
    else if (mix !== 'events') E.theme.bed(ac, bus, 0, dur, rng);
  }
  let actx = null, bus = null, audioDest = null;
  const liveSnap = (name, arg) => (name === 'note' || name === 'tick') && E.spec.music ? E.music.snap(arg, E.spec.music) : arg;
  E.sfx = function (name, arg) {
    E.events.push({ f: E.frame, name, arg });
    if (actx && E.synth[name]) E.synth[name](actx, bus, actx.currentTime, liveSnap(name, arg));
  };
  function initAudio() {
    if (actx) { if (actx.state === 'suspended') actx.resume(); return; }
    actx = new (window.AudioContext || window.webkitAudioContext)();
    audioDest = actx.createMediaStreamDestination();
    bus = makeBus(actx, [actx.destination, audioDest]).bus;
    const spec = E.spec, rng = mulberry32((spec.seed || 1) + 99), dur = spec.duration + 2;
    if (spec.music) E.music.build(actx, bus, dur, spec, rng); else E.theme.bed(actx, bus, actx.currentTime, dur, rng);
  }
  window.startAmbient = initAudio;

  // ── Recorder (MediaRecorder, same contract as the old shells) ──
  let mediaRecorder, recChunks = [], recTimer, isRecording = false;
  const $ = id => document.getElementById(id);
  function startRecording() {
    if (isRecording) return;
    initAudio(); isRecording = true;
    $('btn-record').textContent = '⏹ STOP'; $('btn-record').classList.add('recording');
    $('rec-panel').style.display = 'block';
    const tracks = [...E.canvas.captureStream(60).getTracks(), ...audioDest.stream.getTracks()];
    const opts = MediaRecorder.isTypeSupported('video/webm;codecs=vp9,opus')
      ? { mimeType: 'video/webm;codecs=vp9,opus', videoBitsPerSecond: 8_000_000 }
      : { mimeType: 'video/webm', videoBitsPerSecond: 6_000_000 };
    recChunks = []; mediaRecorder = new MediaRecorder(new MediaStream(tracks), opts);
    mediaRecorder.ondataavailable = e => { if (e.data.size > 0) recChunks.push(e.data); };
    mediaRecorder.onstop = () => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob(recChunks, { type: 'video/webm' }));
      a.download = `${specName.replace('/', '_')}_${Date.now()}.webm`; a.click();
    };
    mediaRecorder.start(100);
    const t0 = Date.now();
    recTimer = setInterval(() => {
      const s = Math.floor((Date.now() - t0) / 1000);
      $('rec-time').textContent = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
    }, 500);
  }
  function stopRecording() {
    if (!mediaRecorder || !isRecording) return;
    mediaRecorder.stop(); isRecording = false; clearInterval(recTimer);
    $('btn-record').textContent = '⏺ REC'; $('btn-record').classList.remove('recording');
    $('rec-panel').style.display = 'none';
  }
  window.forceStopRecording = stopRecording;

  // ── Loop: fixed 60 Hz timestep (frame count == time), independent of monitor refresh ──
  function stepFrame() { E.sim.update(); E.frame++; }
  function render() {
    const ctx = E.ctx, spec = E.spec;
    E.theme.drawBg(ctx, E);
    const v = spec.view;                                        // spec.view = {zoom, x, y, toY}: enlarge the action; sim point (x, y) lands on the screen centre line at toY
    if (v) { ctx.save(); ctx.translate(W / 2, v.toY || 960); ctx.scale(v.zoom || 1, v.zoom || 1); ctx.translate(-(v.x || W / 2), -(v.y || H / 2)); }
    E.sim.draw(ctx, E);
    if (v) ctx.restore();
    E.theme.drawHUD(ctx, E, E.sim.hud());
    if (E.sim.overlay) E.sim.overlay(ctx);
    const el = E.frame * DT, fadeStart = (spec.duration - 2) * 1000;
    if (spec.end === 'fade_black' && el >= fadeStart) {          // 'loop' sims end on a frame that matches their start
      ctx.fillStyle = `rgba(0,0,0,${Math.min((el - fadeStart) / 2000, 1)})`; ctx.fillRect(0, 0, W, H);
    }
    if (el >= spec.duration * 1000 && isRecording) stopRecording();
  }
  // Offline audio: replay the theme bed + every logged sfx event into an OfflineAudioContext. Returns base64 int16 stereo.
  E.renderAudio = async function (mix) {
    const sr = 44100, dur = E.spec.duration, ac = new OfflineAudioContext(2, Math.ceil(sr * dur), sr);
    const chain = makeBus(ac, [ac.destination]);
    if (E.spec.music && E.spec.music.soft !== false) chain.wet.gain.value = 0.1;      // less echo in the calm mix
    scheduleAudio(ac, chain.bus, dur, mix);
    if (mix !== 'music') {
      const evs = E.spec.music ? E.music.mapEvents(E.events, E.spec) : E.events.map(e => ({ t: e.f / 60, name: e.name, arg: e.arg }));
      evs.forEach(e => { if (e.t < dur && E.synth[e.name]) E.synth[e.name](ac, chain.bus, e.t, e.arg); });
    }
    chain.master.gain.setValueAtTime(0.9, Math.max(dur - 0.7, 0)); chain.master.gain.linearRampToValueAtTime(0, dur);   // no click at the loop point
    const buf = await ac.startRendering(), L = buf.getChannelData(0), R = buf.getChannelData(1);
    const pcm = new Int16Array(L.length * 2);
    for (let i = 0; i < L.length; i++) { pcm[2 * i] = Math.max(-1, Math.min(1, L[i])) * 32767; pcm[2 * i + 1] = Math.max(-1, Math.min(1, R[i])) * 32767; }
    let bin = ''; const u8 = new Uint8Array(pcm.buffer);
    for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    return btoa(bin);
  };
  E.advance = function (n) { for (let i = 0; i < n; i++) stepFrame(); render(); };
  E.debug = function () { return Object.assign({ frame: E.frame, events: E.events.length }, E.sim.debug()); };

  let acc = 0, last = null;
  function tick(ts) {
    if (last === null) last = ts;
    acc += Math.min(ts - last, 100); last = ts;
    while (acc >= DT) { stepFrame(); acc -= DT; }
    render();
    requestAnimationFrame(tick);
  }

  const load = src => new Promise((res, rej) => {
    const s = document.createElement('script');
    s.src = src; s.onload = res; s.onerror = () => rej(new Error('failed to load ' + src));
    document.head.appendChild(s);
  });

  (async function boot() {
    if (!specName) throw new Error('missing ?spec=<ver>/<name>');
    const spec = await (await fetch(`specs/${specName}.json`)).json();
    if (q.get('seed')) spec.seed = +q.get('seed');           // tools/seed_search.py
    try { const o = JSON.parse(q.get('params') || '{}'); spec.params = spec.params || {};           // website sandbox: numeric param overrides only
      Object.keys(o).forEach(k => { if (typeof o[k] === 'number' && isFinite(o[k])) spec.params[k] = o[k]; }); } catch (e) { /* ignore bad params */ }
    E.spec = spec; window.SIM_DURATION_SEC = spec.duration; window.SIM_END_BEHAVIOR = spec.end || 'loop';
    if (spec.size) { [W, H] = spec.size; E.W = W; E.H = H; }       // long videos: "size": [1920, 1080] (must be set before theme and physics load)
    await load(`engine/themes/${spec.theme}.js`);
    await load(`engine/physics/${spec.physics}.js`);
    if (spec.music) await load('engine/music.js');
    E.theme = E.themes[spec.theme];
    E.rng = mulberry32(spec.seed || 1);
    E.canvas = $('c'); E.canvas.width = W; E.canvas.height = H; E.ctx = E.canvas.getContext('2d');
    E.sim = E.physics[spec.physics].create(spec, E);
    document.title = `${spec.title} · ${spec.theme}`;
    $('btn-record').onclick = () => isRecording ? stopRecording() : startRecording();
    E.ready = true;
    if (manual) render(); else requestAnimationFrame(tick);
  })().catch(e => { console.error('[Engine]', e); E.error = String(e); });
})();
