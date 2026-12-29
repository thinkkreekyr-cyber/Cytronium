// every sound is synthesised, no audio files
export class Sound {
  constructor() { this.on = true; this.ok = false; }
  start() {
    if (this.ok) { this.c.resume(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.c = new C(); this.out = c.createGain(); this.out.gain.value = this.on ? .5 * (this.vol ?? 1) : 0; const k = c.createDynamicsCompressor(); this.out.connect(k); k.connect(c.destination);
    const b = this.nb = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const osc = (t, f) => { const o = c.createOscillator(); o.type = t; o.frequency.value = f; o.start(); return o; }, gain = v => { const g = c.createGain(); g.gain.value = v; return g; }, filt = (t, f, q = 1) => { const x = c.createBiquadFilter(); x.type = t; x.frequency.value = f; x.Q.value = q; return x; }, noise = () => { const n = c.createBufferSource(); n.buffer = b; n.loop = true; n.start(); return n; };
    const e = this.eng = { a: osc('sawtooth', 40), b: osc('square', 20), f: filt('lowpass', 300, 2), g: gain(0) }; const sub = gain(.5); e.a.connect(e.f); e.b.connect(sub); sub.connect(e.f); e.f.connect(e.g); e.g.connect(this.out);
    const w = this.wind = { n: noise(), f: filt('bandpass', 500, .6), g: gain(0) }; w.n.connect(w.f); w.f.connect(w.g); w.g.connect(this.out); const s = this.skid = { n: noise(), f: filt('bandpass', 1500, 5), g: gain(0) }; s.n.connect(s.f); s.f.connect(s.g); s.g.connect(this.out);
    const sc = this.scanS = { a: osc('sine', 700), g: gain(0) }; sc.a.connect(sc.g); sc.g.connect(this.out); this.ok = true;
  }
  mute(v) { this.on = v; this.level(this.vol ?? 1); }
  level(v) { this.vol = v; if (this.ok) this.out.gain.setTargetAtTime(this.on ? .5 * v : 0, this.c.currentTime, .05); }
  servo(s) { if (this.ok) { const f = (300 + Math.random() * 160) / s; this.tone(0, .16 + Math.random() * .1, f, f * (Math.random() < .5 ? 1.3 : .78), .014); } }
  hush() { if (this.ok) for (const k of ['eng', 'wind', 'skid', 'scanS']) this[k].g.gain.setTargetAtTime(0, this.c.currentTime, .08); }
  frame(kind, rpm, load, speed, slip, thrust, scan) {
    if (!this.ok) return; const jet = kind === 'jet' || kind === 'heavy', t = this.c.currentTime, S = (p, v, k = .06) => p.setTargetAtTime(v, t, k); const f = { car: 46 + rpm * 210, super: 58 + rpm * 285, heavy: 46 + thrust * 60, truck: 26 + rpm * 74, tank: 22 + rpm * 52, bike: 62 + rpm * 300, jet: 90 + thrust * 120 }[kind] || 40; S(this.eng.a.frequency, f); S(this.eng.b.frequency, f / 2); S(this.eng.f.frequency, jet ? 500 : 180 + rpm * 900 + load * 700); S(this.eng.g.gain, !kind ? 0 : jet ? .03 : .07 + load * .07);
    S(this.wind.g.gain, jet ? .05 + thrust * .30 + Math.min(.12, speed * .001) : Math.min(.13, speed * .0022)); S(this.wind.f.frequency, jet ? (kind === 'heavy' ? 190 : 300) + thrust * 900 + speed * 4 : 300 + speed * 12); S(this.skid.g.gain, slip > .15 ? slip * .16 : 0); S(this.scanS.g.gain, scan ? .05 : 0); if (scan) S(this.scanS.a.frequency, 500 + scan * 900 + Math.sin(t * 40) * 90, .02);
  }
  burst(when, dur, freq, q, vol, type = "bandpass", to) { if (!this.ok) return; const c = this.c, t = c.currentTime + when, n = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); n.buffer = this.nb; f.type = type; f.frequency.setValueAtTime(freq, t); if (to) f.frequency.exponentialRampToValueAtTime(to, t + dur); f.Q.value = q; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0008, t + dur); n.connect(f); f.connect(g); g.connect(this.out); n.start(t, Math.random()); n.stop(t + dur + .02); }
  tone(when, dur, f0, f1, vol, type = "sawtooth") { if (!this.ok) return; const c = this.c, t = c.currentTime + when, o = c.createOscillator(), g = c.createGain(), f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 2400; o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(vol, t + dur * .15); g.gain.exponentialRampToValueAtTime(.0008, t + dur); o.connect(f); f.connect(g); g.connect(this.out); o.start(t); o.stop(t + dur + .02); }
  clank(w, v = .3, p = 1) { this.burst(w, .16, 900 * p, 9, v * 1.3); this.burst(w, .30, 2300 * p, 24, v); this.tone(w, .22, 190 * p, 90 * p, v * .5, 'square'); }
  transform(up, size, dur = 1.4) { if (!this.ok) return; const p = 1.25 / size, st = dur * .092; for (let i = 0; i < 10; i++) { const w = .02 + i * st + Math.random() * .04; this.tone(w, .24, (up ? 180 + i * 46 : 620 - i * 44) * p, (up ? 300 + i * 62 : 420 - i * 36) * p, .055); this.clank(w + .15, .10 + Math.random() * .12, p * (.7 + Math.random() * .7)); } this.tone(0, dur * .8, 90 * p, 260 * p, .07); this.clank(dur * .93, .5, p * .55); this.burst(dur * .92, .5, 140, 1, .5, 'lowpass'); }
  shot() { if (this.ok) { this.tone(0, .20, 1500, 190, .16, 'square'); this.burst(0, .12, 2600, 1, .16, 'highpass'); } }
  cannon() { if (this.ok) { this.burst(0, .9, 160, .8, 1.1, 'lowpass', 40); this.burst(0, .22, 1800, .7, .5); this.tone(0, .5, 120, 34, .5, 'square'); this.clank(.45, .25, .6); } }
  boom(s) { if (this.ok) { this.burst(0, 1.4, 260, .7, 1.1 * Math.min(1.2, s), 'lowpass', 45); this.burst(.02, .5, 900, .6, .4); this.tone(0, .7, 80, 26, .5, 'sine'); } }
  crash(v) { if (this.ok && v > .03) { this.burst(0, .55, 240, .8, .7 * v, 'lowpass', 70); this.burst(.02, .28, 1300, 1.4, .30 * v); this.burst(.09, .3, 700, 2, .2 * v); } }
  hit() { if (this.ok) { this.burst(0, .3, 500, 1, .28, 'lowpass'); this.burst(0, .18, 3200, 6, .10); } }
  foot(s) { if (this.ok) { this.burst(0, .16, 130 / s, 1.2, .5 * s, 'lowpass'); this.burst(.01, .09, 1500 / s, 8, .06); } }
  thud(v) { if (this.ok) { this.burst(0, .4, 110, 1, Math.min(1, v), 'lowpass'); this.clank(.01, Math.min(.35, v * .3), .6); } }
  weapon(out) { if (this.ok) { this.tone(0, .22, out ? 260 : 520, out ? 640 : 240, .08); this.clank(.08, .14, 1.5); this.clank(.24, .2, 1.2); } }
  jump() { if (this.ok) { this.tone(0, .28, 120, 340, .10); this.burst(0, .3, 700, 1, .15); } }
  got() { if (this.ok) [0, .1, .2, .34].forEach((w, i) => this.tone(w, .4, [440, 554, 659, 880][i], [440, 554, 659, 880][i], .10, 'triangle')); }
}
