/**
 * sfx.js — Sound effects for Healthcare Quest
 * ============================================
 *
 * All sounds are synthesized in the browser with the Web Audio API.
 * No audio files, no downloads, works fully offline.
 *
 * ── HOW THE WEB AUDIO API WORKS ─────────────────────────────────────
 * Think of it like building a tiny synthesizer:
 *
 *   1. AudioContext      -> the "power supply". One per page.
 *   2. OscillatorNode    -> generates a raw tone at a frequency (Hz).
 *   3. GainNode          -> the "volume knob" — also used to fade sounds out.
 *   4. Connect them:     osc -> gain -> ctx.destination (the speakers)
 *
 * To play a note:
 *   const osc = ctx.createOscillator();
 *   const gain = ctx.createGain();
 *   osc.frequency.value = 440;          // A4 note
 *   osc.connect(gain).connect(ctx.destination);
 *   osc.start();
 *   osc.stop(ctx.currentTime + 0.2);    // stop after 200ms
 *
 * A "sound effect" is just 1–3 short notes played in sequence.
 * ───────────────────────────────────────────────────────────────────
 */

const SFX = (function () {
  let ctx = null;          // lazy-created AudioContext
  let muted = false;       // toggled by the navbar button

  // Load mute preference saved from a previous visit
  try {
    muted = localStorage.getItem('hq_muted') === '1';
  } catch (e) { /* private browsing etc. — ignore */ }

  /**
   * Browsers block audio until the user interacts with the page
   * (autoplay policy). So we create/resume the AudioContext only
   * inside an event handler — on the first user click anywhere.
   */
  function ensureCtx() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      ctx = new AC();
    }
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }

  /**
   * Play a single note.
   *   freq     - frequency in Hz (e.g. 440 = A4, 523 = C5)
   *   startAt  - seconds from now when the note begins
   *   duration - how long the note lasts (seconds)
   *   type     - oscillator waveform: 'sine' | 'square' | 'triangle' | 'sawtooth'
   *   vol      - peak volume 0–1
   */
  function note(freq, startAt, duration, type, vol) {
    const c = ensureCtx();
    const osc = c.createOscillator();
    const gain = c.createGain();
    const t0 = c.currentTime + startAt;

    osc.type = type;
    osc.frequency.value = freq;

    // Volume envelope: quick attack, gentle decay -> sounds like a "blip",
    // not a harsh on/off buzz.
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(vol, t0 + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);

    osc.connect(gain).connect(c.destination);
    osc.start(t0);
    osc.stop(t0 + duration + 0.05);
  }

  // ── Public sound effects ─────────────────────────────────────────

  /** Short click — used on option select / button taps. */
  function click() {
    if (muted) return;
    note(600, 0, 0.07, 'square', 0.05);
  }

  /** Rising two-note chime — correct answer. */
  function correct() {
    if (muted) return;
    note(523, 0,    0.12, 'sine', 0.15);   // C5
    note(784, 0.12, 0.22, 'sine', 0.15);   // G5 (rising = "success")
  }

  /** Descending low buzz — wrong answer. */
  function wrong() {
    if (muted) return;
    note(220, 0,    0.15, 'sawtooth', 0.08);  // A3
    note(165, 0.14, 0.25, 'sawtooth', 0.08);  // E3 (falling = "miss")
  }

  /** Cheerful little arpeggio — badge earned. */
  function badge() {
    if (muted) return;
    [523, 659, 784, 1047].forEach(function (f, i) {  // C5 E5 G5 C6
      note(f, i * 0.09, 0.18, 'triangle', 0.12);
    });
  }

  /** Fanfare — module complete. */
  function fanfare() {
    if (muted) return;
    [392, 523, 659, 784, 1047].forEach(function (f, i) {  // G4 C5 E5 G5 C6
      note(f, i * 0.11, 0.25, 'triangle', 0.14);
    });
  }

  /** Toggle mute on/off. Returns the new state. */
  function toggleMute() {
    muted = !muted;
    try { localStorage.setItem('hq_muted', muted ? '1' : '0'); } catch (e) {}
    return muted;
  }

  function isMuted() { return muted; }

  return { click: click, correct: correct, wrong: wrong,
           badge: badge, fanfare: fanfare,
           toggleMute: toggleMute, isMuted: isMuted };
})();
