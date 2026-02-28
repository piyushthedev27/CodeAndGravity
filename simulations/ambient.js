// ambient.js  VERSION v2.0
// CodeAndGravity — Universal Audio Engine
// Works across all 45 simulations (v1, v2, v3)
//
// ── MUSIC ──────────────────────────────────────────────────────
//   window.startAmbient()                 Auto-pick track by mood tag
//   window.startAmbientForMood('epic')    Pick track by mood name
//   window.stopAmbient()                  Stop music
//
//   Moods available:
//     'bouncy'   → upbeat, 120 BPM  (marble race, galton, ball multiply)
//     'relaxed'  → lo-fi, 85 BPM   (pendulums, fluid, spring galaxy)
//     'epic'     → cinematic, 95 BPM (wrecking ball, domino, catapult)
//     'chaos'    → dark, 110 BPM   (double pendulum, tornado, black hole)
//     'minimal'  → sparse, 100 BPM  (sorting, sine wave, harmonograph)
//     'energetic'→ fast, 130 BPM   (brick breaker, pinball, snooker)
//     'dreamy'   → ambient, 75 BPM  (cloth, lissajous, boids)
//     'tense'    → building, 105 BPM (avalanche, tower, ragdoll)
//
// ── SOUND EFFECTS ──────────────────────────────────────────────
//   window.playBounce(ballY, canvasH)     Musical scale bounce
//   window.playBounceFlat(pitch)          Simple bounce at fixed pitch
//   window.playPegHit()                   Galton/plinko peg hit
//   window.playDestroy()                  Brick/block destroyed
//   window.playColorChange()              Ball color change / level up
//   window.playClack()                    Domino / wooden clack
//   window.playBassHit()                  Heavy wrecking ball hit
//   window.playLaunch()                   Catapult / cannon launch
//   window.playSplash()                   Water / fluid drop
//   window.playFinish()                   Race finish / completion fanfare
//   window.playChime(index)               Bead/chime by index (0-11)
//   window.playPop(size)                  Ball split / pop (size 0-1)
//   window.playCollision(speed)           Matter.js collision (speed = depth)
//   window.playRumble()                   Continuous rumble (avalanche etc)
//   window.stopRumble()                   Stop the rumble
//
// ── PHYSICS HELPERS ────────────────────────────────────────────
//   window.enforceMinSpeed(ball, min)     Prevent ball stopping
//   window.getAudioCtx()                  Returns { ctx, destination }
//
// ── RECORDING & SIGNALS ────────────────────────────────────────
//   window.signalSimComplete(label)       Mark sim as done
//   window.initRecordingStudio(canvas)    Recording UI
// ████████████████████████████████████████████████████████████████

(function () {
    'use strict';

    // ─────────────────────────────────────────────────────────────
    //  AUDIO CONTEXT BOOTSTRAP
    // ─────────────────────────────────────────────────────────────
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    let actx = null;
    let masterGain = null;
    let sfxGain = null;
    let musicGain = null;
    let mediaDest = null;

    function getCtx() {
        if (!actx) {
            actx = new AudioCtx();

            // Master bus
            masterGain = actx.createGain();
            masterGain.gain.value = 0.9;
            masterGain.connect(actx.destination);

            // Music sub-bus (quieter so SFX cut through)
            musicGain = actx.createGain();
            musicGain.gain.value = 0.55;
            musicGain.connect(masterGain);

            // SFX sub-bus (louder, more present)
            sfxGain = actx.createGain();
            sfxGain.gain.value = 0.85;
            sfxGain.connect(masterGain);

            // Media destination for recording
            mediaDest = actx.createMediaStreamDestination();
            masterGain.connect(mediaDest);
        }
        if (actx.state === 'suspended') actx.resume();
        return actx;
    }

    // ─────────────────────────────────────────────────────────────
    //  SHARED INSTRUMENT BUILDERS
    //  (low-level synth functions used by tracks and SFX)
    // ─────────────────────────────────────────────────────────────

    function osc(freq, type, startT, stopT, gainVal, destination, detune = 0) {
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.type = type;
        o.frequency.value = freq;
        if (detune) o.detune.value = detune;
        g.gain.setValueAtTime(gainVal, startT);
        g.gain.exponentialRampToValueAtTime(0.0001, stopT);
        o.connect(g);
        g.connect(destination);
        o.start(startT);
        o.stop(stopT + 0.05);
        return { o, g };
    }

    function noise(type = 'white', startT, duration, gainVal, lpFreq, destination) {
        const len = actx.sampleRate * duration;
        const buf = actx.createBuffer(1, len, actx.sampleRate);
        const data = buf.getChannelData(0);
        for (let i = 0; i < len; i++)
            data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (len * 0.5));
        const src = actx.createBufferSource();
        src.buffer = buf;
        const flt = actx.createBiquadFilter();
        flt.type = type === 'highpass' ? 'highpass' : 'lowpass';
        flt.frequency.value = lpFreq || 800;
        const g = actx.createGain();
        g.gain.value = gainVal;
        src.connect(flt);
        flt.connect(g);
        g.connect(destination);
        src.start(startT);
        return src;
    }

    // ── Drum machines ─────────────────────────────────────────────

    function kick(t, freq = 160, vol = 0.85, destination) {
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.frequency.setValueAtTime(freq, t);
        o.frequency.exponentialRampToValueAtTime(0.01, t + 0.28);
        g.gain.setValueAtTime(vol, t);
        g.gain.exponentialRampToValueAtTime(0.0001, t + 0.30);
        o.connect(g); g.connect(destination);
        o.start(t); o.stop(t + 0.35);
    }

    function snare(t, freq = 220, vol = 0.4, destination) {
        const o = actx.createOscillator();
        const og = actx.createGain();
        o.frequency.setValueAtTime(freq, t);
        o.frequency.exponentialRampToValueAtTime(80, t + 0.08);
        og.gain.setValueAtTime(vol * 0.7, t);
        og.gain.exponentialRampToValueAtTime(0.0001, t + 0.14);
        o.connect(og); og.connect(destination);
        o.start(t); o.stop(t + 0.16);
        noise('highpass', t, 0.18, vol * 1.1, 2800, destination);
    }

    function hihat(t, open = false, vol = 0.2, destination) {
        const len = actx.sampleRate * (open ? 0.14 : 0.025);
        const buf = actx.createBuffer(1, len, actx.sampleRate);
        const data = buf.getChannelData(0);
        const decay = open ? len * 0.55 : len * 0.38;
        for (let i = 0; i < len; i++)
            data[i] = (Math.random() * 2 - 1) * Math.exp(-i / decay);
        const src = actx.createBufferSource();
        src.buffer = buf;
        const flt = actx.createBiquadFilter();
        flt.type = 'highpass';
        flt.frequency.value = 9500;
        const g = actx.createGain();
        g.gain.value = vol;
        src.connect(flt); flt.connect(g); g.connect(destination);
        src.start(t);
    }

    function bass(t, freq, STEP, waveform = 'sawtooth', cutoff = 400, vol = 0.5, destination) {
        const o = actx.createOscillator();
        const flt = actx.createBiquadFilter();
        const g = actx.createGain();
        o.type = waveform;
        o.frequency.value = freq;
        flt.type = 'lowpass';
        flt.frequency.value = cutoff;
        flt.Q.value = 3.5;
        g.gain.setValueAtTime(vol, t);
        g.gain.exponentialRampToValueAtTime(0.0001, t + STEP * 2.2);
        o.connect(flt); flt.connect(g); g.connect(destination);
        o.start(t); o.stop(t + STEP * 2.5);
    }

    function lead(t, freq, STEP, waveform = 'square', vol = 0.10, detune = 0, destination) {
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.type = waveform;
        o.frequency.value = freq;
        o.detune.value = detune;
        g.gain.setValueAtTime(vol, t);
        g.gain.exponentialRampToValueAtTime(0.0001, t + STEP * 1.8);
        o.connect(g); g.connect(destination);
        o.start(t); o.stop(t + STEP * 2);
    }

    function pad(t, freq, STEP, destination) {
        for (const dt of [-9, 9]) {
            const o = actx.createOscillator();
            const flt = actx.createBiquadFilter();
            const g = actx.createGain();
            o.type = 'triangle';
            o.frequency.value = freq;
            o.detune.value = dt;
            flt.type = 'lowpass'; flt.frequency.value = 700; flt.Q.value = 1;
            g.gain.setValueAtTime(0.07, t);
            g.gain.linearRampToValueAtTime(0.055, t + STEP * 2);
            g.gain.exponentialRampToValueAtTime(0.0001, t + STEP * 3.8);
            o.connect(flt); flt.connect(g); g.connect(destination);
            o.start(t); o.stop(t + STEP * 4.2);
        }
    }

    // ─────────────────────────────────────────────────────────────
    //  8 MUSIC TRACKS
    // ─────────────────────────────────────────────────────────────

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 1 — BOUNCY (120 BPM) — Galton, marble race, plinko
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_BOUNCY = {
        name: 'Bouncy', mood: 'bouncy', bpm: 120,
        kick: [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
        snare: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        hihat: [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1],
        openHat: [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0],
        bassN: [130.8, 0, 130.8, 0, 0, 98, 0, 110, 130.8, 0, 130.8, 0, 98, 0, 110, 0],
        arpN: [523, 0, 0, 392, 0, 523, 0, 0, 659, 0, 0, 494, 0, 0, 659, 0],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 160, 0.85, dest);
            if (this.snare[s]) snare(t, 240, 0.42, dest);
            if (this.hihat[s]) hihat(t, false, 0.20, dest);
            if (this.openHat[s]) hihat(t, true, 0.32, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'sawtooth', 420, 0.52, dest);
            if (this.arpN[s]) lead(t, this.arpN[s], STEP, 'square', 0.10, -5, dest);
        }
    };

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 2 — RELAXED (85 BPM) — Pendulums, spring, fluid
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_RELAXED = {
        name: 'Relaxed', mood: 'relaxed', bpm: 85,
        kick: [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0],
        snare: [0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0],
        hihat: [1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1],
        openHat: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
        bassN: [73.4, 0, 0, 0, 0, 0, 65.4, 0, 82.4, 0, 0, 0, 0, 87.3, 0, 0],
        arpN: [293.7, 0, 0, 0, 349.2, 0, 0, 261.6, 0, 0, 293.7, 0, 0, 0, 0, 261.6],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 120, 0.65, dest);
            if (this.snare[s]) snare(t, 190, 0.28, dest);
            if (this.hihat[s]) hihat(t, false, 0.13, dest);
            if (this.openHat[s]) hihat(t, true, 0.18, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'triangle', 320, 0.42, dest);
            if (this.arpN[s]) pad(t, this.arpN[s], STEP, dest);
        }
    };

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 3 — EPIC (95 BPM) — Wrecking ball, domino, catapult
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_EPIC = {
        name: 'Epic', mood: 'epic', bpm: 95,
        kick: [1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0],
        snare: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0],
        hihat: [1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1],
        openHat: [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
        bassN: [65.4, 0, 65.4, 0, 0, 0, 73.4, 0, 65.4, 0, 0, 82.4, 0, 73.4, 0, 0],
        arpN: [196, 0, 0, 0, 246.9, 0, 0, 0, 220, 0, 0, 0, 261.6, 0, 0, 0],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 200, 1.0, dest);
            if (this.snare[s]) snare(t, 270, 0.52, dest);
            if (this.hihat[s]) hihat(t, false, 0.17, dest);
            if (this.openHat[s]) hihat(t, true, 0.28, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'sawtooth', 260, 0.62, dest);
            if (this.arpN[s]) lead(t, this.arpN[s], STEP, 'sawtooth', 0.09, 5, dest);
        }
    };

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 4 — CHAOS (110 BPM) — Double pendulum, tornado
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_CHAOS = {
        name: 'Chaos', mood: 'chaos', bpm: 110,
        kick: [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0],
        snare: [0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1],
        hihat: [1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0],
        openHat: [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
        bassN: [82.4, 0, 82.4, 0, 0, 0, 73.4, 0, 82.4, 0, 0, 98, 0, 73.4, 0, 0],
        arpN: [311.1, 0, 0, 370, 0, 0, 466.2, 0, 0, 311.1, 0, 0, 370, 0, 0, 0],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 190, 0.95, dest);
            if (this.snare[s]) snare(t, 260, 0.48, dest);
            if (this.hihat[s]) hihat(t, false, 0.19, dest);
            if (this.openHat[s]) hihat(t, true, 0.26, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'sawtooth', 250, 0.60, dest);
            if (this.arpN[s]) lead(t, this.arpN[s], STEP, 'sawtooth', 0.08, 8, dest);
        }
    };

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 5 — MINIMAL (100 BPM) — Sorting, harmonograph
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_MINIMAL = {
        name: 'Minimal', mood: 'minimal', bpm: 100,
        kick: [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
        snare: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
        hihat: [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0],
        openHat: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        bassN: [87.3, 0, 0, 0, 0, 0, 0, 0, 87.3, 0, 0, 0, 0, 0, 0, 0],
        arpN: [349.2, 0, 0, 0, 0, 0, 261.6, 0, 0, 0, 349.2, 0, 0, 0, 0, 0],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 140, 0.70, dest);
            if (this.snare[s]) snare(t, 210, 0.33, dest);
            if (this.hihat[s]) hihat(t, false, 0.14, dest);
            if (this.openHat[s]) hihat(t, true, 0.20, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'triangle', 350, 0.40, dest);
            if (this.arpN[s]) lead(t, this.arpN[s], STEP, 'sine', 0.07, 0, dest);
        }
    };

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 6 — ENERGETIC (130 BPM) — Pinball, brick breaker
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_ENERGETIC = {
        name: 'Energetic', mood: 'energetic', bpm: 130,
        kick: [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
        snare: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1],
        hihat: [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        openHat: [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0],
        bassN: [110, 0, 110, 0, 0, 82.4, 0, 98, 110, 0, 110, 0, 82.4, 0, 98, 0],
        arpN: [440, 0, 0, 330, 440, 0, 0, 550, 440, 0, 330, 0, 440, 0, 550, 0],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 170, 0.90, dest);
            if (this.snare[s]) snare(t, 255, 0.45, dest);
            if (this.hihat[s]) hihat(t, false, 0.18, dest);
            if (this.openHat[s]) hihat(t, true, 0.30, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'sawtooth', 450, 0.55, dest);
            if (this.arpN[s]) lead(t, this.arpN[s], STEP, 'square', 0.11, -7, dest);
        }
    };

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 7 — DREAMY (75 BPM) — Cloth, lissajous, boids
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_DREAMY = {
        name: 'Dreamy', mood: 'dreamy', bpm: 75,
        kick: [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        snare: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        hihat: [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        openHat: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
        bassN: [65.4, 0, 0, 0, 0, 0, 0, 0, 73.4, 0, 0, 0, 0, 0, 0, 0],
        arpN: [261.6, 0, 0, 0, 329.6, 0, 0, 0, 392, 0, 0, 0, 329.6, 0, 0, 0],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 100, 0.50, dest);
            if (this.snare[s]) snare(t, 160, 0.20, dest);
            if (this.hihat[s]) hihat(t, false, 0.10, dest);
            if (this.openHat[s]) hihat(t, true, 0.14, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'sine', 280, 0.35, dest);
            if (this.arpN[s]) pad(t, this.arpN[s], STEP, dest);
        }
    };

    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    //  TRACK 8 — TENSE (105 BPM) — Avalanche, tower collapse
    // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    const T_TENSE = {
        name: 'Tense', mood: 'tense', bpm: 105,
        kick: [1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1],
        snare: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0],
        hihat: [1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0],
        openHat: [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        bassN: [55, 0, 55, 0, 0, 0, 65.4, 0, 55, 0, 0, 73.4, 0, 65.4, 0, 0],
        arpN: [220, 0, 0, 261.6, 0, 0, 311.1, 0, 0, 220, 0, 0, 261.6, 0, 0, 0],
        scheduleStep(t, s, STEP, dest) {
            if (this.kick[s]) kick(t, 180, 0.92, dest);
            if (this.snare[s]) snare(t, 245, 0.47, dest);
            if (this.hihat[s]) hihat(t, false, 0.16, dest);
            if (this.openHat[s]) hihat(t, true, 0.25, dest);
            if (this.bassN[s]) bass(t, this.bassN[s], STEP, 'sawtooth', 230, 0.58, dest);
            if (this.arpN[s]) lead(t, this.arpN[s], STEP, 'sawtooth', 0.07, 12, dest);
        }
    };

    // All tracks indexed by mood
    const ALL_TRACKS = [
        T_BOUNCY, T_RELAXED, T_EPIC, T_CHAOS,
        T_MINIMAL, T_ENERGETIC, T_DREAMY, T_TENSE
    ];

    const MOOD_MAP = {
        bouncy: [T_BOUNCY],
        relaxed: [T_RELAXED, T_DREAMY],
        epic: [T_EPIC, T_TENSE],
        chaos: [T_CHAOS, T_TENSE],
        minimal: [T_MINIMAL, T_DREAMY],
        energetic: [T_ENERGETIC, T_BOUNCY],
        dreamy: [T_DREAMY, T_RELAXED],
        tense: [T_TENSE, T_EPIC],
        // Legacy aliases
        'lo-fi': [T_RELAXED],
        'dark': [T_CHAOS],
        'chill': [T_RELAXED],
    };

    // ─────────────────────────────────────────────────────────────
    //  SCHEDULER
    // ─────────────────────────────────────────────────────────────
    let schedulerTimer = null;
    let nextStepTime = 0;
    let stepIdx = 0;
    let activeTrack = null;
    let ambientRunning = false;

    function runScheduler() {
        if (!actx || !activeTrack) return;
        if (actx.state !== 'running') {
            actx.resume().then(() => { schedulerTimer = setTimeout(runScheduler, 25); });
            return;
        }
        const LOOK_AHEAD = 0.13;
        const STEP = 60 / activeTrack.bpm / 4;
        while (nextStepTime < actx.currentTime + LOOK_AHEAD) {
            const s = stepIdx % 16;
            activeTrack.scheduleStep(nextStepTime, s, STEP, musicGain);
            nextStepTime += STEP;
            stepIdx++;
        }
        schedulerTimer = setTimeout(runScheduler, 25);
    }

    function startAmbient() {
        getCtx();
        if (ambientRunning) {
            if (actx.state === 'suspended') actx.resume();
            return;
        }
        if (!activeTrack) {
            activeTrack = ALL_TRACKS[Math.floor(Math.random() * ALL_TRACKS.length)];
        }
        console.log(`[Music] ♫ ${activeTrack.name} @ ${activeTrack.bpm} BPM`);
        musicGain.gain.setValueAtTime(0, actx.currentTime);
        musicGain.gain.linearRampToValueAtTime(0.55, actx.currentTime + 1.2);
        nextStepTime = actx.currentTime + 0.05;
        stepIdx = 0;
        ambientRunning = true;
        runScheduler();
    }

    function startAmbientForMood(mood) {
        getCtx();
        const options = MOOD_MAP[mood] || ALL_TRACKS;
        activeTrack = options[Math.floor(Math.random() * options.length)];
        ambientRunning = false; // allow restart
        startAmbient();
    }

    function stopAmbient() {
        if (schedulerTimer) { clearTimeout(schedulerTimer); schedulerTimer = null; }
        ambientRunning = false;
        activeTrack = null;
    }

    window.startAmbient = startAmbient;
    window.startAmbientForMood = startAmbientForMood;
    window.stopAmbient = stopAmbient;
    window.getAudioCtx = () => { getCtx(); return { ctx: actx, destination: sfxGain }; };

    // ─────────────────────────────────────────────────────────────
    //  MUSICAL SCALES
    //  Used by playBounce() to map position → note
    // ─────────────────────────────────────────────────────────────
    const SCALES = {
        pentatonic: [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0],
        major: [261.6, 293.7, 329.6, 349.2, 392.0, 440.0, 493.9, 523.3, 587.3, 659.3],
        minor: [261.6, 293.7, 311.1, 349.2, 392.0, 415.3, 466.2, 523.3, 587.3, 622.3],
        chromatic: [261.6, 277.2, 293.7, 311.1, 329.6, 349.2, 370.0, 392.0, 415.3, 440.0,
            466.2, 493.9, 523.3],
        // Higher register for ceiling-based scales
        highPenta: [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7, 1318.5, 1568.0, 1760.0],
    };

    // ─────────────────────────────────────────────────────────────
    //  SOUND EFFECTS — all created fresh (short, safe to call often)
    // ─────────────────────────────────────────────────────────────

    // ── Rate-limiter: skip SFX if called too close together ───────
    const _sfxLastTime = {};
    function _throttle(key, minGap = 0.04) {
        const now = actx ? actx.currentTime : 0;
        if (_sfxLastTime[key] && (now - _sfxLastTime[key]) < minGap) return false;
        _sfxLastTime[key] = now;
        return true;
    }

    /**
     * playBounce(ballY, canvasH, scale?)
     * Maps ball's Y position on canvas to a musical note.
     * Higher on canvas = higher pitch. Most satisfying SFX.
     * scale: 'pentatonic'(default) | 'major' | 'minor' | 'chromatic'
     */
    window.playBounce = function (ballY = 300, canvasH = 1920, scale = 'pentatonic') {
        getCtx();
        if (!_throttle('bounce', 0.035)) return;
        const notes = SCALES[scale] || SCALES.pentatonic;
        const t = Math.max(0, Math.min(1, 1 - ballY / canvasH));
        const idx = Math.round(t * (notes.length - 1));
        const freq = notes[idx];
        const now = actx.currentTime;
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.type = 'sine';
        o.frequency.value = freq;
        g.gain.setValueAtTime(0.18, now);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.14);
        o.connect(g); g.connect(sfxGain);
        o.start(now); o.stop(now + 0.18);
    };

    /**
     * playBounceFlat(pitch?)
     * Simple single-pitch bounce sound, no position mapping.
     */
    window.playBounceFlat = function (pitch = 440) {
        getCtx();
        if (!_throttle('bounceFlat', 0.03)) return;
        const now = actx.currentTime;
        osc(pitch, 'sine', now, now + 0.13, 0.18, sfxGain);
    };

    /**
     * playPegHit()
     * Short wooden tok for galton board / plinko pegs.
     */
    window.playPegHit = function () {
        getCtx();
        if (!_throttle('peg', 0.025)) return;
        const freq = 280 + Math.random() * 180;
        const now = actx.currentTime;
        osc(freq, 'triangle', now, now + 0.09, 0.13, sfxGain);
    };

    /**
     * playDestroy()
     * Low thud + crack for brick/block destruction.
     */
    window.playDestroy = function () {
        getCtx();
        if (!_throttle('destroy', 0.06)) return;
        const now = actx.currentTime;
        // Pitch drop thud
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.frequency.setValueAtTime(130, now);
        o.frequency.exponentialRampToValueAtTime(30, now + 0.20);
        g.gain.setValueAtTime(0.45, now);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.22);
        o.connect(g); g.connect(sfxGain);
        o.start(now); o.stop(now + 0.25);
        // Noise crack layer
        noise('highpass', now, 0.12, 0.32, 3500, sfxGain);
    };

    /**
     * playColorChange()
     * Bright upward 3-note ding for ball color changes / level-ups.
     */
    window.playColorChange = function () {
        getCtx();
        if (!_throttle('colorChange', 0.15)) return;
        const now = actx.currentTime;
        [[0, 0], [0.06, 4], [0.12, 7]].forEach(([delay, semi]) => {
            const freq = 880 * Math.pow(2, semi / 12);
            osc(freq, 'sine', now + delay, now + delay + 0.28, 0.10, sfxGain);
        });
    };

    /**
     * playClack()
     * Wooden clack for dominoes / wooden objects.
     */
    window.playClack = function () {
        getCtx();
        if (!_throttle('clack', 0.04)) return;
        const freq = 180 + Math.random() * 120;
        const now = actx.currentTime;
        osc(freq, 'square', now, now + 0.06, 0.12, sfxGain);
        noise('lowpass', now, 0.05, 0.10, 600, sfxGain);
    };

    /**
     * playBassHit()
     * Deep heavy hit for wrecking ball, heavy impacts.
     */
    window.playBassHit = function () {
        getCtx();
        if (!_throttle('bassHit', 0.12)) return;
        const now = actx.currentTime;
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.frequency.setValueAtTime(90, now);
        o.frequency.exponentialRampToValueAtTime(20, now + 0.35);
        g.gain.setValueAtTime(0.70, now);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.40);
        o.connect(g); g.connect(sfxGain);
        o.start(now); o.stop(now + 0.45);
        noise('lowpass', now, 0.20, 0.45, 400, sfxGain);
    };

    /**
     * playLaunch()
     * Rising whoosh for catapult / cannon launches.
     */
    window.playLaunch = function () {
        getCtx();
        const now = actx.currentTime;
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.type = 'sawtooth';
        o.frequency.setValueAtTime(80, now);
        o.frequency.exponentialRampToValueAtTime(600, now + 0.30);
        g.gain.setValueAtTime(0.25, now);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.35);
        o.connect(g); g.connect(sfxGain);
        o.start(now); o.stop(now + 0.38);
        noise('highpass', now, 0.30, 0.20, 5000, sfxGain);
    };

    /**
     * playSplash()
     * Liquid bloop for fluid / water drops.
     */
    window.playSplash = function () {
        getCtx();
        if (!_throttle('splash', 0.05)) return;
        const now = actx.currentTime;
        const freq = 300 + Math.random() * 200;
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.type = 'sine';
        o.frequency.setValueAtTime(freq * 1.5, now);
        o.frequency.exponentialRampToValueAtTime(freq * 0.5, now + 0.18);
        g.gain.setValueAtTime(0.16, now);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.20);
        o.connect(g); g.connect(sfxGain);
        o.start(now); o.stop(now + 0.22);
    };

    /**
     * playFinish()
     * Triumphant ascending fanfare for race finish / completion.
     */
    window.playFinish = function () {
        getCtx();
        const now = actx.currentTime;
        // C major arpeggio going up
        [261.6, 329.6, 392, 523.3, 659.3].forEach((freq, i) => {
            const t = now + i * 0.10;
            osc(freq, 'sine', t, t + 0.40, 0.14, sfxGain);
            osc(freq * 2, 'sine', t, t + 0.35, 0.05, sfxGain); // octave shimmer
        });
    };

    /**
     * playChime(index)
     * Bead/chime mapped to chromatic scale (index 0–12).
     * Perfect for bead curtain, xylophone, piano sims.
     */
    window.playChime = function (index = 0) {
        getCtx();
        if (!_throttle('chime_' + index, 0.04)) return;
        const notes = SCALES.chromatic;
        const freq = notes[Math.abs(index) % notes.length];
        const now = actx.currentTime;
        // Bell-like: two sines with decay
        osc(freq, 'sine', now, now + 0.55, 0.15, sfxGain);
        osc(freq * 2, 'sine', now, now + 0.30, 0.05, sfxGain);
    };

    /**
     * playPop(size = 0.5)
     * Pop sound for ball split / bubble pop.
     * size: 0 = tiny high pop, 1 = large deep pop.
     */
    window.playPop = function (size = 0.5) {
        getCtx();
        if (!_throttle('pop', 0.03)) return;
        const freq = 800 - size * 500; // high for small, low for large
        const now = actx.currentTime;
        const o = actx.createOscillator();
        const g = actx.createGain();
        o.type = 'sine';
        o.frequency.setValueAtTime(freq * 1.6, now);
        o.frequency.exponentialRampToValueAtTime(freq * 0.4, now + 0.08);
        g.gain.setValueAtTime(0.20, now);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.10);
        o.connect(g); g.connect(sfxGain);
        o.start(now); o.stop(now + 0.12);
    };

    /**
     * playCollision(speed = 5)
     * General Matter.js collision handler.
     * Call from Events.on(engine, 'collisionStart').
     * speed = pair.collision.depth (auto-scales volume and pitch).
     */
    window.playCollision = function (speed = 5) {
        getCtx();
        if (!_throttle('collision', 0.03)) return;
        const clamped = Math.min(speed, 30);
        const vol = 0.04 + (clamped / 30) * 0.22;
        const pitch = 150 + clamped * 18;
        const now = actx.currentTime;
        osc(pitch, 'sine', now, now + 0.10, vol, sfxGain);
    };

    // ── Rumble (continuous, for avalanche, tornado etc.) ──────────
    let _rumbleNode = null;
    let _rumbleGain = null;

    window.playRumble = function (vol = 0.18) {
        getCtx();
        if (_rumbleNode) return; // already running
        const bufLen = actx.sampleRate * 2;
        const buf = actx.createBuffer(1, bufLen, actx.sampleRate);
        const data = buf.getChannelData(0);
        for (let i = 0; i < bufLen; i++) data[i] = Math.random() * 2 - 1;

        _rumbleNode = actx.createBufferSource();
        _rumbleNode.buffer = buf;
        _rumbleNode.loop = true;

        const flt = actx.createBiquadFilter();
        flt.type = 'lowpass';
        flt.frequency.value = 120;

        _rumbleGain = actx.createGain();
        _rumbleGain.gain.setValueAtTime(0, actx.currentTime);
        _rumbleGain.gain.linearRampToValueAtTime(vol, actx.currentTime + 0.6);

        _rumbleNode.connect(flt);
        flt.connect(_rumbleGain);
        _rumbleGain.connect(sfxGain);
        _rumbleNode.start();
        console.log('[SFX] rumble started');
    };

    window.stopRumble = function () {
        if (!_rumbleNode) return;
        if (_rumbleGain) {
            _rumbleGain.gain.linearRampToValueAtTime(0, actx.currentTime + 0.5);
        }
        setTimeout(() => {
            try { _rumbleNode.stop(); } catch (e) { }
            _rumbleNode = null;
            _rumbleGain = null;
        }, 600);
        console.log('[SFX] rumble stopped');
    };

    // ─────────────────────────────────────────────────────────────
    //  AMBIENT WASH (wind / water background texture)
    // ─────────────────────────────────────────────────────────────
    window.createAmbientWash = function (freq = 400) {
        getCtx();
        const bufSize = actx.sampleRate * 2;
        const buffer = actx.createBuffer(1, bufSize, actx.sampleRate);
        const data = buffer.getChannelData(0);
        for (let i = 0; i < bufSize; i++) data[i] = Math.random() * 2 - 1;

        const src = actx.createBufferSource();
        src.buffer = buffer;
        src.loop = true;

        const flt = actx.createBiquadFilter();
        flt.type = 'lowpass';
        flt.frequency.setValueAtTime(freq, actx.currentTime);

        const g = actx.createGain();
        g.gain.setValueAtTime(0, actx.currentTime);

        src.connect(flt);
        flt.connect(g);
        g.connect(sfxGain);

        return {
            start: (vol = 0.06) => {
                src.start();
                g.gain.linearRampToValueAtTime(vol, actx.currentTime + 2.0);
            },
            stop: () => {
                g.gain.linearRampToValueAtTime(0, actx.currentTime + 1.0);
                setTimeout(() => { try { src.stop(); } catch (e) { } }, 1200);
            },
            setFreq: (f) => { flt.frequency.value = f; }
        };
    };

    // ─────────────────────────────────────────────────────────────
    //  PHYSICS HELPERS
    // ─────────────────────────────────────────────────────────────

    /**
     * Prevent a ball from stopping dead.
     * Call every frame: enforceMinSpeed(ball, 5)
     * ball must have { vx, vy } properties.
     */
    window.enforceMinSpeed = function (ball, minSpeed = 5) {
        const spd = Math.sqrt(ball.vx * ball.vx + ball.vy * ball.vy);
        if (spd < minSpeed && spd > 0.001) {
            const s = minSpeed / spd;
            ball.vx *= s;
            ball.vy *= s;
        } else if (spd <= 0.001) {
            const a = Math.random() * Math.PI * 2;
            ball.vx = Math.cos(a) * minSpeed;
            ball.vy = Math.sin(a) * minSpeed;
        }
    };

    // ─────────────────────────────────────────────────────────────
    //  SIMULATION COMPLETION SIGNAL
    // ─────────────────────────────────────────────────────────────
    window.simCompleted = false;
    window.signalSimComplete = function (label) {
        if (window.simCompleted) return;
        window.simCompleted = true;
        playFinish(); // play fanfare when sim completes
        const toast = Object.assign(document.createElement('div'), {
            textContent: label || '✅ Simulation Complete',
        });
        Object.assign(toast.style, {
            position: 'fixed', bottom: '32px', left: '50%',
            transform: 'translateX(-50%)',
            background: 'rgba(255,255,255,0.9)',
            border: '2px solid #1A1A2E',
            color: '#1A1A2E',
            fontFamily: "'Courier New', monospace",
            fontSize: '14px', padding: '10px 24px',
            borderRadius: '4px', zIndex: '99999',
            letterSpacing: '0.08em',
            transition: 'opacity 0.6s ease',
            fontWeight: '700',
        });
        document.body.appendChild(toast);
        setTimeout(() => { toast.style.opacity = '0'; }, 3000);
        setTimeout(() => toast.remove(), 4000);
        console.log('[SimComplete]', label || 'done');
    };

    // ─────────────────────────────────────────────────────────────
    //  RECORDING STUDIO  (unchanged from v1.2 — full functionality)
    // ─────────────────────────────────────────────────────────────
    let isRecording = false;

    window.initRecordingStudio = function (canvas) {
        if (!canvas) return;

        const style = document.createElement('style');
        style.textContent = `
            #rec-ui {
                position: fixed; top: 20px; right: 20px; z-index: 9999;
                display: flex; flex-direction: column; gap: 10px;
                font-family: 'Courier New', monospace;
            }
            .rec-btn {
                background: rgba(255,255,255,0.9); border: 2px solid #1A1A2E;
                color: #1A1A2E; padding: 10px 16px; border-radius: 4px;
                cursor: pointer; font-size: 13px; font-weight: 700;
                transition: all 0.2s; display: flex; align-items: center;
                gap: 8px; user-select: none;
            }
            .rec-btn:hover { background: #1A1A2E; color: #fff; }
            .rec-btn.active { border-color: #D62828; color: #D62828; }
            .rec-btn.active:hover { background: #D62828; color: #fff; }
            body.rotated canvas {
                transform: rotate(90deg);
                max-width: 100vh; max-height: 100vw;
            }
            canvas { transition: transform 0.4s ease; }
            #fps-badge {
                position: fixed; bottom: 16px; right: 16px; z-index: 99997;
                background: rgba(255,255,255,0.9); border: 2px solid #1A1A2E;
                border-radius: 4px; padding: 6px 14px;
                font-family: 'Courier New', monospace;
                font-size: 14px; font-weight: 700; color: #1A1A2E;
                display: none; cursor: default; user-select: none;
            }
            #fps-badge.visible { display: block; }
            #rec-stats {
                position: fixed; bottom: 20px; left: 20px; z-index: 99998;
                background: rgba(255,255,255,0.95); border: 2px solid #D62828;
                border-radius: 4px; padding: 12px 18px;
                font-family: 'Courier New', monospace; font-size: 12px;
                color: #1A1A2E; display: none; min-width: 200px;
            }
            #rec-stats.visible { display: block; }
            #rec-stats .stat-row { display: flex; justify-content: space-between; padding: 2px 0; }
            #rec-stats .stat-label { color: #888; }
            #rec-stats .stat-value { color: #1A1A2E; font-weight: 700; }
            #rec-stats .rec-dot {
                display: inline-block; width: 8px; height: 8px;
                background: #D62828; border-radius: 50%; margin-right: 6px;
                animation: pd 1s ease infinite;
            }
            @keyframes pd { 0%,100%{opacity:1} 50%{opacity:0.3} }
            #rec-stats .rec-header {
                color: #D62828; font-weight: 700; font-size: 11px;
                letter-spacing: 0.1em; margin-bottom: 8px; text-transform: uppercase;
            }
        `;
        document.head.appendChild(style);

        const ui = document.createElement('div');
        ui.id = 'rec-ui';
        ui.innerHTML = `
            <button id="btn-rotate" class="rec-btn">🔄 Rotate 90°</button>
            <button id="btn-record" class="rec-btn">⏺ Start Rec</button>
        `;
        document.body.appendChild(ui);

        const statsEl = document.createElement('div');
        statsEl.id = 'rec-stats';
        statsEl.innerHTML = `
            <div class="rec-header"><span class="rec-dot"></span>RECORDING</div>
            <div class="stat-row"><span class="stat-label">⏱ Time</span><span class="stat-value" id="stat-time">00:00</span></div>
            <div class="stat-row"><span class="stat-label">🎥 Codec</span><span class="stat-value" id="stat-codec">—</span></div>
            <div class="stat-row"><span class="stat-label">📊 Size</span><span class="stat-value" id="stat-size">0 MB</span></div>
            <div class="stat-row"><span class="stat-label">🎞 FPS</span><span class="stat-value" id="stat-fps">—</span></div>
        `;
        document.body.appendChild(statsEl);

        const fpsBadge = document.createElement('div');
        fpsBadge.id = 'fps-badge';
        fpsBadge.innerHTML = `<span id="fps-num">—</span> FPS`;
        document.body.appendChild(fpsBadge);

        let globalFrameCount = 0, globalLastFpsTime = performance.now();
        let globalFps = 0, fpsLoopRunning = false;

        function fpsLoop() {
            globalFrameCount++;
            const now = performance.now();
            if (now - globalLastFpsTime >= 1000) {
                globalFps = Math.round(globalFrameCount * 1000 / (now - globalLastFpsTime));
                globalFrameCount = 0;
                globalLastFpsTime = now;
                const el = document.getElementById('fps-num');
                if (el) el.textContent = globalFps;
            }
            requestAnimationFrame(fpsLoop);
        }
        document.addEventListener('click', () => {
            if (!fpsLoopRunning) {
                fpsLoopRunning = true;
                fpsBadge.classList.add('visible');
                requestAnimationFrame(fpsLoop);
            }
        }, { once: true });

        let statsTimer = null, recStartTime = 0;
        const btnRotate = ui.querySelector('#btn-rotate');
        const btnRecord = ui.querySelector('#btn-record');

        btnRotate.onclick = () => document.body.classList.toggle('rotated');
        btnRecord.onclick = () => isRecording ? stopRecording() : startRecording();

        const urlParams = new URLSearchParams(window.location.search);
        const autoRecord = urlParams.get('record') === 'true';
        const duration = parseInt(urlParams.get('duration')) || 0;
        const forceRotate = urlParams.get('rotate') === 'true';
        if (forceRotate) document.body.classList.add('rotated');
        if (autoRecord) {
            setTimeout(() => {
                startAmbient();
                startRecording();
                if (duration > 0) setTimeout(() => stopRecording(), duration * 1000);
            }, 800);
        }

        const _WC_OK = typeof VideoEncoder !== 'undefined'
            && typeof AudioEncoder !== 'undefined'
            && typeof AudioData !== 'undefined'
            && typeof VideoFrame !== 'undefined';

        let _muxerReady = false, _muxerProm = null;
        function _loadMuxer() {
            if (_muxerReady) return Promise.resolve(true);
            if (_muxerProm) return _muxerProm;
            _muxerProm = new Promise(res => {
                const s = document.createElement('script');
                s.src = 'https://cdn.jsdelivr.net/npm/webm-muxer@4.0.3/build/webm-muxer.js';
                s.onload = () => { _muxerReady = true; res(true); };
                s.onerror = () => { console.warn('[Muxer] CDN unavailable'); res(false); };
                document.head.appendChild(s);
            });
            return _muxerProm;
        }

        const _PROC_SRC = `
class PCMCapture extends AudioWorkletProcessor {
    constructor(){super();this._n=0;}
    process(inputs){
        const i=inputs[0];if(!i||!i[0])return true;
        const c0=i[0];const c1=i[1]||i[0];
        const b0=c0.slice(0);const b1=c1.slice(0);
        const ts=this._n/sampleRate;this._n+=c0.length;
        this.port.postMessage({b0:b0.buffer,b1:b1.buffer,n:c0.length,ts},[b0.buffer,b1.buffer]);
        return true;
    }
}
registerProcessor('pcm-cap',PCMCapture);`;

        let _ve = null, _ae = null, _mx = null, _rafId = null, _awNode = null, _fi = 0;
        let _mr = null, _mrChunks = [];

        async function startRecording() {
            if (isRecording) return;
            if (_WC_OK) {
                const ok = await _loadMuxer();
                if (ok && typeof WebMMuxer !== 'undefined') { await _wcStart(); return; }
            }
            console.warn('[Recorder] WebCodecs unavailable — using MediaRecorder');
            _mrStart();
        }

        async function stopRecording() {
            if (!isRecording) return;
            if (_ve) await _wcStop(); else _mrStop();
        }

        function _uiRecStart(codec) {
            isRecording = true; recStartTime = Date.now();
            btnRecord.textContent = '⏹ Stop Rec';
            btnRecord.classList.add('active');
            statsEl.classList.add('visible');
            document.getElementById('stat-codec').textContent = codec;
            statsTimer = setInterval(() => {
                const e = Math.floor((Date.now() - recStartTime) / 1000);
                document.getElementById('stat-time').textContent =
                    String(Math.floor(e / 60)).padStart(2, '0') + ':' + String(e % 60).padStart(2, '0');
                document.getElementById('stat-fps').textContent = globalFps;
                document.getElementById('stat-size').textContent =
                    typeof _fi === 'number' ? _fi + ' frames' : _fi + ' MB';
            }, 500);
            startAmbient();
        }

        function _uiRecStop() {
            isRecording = false;
            if (statsTimer) { clearInterval(statsTimer); statsTimer = null; }
            btnRecord.textContent = '⏺ Start Rec';
            btnRecord.classList.remove('active');
            statsEl.classList.remove('visible');
        }

        function _triggerDownload(blob) {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            const name = window.location.pathname.split('/').pop().replace('.html', '');
            a.href = url; a.download = `${name}_${Date.now()}.webm`; a.click();
            window.recorded = true;
            console.log(`[Recorder] ✓ Saved ${(blob.size / 1e6).toFixed(2)} MB`);
        }

        async function _wcStart() {
            getCtx();
            const cW = canvas.width, cH = canvas.height, SR = actx.sampleRate;
            const { Muxer, ArrayBufferTarget } = WebMMuxer;
            _mx = new Muxer({
                target: new ArrayBufferTarget(),
                video: { codec: 'V_VP9', width: cW, height: cH, frameRate: 60 },
                audio: { codec: 'A_OPUS', numberOfChannels: 2, sampleRate: SR },
                firstTimestampBehavior: 'offset'
            });
            _ve = new VideoEncoder({
                output: (c, m) => _mx.addVideoChunk(c, m),
                error: (e) => console.error('[WC] VE:', e)
            });
            _ve.configure({
                codec: 'vp09.00.10.08', width: cW, height: cH,
                bitrate: 8_000_000, framerate: 60, latencyMode: 'realtime',
                hardwareAcceleration: 'prefer-hardware'
            });
            _ae = new AudioEncoder({
                output: (c, m) => _mx.addAudioChunk(c, m),
                error: (e) => console.error('[WC] AE:', e)
            });
            _ae.configure({ codec: 'opus', numberOfChannels: 2, sampleRate: SR, bitrate: 128_000 });
            try {
                const burl = URL.createObjectURL(new Blob([_PROC_SRC], { type: 'application/javascript' }));
                await actx.audioWorklet.addModule(burl);
                URL.revokeObjectURL(burl);
                _awNode = new AudioWorkletNode(actx, 'pcm-cap');
                masterGain.connect(_awNode);
                _awNode.port.onmessage = ({ data: d }) => {
                    if (!isRecording) return;
                    const buf = new Float32Array(d.n * 2);
                    buf.set(new Float32Array(d.b0), 0);
                    buf.set(new Float32Array(d.b1), d.n);
                    const ad = new AudioData({
                        format: 'f32-planar', sampleRate: SR,
                        numberOfFrames: d.n, numberOfChannels: 2,
                        timestamp: Math.round(d.ts * 1_000_000), data: buf
                    });
                    _ae.encode(ad); ad.close();
                };
            } catch (e) { console.warn('[WC] AudioWorklet:', e.message); }
            _fi = 0;
            const t0 = performance.now();
            const grab = () => {
                if (!isRecording) return;
                const ts = Math.round((performance.now() - t0) * 1000);
                const vf = new VideoFrame(canvas, { timestamp: ts, duration: Math.round(1_000_000 / 60) });
                _ve.encode(vf, { keyFrame: _fi % 120 === 0 }); vf.close(); _fi++;
                _rafId = requestAnimationFrame(grab);
            };
            _rafId = requestAnimationFrame(grab);
            _uiRecStart('VP9+Opus (WebCodecs)');
        }

        async function _wcStop() {
            _uiRecStop();
            if (_rafId) { cancelAnimationFrame(_rafId); _rafId = null; }
            if (_awNode) { try { masterGain.disconnect(_awNode); } catch (e) { } _awNode = null; }
            try { await _ve.flush(); await _ae.flush(); } catch (e) { console.error('[WC] flush:', e); }
            _mx.finalize();
            _triggerDownload(new Blob([_mx.target.buffer], { type: 'video/webm' }));
            _ve.close(); _ae.close(); _ve = null; _ae = null; _mx = null;
        }

        function _mrStart() {
            getCtx();
            _mrChunks = [];
            const cs = canvas.captureStream(60);
            const combined = new MediaStream([
                ...cs.getTracks(),
                ...(mediaDest ? mediaDest.stream.getTracks() : [])
            ]);
            const mime = ['video/webm; codecs=vp8,opus', 'video/webm; codecs=vp9,opus', 'video/webm']
                .find(m => MediaRecorder.isTypeSupported(m)) || '';
            _mr = new MediaRecorder(combined, { mimeType: mime, videoBitsPerSecond: 8_000_000 });
            _mr.ondataavailable = e => { if (e.data.size > 0) { _mrChunks.push(e.data); _fi = (_mrChunks.reduce((s, c) => s + c.size, 0) / 1e6).toFixed(1); } };
            _mr.onstop = () => _triggerDownload(new Blob(_mrChunks, { type: 'video/webm' }));
            _mr.start(100); _fi = '0.0';
            const codec = mime.includes('vp8') ? 'VP8+Opus' : mime.includes('vp9') ? 'VP9+Opus' : 'WebM';
            _uiRecStart(codec);
        }

        function _mrStop() { _uiRecStop(); _mr.stop(); _mr = null; }

        window.forceStopRecording = stopRecording;
    };

    // ─────────────────────────────────────────────────────────────
    //  AUTO-START — try immediately, fall back to first interaction
    // ─────────────────────────────────────────────────────────────
    function tryResume() {
        if (actx && actx.state === 'suspended') actx.resume();
        startAmbient();
        document.removeEventListener('pointerdown', tryResume);
        document.removeEventListener('keydown', tryResume);
    }
    startAmbient();
    document.addEventListener('pointerdown', tryResume, { once: true });
    document.addEventListener('keydown', tryResume, { once: true });

})();