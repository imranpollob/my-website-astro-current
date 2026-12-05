// Generated background music for Shorts (Web Audio, no audio files).
//
// A song (see music-styles.ts) is a set of tracks. Each track plays one instrument from a pattern
// string on a step grid, with optional chords, effects and arrangement. Everything is synthesized
// here: FM keys and bells, physically modelled plucked strings, analog-style synths, and drums.
//
// `FocusBeat` is the live player used by the Shorts player and the music lab.
// `renderSong` renders a song offline (for loudness checks), and `validateSongs` parses every song.
import { SONGS, songById, type Fx, type InstSpec, type Song, type TrackSpec } from "./music-styles"

const FULL = 0.55 // normal music volume
const DUCKED = 0.14 // volume while narration speaks

/* =========================================================================================
   Notes, chords and patterns
   ========================================================================================= */

const LETTER: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }

/** "A4" -> 69 (MIDI). Sharps (#) and flats (b) allowed. */
export function noteMidi(name: string): number | null {
  const m = /^([A-G])(#|b)?(\d)$/.exec(name)
  if (!m) return null
  return (Number(m[3]) + 1) * 12 + LETTER[m[1]] + (m[2] === "#" ? 1 : m[2] === "b" ? -1 : 0)
}
const mtof = (m: number) => 440 * 2 ** ((m - 69) / 12)

const QUALITY: Record<string, number[]> = {
  "": [0, 4, 7], maj: [0, 4, 7], M: [0, 4, 7], m: [0, 3, 7], min: [0, 3, 7], "5": [0, 7],
  "6": [0, 4, 7, 9], m6: [0, 3, 7, 9], "6/9": [0, 4, 7, 9, 14],
  "7": [0, 4, 7, 10], maj7: [0, 4, 7, 11], M7: [0, 4, 7, 11], m7: [0, 3, 7, 10], mmaj7: [0, 3, 7, 11], mM7: [0, 3, 7, 11],
  "9": [0, 4, 7, 10, 14], maj9: [0, 4, 7, 11, 14], m9: [0, 3, 7, 10, 14], add9: [0, 4, 7, 14], madd9: [0, 3, 7, 14],
  "11": [0, 4, 7, 10, 14, 17], m11: [0, 3, 7, 10, 14, 17], "13": [0, 4, 7, 10, 14, 21],
  sus2: [0, 2, 7], sus4: [0, 5, 7], sus: [0, 5, 7], "7sus4": [0, 5, 7, 10], "7sus2": [0, 2, 7, 10],
  dim: [0, 3, 6], dim7: [0, 3, 6, 9], m7b5: [0, 3, 6, 10], aug: [0, 4, 8], "+": [0, 4, 8],
  "7b9": [0, 4, 7, 10, 13], "7#9": [0, 4, 7, 10, 15], "maj7#11": [0, 4, 7, 11, 18], "7b5": [0, 4, 6, 10],
}

type ChordInfo = { root: number; iv: number[]; bass: number } // root and bass are pitch classes 0..11
const pitchClass = (letter: string, acc?: string) => (LETTER[letter] + (acc === "#" ? 1 : acc === "b" ? -1 : 0) + 12) % 12

export function parseChord(sym: string): ChordInfo {
  let main = sym
  let slash: string | undefined
  if (!sym.endsWith("6/9") && sym.includes("/")) [main, slash] = sym.split("/")
  const m = /^([A-G])(#|b)?(.*)$/.exec(main)
  if (!m) throw new Error(`Unknown chord "${sym}"`)
  const iv = QUALITY[m[3]]
  if (!iv) throw new Error(`Unknown chord quality "${m[3]}" in "${sym}"`)
  const root = pitchClass(m[1], m[2])
  let bass = root
  if (slash) {
    const b = /^([A-G])(#|b)?$/.exec(slash)
    if (!b) throw new Error(`Bad slash bass in "${sym}"`)
    bass = pitchClass(b[1], b[2])
  }
  return { root, iv, bass }
}

type Ev =
  | { k: "notes"; m: number[] }
  | { k: "deg"; i: number }
  | { k: "root"; up: number }
  | { k: "chord" }
  | { k: "hit"; open: boolean; m?: number }
type Step = { ev: Ev; len: number; vel: number }

/**
 * One token per grid step. `.` rest, `-` tie, notes (`A4`, `Bb3`), absolute chords (`A3+C4+E4`),
 * chord-relative tones (`0`..`99`, `r`, `R`, `c`), drum hits (`x` `X` `g` `o` `O`).
 * Suffixes: `!` accent, `?` soft, `@0.5` exact velocity. `|` is a visual bar line.
 */
export function parsePattern(p: string, drum: boolean): (Step | null)[] {
  const out: (Step | null)[] = []
  let last: Step | null = null
  for (const raw of p.trim().split(/\s+/)) {
    if (!raw || raw === "|") continue
    if (raw === ".") {
      out.push(null)
      last = null
      continue
    }
    if (raw === "-") {
      if (last) last.len++
      out.push(null)
      continue
    }
    let tok = raw
    let vel: number | null = null
    const at = /^(.*)@([\d.]+)$/.exec(tok)
    if (at) {
      tok = at[1]
      vel = Number(at[2])
    } else if (tok.endsWith("!")) {
      tok = tok.slice(0, -1)
      vel = 1
    } else if (tok.endsWith("?")) {
      tok = tok.slice(0, -1)
      vel = 0.45
    }
    let ev: Ev
    let base = 0.8
    if (drum && /^[xXgoO]$/.test(tok)) {
      ev = { k: "hit", open: tok === "o" || tok === "O" }
      base = tok === "X" || tok === "O" ? 1 : tok === "g" ? 0.35 : 0.8
    } else if (tok.includes("+")) {
      const ms = tok.split("+").map(noteMidi)
      if (ms.some(m => m === null)) throw new Error(`Bad chord token "${raw}"`)
      ev = drum ? { k: "hit", open: false, m: ms[0]! } : { k: "notes", m: ms as number[] }
    } else if (noteMidi(tok) !== null) {
      const m = noteMidi(tok)!
      ev = drum ? { k: "hit", open: false, m } : { k: "notes", m: [m] }
    } else if (!drum && /^\d{1,2}$/.test(tok)) ev = { k: "deg", i: Number(tok) }
    else if (!drum && tok === "r") ev = { k: "root", up: 0 }
    else if (!drum && tok === "R") ev = { k: "root", up: 12 }
    else if (!drum && tok === "c") ev = { k: "chord" }
    else throw new Error(`Bad token "${raw}"`)
    const step: Step = { ev, len: 1, vel: vel ?? base }
    out.push(step)
    last = step
  }
  if (!out.length) throw new Error("Empty pattern")
  return out
}

/* =========================================================================================
   Instruments
   ========================================================================================= */

type Params = Record<string, string | number | boolean | undefined>
type TrackState = { lastF: number; lastStepEnd: number; lastLen: number }
type Voice = {
  r: Renderer
  t: number // start time
  f: number // frequency in Hz (0 = instrument default, for drums)
  dur: number // note length in seconds
  vel: number // 0..1
  peak: number // level * velocity
  out: AudioNode
  open: boolean // drum variant (open hat etc.)
  glide: boolean // tied into this note: slide from the previous pitch
  prevF: number
  p: Params
}
type Inst = { level: number; drum?: boolean; kick?: boolean; play: (v: Voice) => void }

const num = (v: unknown, d: number) => (typeof v === "number" ? v : d)
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v))

/** Slide an oscillator from the previous note when tied into it. */
function slide(o: OscillatorNode, v: Voice, time = 0.06) {
  if (!v.glide || !v.prevF) return
  o.frequency.setValueAtTime(v.prevF, v.t)
  o.frequency.exponentialRampToValueAtTime(v.f, v.t + time)
}

const INST: Record<string, Inst> = {
  /* ---- Legacy voices (exactly as the first engine, for the owner's six picks) ---- */
  synth: {
    level: 1,
    play: ({ r, t, f, dur, peak, out, p }) => {
      const a = num(p.attack, 0.005)
      const cutoff = num(p.cutoff, 0)
      const wave = (p.wave as OscillatorType) ?? "sine"
      const tone = (freq: number, pk: number, d: number) => {
        const g = r.amp(out, t, pk, a, d)
        const dest = cutoff ? r.filter("lowpass", cutoff, 4, g) : g
        r.osc(wave, freq, t, t + a + d + 0.05).connect(dest)
      }
      tone(f, peak, dur)
      if (p.detune) tone(f * num(p.detune, 1), peak * 0.67, dur)
      if (p.harmonic) {
        const d = dur * 0.3
        const g = r.amp(out, t, peak * num(p.harmonic, 0), a, d)
        r.osc("sine", f * 4, t, t + a + d + 0.05).connect(g)
      }
    },
  },
  legacyKick: {
    level: 1,
    drum: true,
    kick: true,
    play: ({ r, t, peak, out, p }) => {
      const decay = num(p.decay, 0.38)
      const o = r.osc("sine", num(p.from, 150), t, t + decay + 0.07)
      o.frequency.setValueAtTime(num(p.from, 150), t)
      o.frequency.exponentialRampToValueAtTime(num(p.to, 42), t + 0.18)
      o.connect(r.amp(out, t, peak, 0.003, decay))
    },
  },
  legacyClap: { level: 1, drum: true, play: ({ r, t, peak, out }) => r.hit(out, t, "bandpass", 1800, peak, 0.18) },
  legacyRim: { level: 1, drum: true, play: ({ r, t, peak, out }) => r.hit(out, t, "bandpass", 3200, peak, 0.04) },
  legacySnare: {
    level: 1,
    drum: true,
    play: ({ r, t, peak, out }) => {
      r.hit(out, t, "highpass", 1500, peak, 0.2)
      r.osc("triangle", 190, t, t + 0.005 + 0.1 + 0.05).connect(r.amp(out, t, peak * 0.5, 0.005, 0.1))
    },
  },
  legacyHat: {
    level: 1,
    drum: true,
    play: ({ r, t, peak, out, open, p }) =>
      r.hit(out, t, "highpass", open ? 6500 : num(p.freq, 7500), peak, open ? 0.16 : num(p.decay, 0.05)),
  },

  /* ---- Keys, mallets and bells ---- */
  epiano: {
    level: 0.06,
    play: ({ r, t, f, dur, vel, peak, out }) => {
      const g = r.hold(out, t, peak, 0.004, dur, 0.45, 0.4, 1.1)
      const end = t + Math.max(dur, 1.1) + 0.45
      const car = r.osc("sine", f, t, end)
      const mod = r.osc("sine", f, t, end)
      const mg = r.ac.createGain()
      mg.gain.setValueAtTime(f * (1 + 2.4 * vel), t)
      mg.gain.exponentialRampToValueAtTime(f * 0.25, t + 0.7)
      mod.connect(mg)
      mg.connect(car.frequency)
      car.connect(g)
      // Tine: a quick metallic partial at the attack.
      r.osc("sine", f * 7.1, t, t + 0.3).connect(r.amp(out, t, peak * 0.12 * vel, 0.002, 0.18))
      r.osc("sine", f * 1.003, t, end).connect(r.hold(out, t, peak * 0.35, 0.004, dur, 0.4, 0.4, 1.1))
    },
  },
  bell: {
    level: 0.09,
    play: ({ r, t, f, vel, peak, out, p }) => {
      const d = num(p.decay, 3.4)
      const car = r.osc("sine", f, t, t + d + 0.1)
      const mod = r.osc("sine", f * 3.5, t, t + d + 0.1)
      const mg = r.ac.createGain()
      mg.gain.setValueAtTime(f * 3.5 * (0.8 + 1.6 * vel), t)
      mg.gain.exponentialRampToValueAtTime(f * 0.2, t + d * 0.8)
      mod.connect(mg)
      mg.connect(car.frequency)
      car.connect(r.amp(out, t, peak, 0.002, d))
      r.osc("sine", f * 2.76, t, t + 1.3).connect(r.amp(out, t, peak * 0.25, 0.002, 1.2))
    },
  },
  vibes: {
    level: 0.17,
    play: ({ r, t, f, dur, peak, out }) => {
      const d = clamp(dur + 1, 1.4, 3.2)
      const trem = r.ac.createGain()
      trem.connect(r.amp(out, t, peak, 0.003, d))
      trem.gain.value = 0.72
      r.lfo(trem.gain, 4.8, 0.28, t, t + d + 0.1)
      r.osc("sine", f, t, t + d + 0.1).connect(trem)
      r.osc("sine", f * 4, t, t + 0.35).connect(r.amp(out, t, peak * 0.22, 0.002, 0.25))
    },
  },
  marimba: {
    level: 0.24,
    play: ({ r, t, f, peak, out }) => {
      const d = clamp(0.75 - f / 2500, 0.22, 0.7)
      r.osc("sine", f, t, t + d + 0.05).connect(r.amp(out, t, peak, 0.002, d))
      r.osc("sine", f * 4, t, t + 0.1).connect(r.amp(out, t, peak * 0.3, 0.002, 0.06))
      r.osc("sine", f * 9.9, t, t + 0.04).connect(r.amp(out, t, peak * 0.07, 0.001, 0.02))
    },
  },
  gamelan: {
    level: 0.056,
    play: ({ r, t, f, peak, out, p }) => {
      const d = num(p.decay, 3.6)
      ;[
        [1, 1, 1],
        [2.76, 0.45, 0.6],
        [5.4, 0.2, 0.35],
      ].forEach(([ratio, gain, life], i) => {
        const g = r.amp(out, t, peak * gain, 0.003, d * life)
        r.osc("sine", f * ratio, t, t + d * life + 0.1).connect(g)
        r.osc("sine", f * ratio + 1.3 + i * 0.6, t, t + d * life + 0.1).connect(g) // beating twin: the shimmer
      })
    },
  },
  musicbox: {
    level: 0.105,
    play: ({ r, t, f, peak, out }) => {
      r.osc("sine", f, t, t + 1.5).connect(r.amp(out, t, peak, 0.001, 1.4))
      r.osc("sine", f * 1.002, t, t + 1.5).connect(r.amp(out, t, peak * 0.4, 0.001, 1.4))
      r.osc("sine", f * 3, t, t + 0.6).connect(r.amp(out, t, peak * 0.25, 0.001, 0.5))
      r.osc("sine", f * 6.1, t, t + 0.2).connect(r.amp(out, t, peak * 0.1, 0.001, 0.15))
    },
  },
  kalimba: {
    level: 0.157,
    play: ({ r, t, f, peak, out }) => {
      r.osc("sine", f, t, t + 1.4).connect(r.amp(out, t, peak, 0.002, 1.3))
      r.osc("sine", f * 5.9, t, t + 0.08).connect(r.amp(out, t, peak * 0.3, 0.001, 0.05))
      r.osc("sine", f * 0.5, t, t + 0.05).connect(r.amp(out, t, peak * 0.35, 0.001, 0.03))
    },
  },
  steeldrum: {
    level: 0.175,
    play: ({ r, t, f, peak, out }) => {
      const g = r.amp(out, t, peak, 0.004, 1.1)
      const lp = r.filter("lowpass", 1200, 1, g)
      lp.frequency.setValueAtTime(5000, t)
      lp.frequency.exponentialRampToValueAtTime(1200, t + 0.12)
      r.osc("triangle", f, t, t + 1.2).connect(lp)
      r.osc("sine", f * 2, t, t + 0.8).connect(r.amp(out, t, peak * 0.5, 0.004, 0.7))
      r.osc("sine", f * 3.02, t, t + 0.5).connect(r.amp(out, t, peak * 0.22, 0.004, 0.4))
    },
  },
  bowl: {
    level: 0.028,
    play: ({ r, t, f, peak, out, p }) => {
      const d = num(p.decay, 8)
      const a = num(p.attack, 0.06)
      ;[
        [1, 1, 1, 0.6],
        [2.71, 0.55, 0.7, 1.1],
        [5.15, 0.32, 0.5, 1.7],
        [8.4, 0.16, 0.35, 2.3],
      ].forEach(([ratio, gain, life, beat]) => {
        const g = r.amp(out, t, peak * gain, a, d * life)
        r.osc("sine", f * ratio, t, t + a + d * life + 0.1).connect(g)
        r.osc("sine", f * ratio + beat, t, t + a + d * life + 0.1).connect(g)
      })
    },
  },

  /* ---- Plucked strings (Karplus-Strong physical model) ---- */
  guitar: {
    level: 0.27,
    play: ({ r, t, f, dur, peak, out }) => r.pluck(out, t, f, dur, peak, { bright: 0.55, decay: 0.9965, seconds: 3, cutoff: 3800, mute: 0.12 }),
  },
  harp: {
    level: 0.2,
    play: ({ r, t, f, dur, peak, out }) => r.pluck(out, t, f, Math.max(dur, 2.5), peak, { bright: 0.9, decay: 0.9985, seconds: 4, cutoff: 6000, mute: 0.5 }),
  },
  koto: {
    level: 0.25,
    play: ({ r, t, f, dur, peak, out }) => r.pluck(out, t, f, dur + 0.3, peak, { bright: 0.8, decay: 0.997, seconds: 3, cutoff: 5000, mute: 0.2, scoop: -70 }),
  },

  /* ---- Bass ---- */
  bass: {
    level: 0.107,
    play: v => {
      const { r, t, f, dur, peak, out, p } = v
      const base = num(p.cutoff, 320)
      const g = r.hold(out, t, peak, 0.005, dur, 0.8, 0.08)
      const lp = r.filter("lowpass", base, 2, g)
      lp.frequency.setValueAtTime(base + 900, t)
      lp.frequency.exponentialRampToValueAtTime(base, t + 0.15)
      const o = r.osc((p.wave as OscillatorType) ?? "sawtooth", f, t, t + dur + 0.1)
      slide(o, v)
      o.connect(lp)
      const s = r.osc("sine", f, t, t + dur + 0.1)
      slide(s, v)
      s.connect(g)
    },
  },
  sub: {
    level: 0.137,
    play: v => {
      const o = v.r.osc("sine", v.f, v.t, v.t + v.dur + 0.15)
      slide(o, v)
      o.connect(v.r.hold(v.out, v.t, v.peak, 0.01, v.dur, 1, 0.1))
    },
  },
  "808": {
    level: 0.115,
    play: v => {
      const { r, t, f, dur, peak, out } = v
      const g = r.hold(out, t, peak, 0.003, dur, 0.85, 0.3, 0.4)
      const o = r.osc("sine", f, t, t + Math.max(dur, 0.4) + 0.35)
      if (v.glide && v.prevF) slide(o, v, 0.08)
      else {
        o.frequency.setValueAtTime(f * 2.2, t)
        o.frequency.exponentialRampToValueAtTime(f, t + 0.05)
      }
      o.connect(r.drive(2.5, g))
    },
  },
  acid: {
    level: 0.13,
    play: v => {
      const { r, t, f, dur, vel, peak, out, p } = v
      const g = r.hold(out, t, peak, 0.003, dur, 0.85, 0.05, 0.1)
      const lp = r.filter("lowpass", 300, num(p.q, 14), g)
      lp.frequency.setValueAtTime(300 + 1800 + 2200 * vel, t)
      lp.frequency.exponentialRampToValueAtTime(300, t + 0.12 + 0.12 * vel)
      const o = r.osc((p.wave as OscillatorType) ?? "sawtooth", f, t, t + dur + 0.1)
      slide(o, v)
      o.connect(lp)
    },
  },

  /* ---- Synths ---- */
  pluck: {
    level: 0.14,
    play: ({ r, t, f, dur, vel, peak, out }) => {
      const g = r.amp(out, t, peak, 0.003, clamp(dur, 0.15, 0.5))
      const lp = r.filter("lowpass", 500, 3, g)
      lp.frequency.setValueAtTime(500 + 4500 * vel, t)
      lp.frequency.exponentialRampToValueAtTime(500, t + 0.2)
      r.osc("sawtooth", f, t, t + 0.6).connect(lp)
      r.osc("square", f, t, t + 0.6, 6).connect(lp)
    },
  },
  lead: {
    level: 0.056,
    play: v => {
      const { r, t, f, dur, peak, out } = v
      const g = r.hold(out, t, peak, 0.02, dur, 0.8, 0.15)
      const lp = r.filter("lowpass", 2600, 1, g)
      const a = r.osc("sawtooth", f, t, t + dur + 0.2)
      const b = r.osc("square", f, t, t + dur + 0.2, 7)
      slide(a, v)
      slide(b, v)
      a.connect(lp)
      b.connect(lp)
      r.vibrato([a.detune, b.detune], 5.5, 12, t, t + dur + 0.2, 0.25)
    },
  },
  supersaw: {
    level: 0.015,
    play: ({ r, t, f, dur, peak, out }) => {
      const lp = r.filter("lowpass", 5000, 0.5, r.hold(out, t, peak, 0.02, dur, 0.8, 0.3))
      for (const d of [-18, -11, -5, 0, 5, 11, 18]) r.osc("sawtooth", f, t, t + dur + 0.35, d).connect(lp)
    },
  },
  chip: {
    level: 0.107,
    play: v => {
      const o = v.r.osc(v.r.pulse(num(v.p.duty, 0.25)), v.f, v.t, v.t + v.dur + 0.05)
      slide(o, v, 0.03)
      o.connect(v.r.hold(v.out, v.t, v.peak, 0.002, v.dur, 0.75, 0.02, 0.05))
    },
  },
  organ: {
    level: 0.035,
    play: ({ r, t, f, dur, peak, out }) => {
      const trem = r.ac.createGain()
      trem.gain.value = 0.85
      trem.connect(r.hold(out, t, peak, 0.02, dur, 1, 0.12))
      r.lfo(trem.gain, 6.2, 0.13, t, t + dur + 0.2)
      r.osc(r.organWave(), f, t, t + dur + 0.2).connect(trem)
    },
  },
  strings: {
    level: 0.02,
    play: ({ r, t, f, dur, peak, out, p }) => {
      const lp = r.filter("lowpass", 2400, 0.7, r.hold(out, t, peak, num(p.attack, 0.45), dur, 1, 0.9, 0.2))
      const oscs = [-9, 0, 9].map(d => r.osc("sawtooth", f, t, t + dur + 1, d))
      oscs.forEach(o => o.connect(lp))
      r.vibrato(oscs.map(o => o.detune), 5.2, 6, t, t + dur + 1, 0.3)
    },
  },
  brass: {
    level: 0.025,
    play: ({ r, t, f, dur, vel, peak, out }) => {
      const lp = r.filter("lowpass", 250, 1.5, r.hold(out, t, peak, 0.07, dur, 0.9, 0.25))
      lp.frequency.setValueAtTime(250, t)
      lp.frequency.linearRampToValueAtTime(250 + 2600 * vel, t + 0.18)
      lp.frequency.linearRampToValueAtTime(1400, t + 0.5)
      for (const d of [-5, 5]) {
        const o = r.osc("sawtooth", f, t, t + dur + 0.3, d)
        o.detune.setValueAtTime(d - 35, t)
        o.detune.linearRampToValueAtTime(d, t + 0.1)
        o.connect(lp)
      }
    },
  },
  choir: {
    level: 0.0146,
    play: ({ r, t, f, dur, peak, out, p }) => {
      const g = r.hold(out, t, peak, 0.7, dur, 1, 1.1, 0.3)
      const formants = p.vowel === "oo" ? [[350, 1], [600, 0.5], [2400, 0.15]] : [[800, 1], [1150, 0.6], [2900, 0.25]]
      const mix = r.ac.createGain()
      for (const [fq, gain] of formants) {
        const bp = r.filter("bandpass", fq, 6, g)
        const fg = r.ac.createGain()
        fg.gain.value = gain * 4
        fg.connect(bp)
        mix.connect(fg)
      }
      const oscs = [-11, 0, 11].map(d => r.osc("sawtooth", f, t, t + dur + 1.2, d))
      oscs.forEach(o => o.connect(mix))
      r.vibrato(oscs.map(o => o.detune), 5, 9, t, t + dur + 1.2, 0.4)
    },
  },
  pad: {
    level: 0.02,
    play: ({ r, t, f, dur, peak, out, p }) => {
      const lp = r.filter("lowpass", 1300, 0.8, r.hold(out, t, peak, num(p.attack, 1.1), dur, 1, 1.6, 0.3))
      r.lfo(lp.frequency, 0.15, 400, t, t + dur + 1.7)
      r.osc("sawtooth", f, t, t + dur + 1.7, -14).connect(lp)
      r.osc("sawtooth", f, t, t + dur + 1.7, 14).connect(lp)
      r.osc("triangle", f, t, t + dur + 1.7).connect(lp)
    },
  },
  glass: {
    level: 0.019,
    play: ({ r, t, f, dur, peak, out }) => {
      const g = r.hold(out, t, peak, 0.35, dur, 0.85, 1.5, 0.4)
      const end = t + dur + 1.6
      for (const ratio of [1, 1.003]) {
        const car = r.osc("sine", f * ratio, t, end)
        const mod = r.osc("sine", f * ratio * 3, t, end)
        const mg = r.ac.createGain()
        mg.gain.setValueAtTime(f * 3 * 1.2, t)
        mg.gain.exponentialRampToValueAtTime(f * 3 * 0.5, t + 2)
        mod.connect(mg)
        mg.connect(car.frequency)
        car.connect(g)
      }
    },
  },
  drone: {
    level: 0.02,
    play: ({ r, t, f, dur, peak, out }) => {
      const lp = r.filter("lowpass", 350, 3, r.hold(out, t, peak, 2.5, dur, 1, 3, 0.5))
      r.lfo(lp.frequency, 0.06, 300, t, t + dur + 3.1)
      r.osc("sawtooth", f, t, t + dur + 3.1).connect(lp)
      r.osc("sawtooth", f * 2.003, t, t + dur + 3.1).connect(lp)
      r.osc("sine", f / 2, t, t + dur + 3.1).connect(lp)
    },
  },

  /* ---- Winds ---- */
  flute: {
    level: 0.072,
    play: v => {
      const { r, t, f, dur, peak, out } = v
      const g = r.hold(out, t, peak, 0.09, dur, 0.85, 0.18)
      const a = r.osc("sine", f, t, t + dur + 0.25)
      slide(a, v, 0.08)
      a.connect(g)
      r.osc("sine", f * 2, t, t + dur + 0.25).connect(r.hold(out, t, peak * 0.12, 0.09, dur, 0.85, 0.18))
      r.breath(t, dur, peak * 0.12, 2000 + f, 1.2, out, 0.09)
      r.vibrato([a.detune], 5, 9, t, t + dur + 0.25, 0.3)
    },
  },
  shakuhachi: {
    level: 0.071,
    play: v => {
      const { r, t, f, dur, peak, out } = v
      const g = r.hold(out, t, peak, 0.14, dur, 0.85, 0.3)
      const a = r.osc("sine", f, t, t + dur + 0.35)
      a.detune.setValueAtTime(-90, t)
      a.detune.linearRampToValueAtTime(0, t + 0.18)
      a.connect(g)
      r.osc("sine", f * 2, t, t + dur + 0.35).connect(r.hold(out, t, peak * 0.25, 0.14, dur, 0.85, 0.3))
      r.osc("sine", f * 3, t, t + dur + 0.35).connect(r.hold(out, t, peak * 0.06, 0.14, dur, 0.85, 0.3))
      r.breath(t, dur, peak * 0.3, f * 2, 1.5, out, 0.14)
      r.vibrato([a.detune], 4.3, 16, t, t + dur + 0.35, 0.45)
    },
  },
  whistle: {
    level: 0.063,
    play: v => {
      const a = v.r.osc("sine", v.f, v.t, v.t + v.dur + 0.15)
      slide(a, v, 0.08)
      a.connect(v.r.hold(v.out, v.t, v.peak, 0.04, v.dur, 0.9, 0.1))
      v.r.vibrato([a.detune], 6.2, 14, v.t, v.t + v.dur + 0.15, 0.15)
    },
  },
  sweep: {
    level: 0.48,
    play: ({ r, t, f, dur, peak, out, p }) => {
      const top = Math.min(9000, Math.max(800, f * 6))
      const down = Boolean(p.down)
      const g = r.ac.createGain()
      g.connect(out)
      const bp = r.filter("bandpass", 250, 3, g)
      bp.frequency.setValueAtTime(down ? top : 250, t)
      bp.frequency.exponentialRampToValueAtTime(down ? 250 : top, t + dur)
      g.gain.setValueAtTime(down ? peak : 0.0001, t)
      g.gain.exponentialRampToValueAtTime(down ? 0.0001 : peak, t + dur * 0.95)
      g.gain.linearRampToValueAtTime(0.0001, t + dur + 0.05)
      r.noise(t, t + dur + 0.1).connect(bp)
    },
  },

  /* ---- Drums ---- */
  kick: {
    level: 1.5,
    drum: true,
    kick: true,
    play: ({ r, t, peak, out }) => {
      const o = r.osc("sine", 160, t, t + 0.45)
      o.frequency.setValueAtTime(160, t)
      o.frequency.exponentialRampToValueAtTime(48, t + 0.11)
      o.connect(r.amp(out, t, peak, 0.002, 0.38))
      r.hit(out, t, "highpass", 3500, peak * 0.25, 0.012)
    },
  },
  kick808: {
    level: 0.75,
    drum: true,
    kick: true,
    play: ({ r, t, peak, out }) => {
      const o = r.osc("sine", 120, t, t + 1.3)
      o.frequency.setValueAtTime(120, t)
      o.frequency.exponentialRampToValueAtTime(44, t + 0.09)
      o.connect(r.drive(1.5, r.amp(out, t, peak, 0.002, 1.15)))
    },
  },
  kickSoft: {
    level: 1.25,
    drum: true,
    kick: true,
    play: ({ r, t, peak, out }) => {
      const o = r.osc("sine", 110, t, t + 0.35)
      o.frequency.setValueAtTime(110, t)
      o.frequency.exponentialRampToValueAtTime(52, t + 0.1)
      o.connect(r.amp(out, t, peak, 0.004, 0.28))
      r.hit(out, t, "lowpass", 600, peak * 0.2, 0.02)
    },
  },
  kickAcoustic: {
    level: 1.3,
    drum: true,
    kick: true,
    play: ({ r, t, peak, out }) => {
      const o = r.osc("sine", 140, t, t + 0.4)
      o.frequency.setValueAtTime(140, t)
      o.frequency.exponentialRampToValueAtTime(56, t + 0.06)
      o.connect(r.amp(out, t, peak, 0.002, 0.32))
      r.osc("triangle", 75, t, t + 0.3).connect(r.amp(out, t, peak * 0.4, 0.002, 0.25))
      r.hit(out, t, "bandpass", 1800, peak * 0.35, 0.025, 0.8)
    },
  },
  snare: {
    level: 0.3,
    drum: true,
    play: ({ r, t, peak, out }) => {
      r.hit(out, t, "highpass", 1400, peak, 0.2)
      const o = r.osc("triangle", 190, t, t + 0.15)
      o.frequency.setValueAtTime(190, t)
      o.frequency.exponentialRampToValueAtTime(160, t + 0.1)
      o.connect(r.amp(out, t, peak * 0.55, 0.002, 0.1))
    },
  },
  snareTight: {
    level: 0.88,
    drum: true,
    play: ({ r, t, peak, out }) => {
      r.hit(out, t, "bandpass", 3800, peak, 0.09, 0.9)
      r.osc("triangle", 240, t, t + 0.08).connect(r.amp(out, t, peak * 0.35, 0.002, 0.05))
    },
  },
  clap: {
    level: 1.35,
    drum: true,
    play: ({ r, t, peak, out }) => {
      for (const dt of [0, 0.011, 0.022]) r.hit(out, t + dt, "bandpass", 1500, peak, 0.012, 1.2)
      r.hit(out, t + 0.03, "bandpass", 1500, peak * 0.7, 0.16, 1.2)
    },
  },
  rim: {
    level: 0.87,
    drum: true,
    play: ({ r, t, peak, out }) => {
      r.hit(out, t, "bandpass", 3300, peak, 0.035, 2)
      r.osc("sine", 1750, t, t + 0.04).connect(r.amp(out, t, peak * 0.4, 0.001, 0.02))
    },
  },
  brush: {
    level: 0.28,
    drum: true,
    play: ({ r, t, peak, out, open }) => r.hit(out, t, "bandpass", 2800, peak, open ? 0.45 : 0.2, 0.6, 0.025),
  },
  snap: {
    level: 1.0,
    drum: true,
    play: ({ r, t, peak, out }) => {
      r.hit(out, t, "bandpass", 2300, peak, 0.045, 2.5)
      r.osc("sine", 1500, t, t + 0.03).connect(r.amp(out, t, peak * 0.3, 0.001, 0.015))
    },
  },
  hat: {
    level: 0.49,
    drum: true,
    play: ({ r, t, peak, out, open }) => r.hit(out, t, "highpass", open ? 6800 : 8000, peak, open ? 0.28 : 0.045),
  },
  shaker: { level: 0.45, drum: true, play: ({ r, t, peak, out }) => r.hit(out, t, "bandpass", 6500, peak, 0.065, 1.3, 0.012) },
  tamb: {
    level: 0.28,
    drum: true,
    play: ({ r, t, peak, out, open }) => {
      const d = open ? 0.32 : 0.1
      r.hit(out, t, "highpass", 9500, peak, d)
      r.hit(out, t, "bandpass", 6800, peak * 0.6, d, 6)
    },
  },
  ride: {
    level: 0.12,
    drum: true,
    play: ({ r, t, peak, out, open }) => {
      r.hit(out, t, "highpass", 7000, peak, 0.7)
      r.osc("sine", 5200, t, t + 0.6).connect(r.amp(out, t, peak * (open ? 0.35 : 0.12), 0.001, 0.5))
      r.osc("sine", 7350, t, t + 0.5).connect(r.amp(out, t, peak * (open ? 0.25 : 0.08), 0.001, 0.4))
    },
  },
  crash: {
    level: 0.2,
    drum: true,
    play: ({ r, t, peak, out }) => {
      r.hit(out, t, "highpass", 4500, peak, 1.8)
      r.hit(out, t, "bandpass", 9000, peak * 0.5, 1.2, 0.8)
    },
  },
  swell: {
    level: 0.14,
    drum: true,
    play: ({ r, t, dur, peak, out }) => {
      const g = r.ac.createGain()
      g.connect(out)
      g.gain.setValueAtTime(0.0001, t)
      g.gain.exponentialRampToValueAtTime(peak, t + dur)
      g.gain.linearRampToValueAtTime(0.0001, t + dur + 0.04)
      r.noise(t, t + dur + 0.1).connect(r.filter("highpass", 3500, 0.7, g))
    },
  },
  tom: {
    level: 0.45,
    drum: true,
    play: ({ r, t, f, peak, out }) => {
      const fq = f || 130
      const o = r.osc("sine", fq * 1.5, t, t + 0.5)
      o.frequency.setValueAtTime(fq * 1.5, t)
      o.frequency.exponentialRampToValueAtTime(fq, t + 0.05)
      o.connect(r.amp(out, t, peak, 0.002, 0.45))
      r.hit(out, t, "bandpass", fq * 4, peak * 0.15, 0.03)
    },
  },
  taiko: {
    level: 1.06,
    drum: true,
    play: ({ r, t, peak, out }) => {
      const o = r.osc("sine", 72, t, t + 1.3)
      o.frequency.setValueAtTime(72, t)
      o.frequency.exponentialRampToValueAtTime(46, t + 0.25)
      o.connect(r.amp(out, t, peak, 0.003, 1.2))
      const o2 = r.osc("sine", 110, t, t + 0.6)
      o2.frequency.setValueAtTime(110, t)
      o2.frequency.exponentialRampToValueAtTime(70, t + 0.2)
      o2.connect(r.amp(out, t, peak * 0.4, 0.003, 0.5))
      r.hit(out, t, "lowpass", 600, peak * 0.5, 0.12)
    },
  },
  timpani: {
    level: 0.4,
    drum: true,
    play: ({ r, t, f, peak, out }) => {
      const fq = f || 98
      ;[
        [1, 1, 2.2],
        [1.5, 0.45, 1.2],
        [2, 0.3, 0.9],
        [2.47, 0.15, 0.6],
      ].forEach(([ratio, gain, d]) => {
        const o = r.osc("sine", fq * ratio * 1.02, t, t + d + 0.1)
        o.frequency.exponentialRampToValueAtTime(fq * ratio, t + 0.2)
        o.connect(r.amp(out, t, peak * gain, 0.004, d))
      })
      r.hit(out, t, "lowpass", 900, peak * 0.35, 0.06)
    },
  },
  conga: {
    level: 0.27,
    drum: true,
    play: ({ r, t, f, peak, out, open }) => {
      const fq = f || (open ? 250 : 196)
      const o = r.osc("sine", fq * 1.25, t, t + 0.35)
      o.frequency.setValueAtTime(fq * 1.25, t)
      o.frequency.exponentialRampToValueAtTime(fq, t + 0.025)
      o.connect(r.amp(out, t, peak, 0.002, 0.3))
      if (open) r.hit(out, t, "bandpass", 1900, peak * 0.6, 0.03, 1.5)
    },
  },
  bongo: {
    level: 0.33,
    drum: true,
    play: ({ r, t, f, peak, out, open }) => {
      const fq = f || (open ? 560 : 400)
      const o = r.osc("sine", fq * 1.2, t, t + 0.16)
      o.frequency.setValueAtTime(fq * 1.2, t)
      o.frequency.exponentialRampToValueAtTime(fq, t + 0.015)
      o.connect(r.amp(out, t, peak, 0.001, 0.13))
    },
  },
  cowbell: {
    level: 0.26,
    drum: true,
    play: ({ r, t, peak, out }) => {
      const bp = r.filter("bandpass", 2000, 2.5, r.amp(out, t, peak, 0.001, 0.28))
      r.osc("square", 545, t, t + 0.32).connect(bp)
      r.osc("square", 815, t, t + 0.32).connect(bp)
    },
  },
  woodblock: {
    level: 0.32,
    drum: true,
    play: ({ r, t, peak, out, open }) => {
      r.osc("sine", open ? 1250 : 900, t, t + 0.08).connect(r.amp(out, t, peak, 0.001, 0.06))
      r.hit(out, t, "bandpass", 2200, peak * 0.3, 0.01, 3)
    },
  },
  clave: {
    level: 0.28,
    drum: true,
    play: ({ r, t, peak, out }) => {
      r.osc("sine", 2500, t, t + 0.06).connect(r.amp(out, t, peak, 0.001, 0.045))
      r.osc("sine", 5200, t, t + 0.03).connect(r.amp(out, t, peak * 0.2, 0.001, 0.02))
    },
  },
  triangle: {
    level: 0.09,
    drum: true,
    play: ({ r, t, peak, out, open }) => {
      const d = open ? 2.2 : 0.25
      r.osc("sine", 4300, t, t + d + 0.05).connect(r.amp(out, t, peak, 0.001, d))
      r.osc("sine", 4300 * 2.4, t, t + d + 0.05).connect(r.amp(out, t, peak * 0.4, 0.001, d * 0.6))
    },
  },
  glitch: {
    level: 0.3,
    drum: true,
    play: ({ r, t, peak, out }) => {
      const kind = Math.floor(Math.random() * 3)
      if (kind === 0) r.osc("sine", 600 + Math.random() * 5400, t, t + 0.04).connect(r.amp(out, t, peak, 0.001, 0.025))
      else if (kind === 1) r.osc("square", 200 + Math.random() * 1000, t, t + 0.03).connect(r.filter("highpass", 1000, 1, r.amp(out, t, peak * 0.6, 0.001, 0.02)))
      else r.hit(out, t, "bandpass", 1000 + Math.random() * 7000, peak, 0.03, 8)
    },
  },
}

/** Instrument names, for validation and documentation. */
export const INSTRUMENTS = Object.keys(INST)

const instOf = (spec: InstSpec): { inst: Inst; p: Params } => {
  const name = typeof spec === "string" ? spec : spec.type
  const inst = INST[name]
  if (!inst) throw new Error(`Unknown instrument "${name}"`)
  return { inst, p: typeof spec === "string" ? {} : (spec as Params) }
}

/* =========================================================================================
   Renderer: builds a song's audio graph on any context and schedules its notes
   ========================================================================================= */

type TrackRuntime = {
  spec: TrackSpec
  inst: Inst
  p: Params
  steps: (Step | null)[]
  every?: { period: number; bars: number[] }
  input: GainNode
  duck: GainNode
  state: TrackState
}

type SongGraph = { out: GainNode; nodes: AudioNode[]; stoppers: AudioScheduledSourceNode[] }

class Renderer {
  readonly noiseBuf: AudioBuffer
  private ksCache = new Map<string, AudioBuffer>()
  private waveCache = new Map<string, PeriodicWave>()
  private song: Song = SONGS[0]
  private tracks: TrackRuntime[] = []
  private chords: ChordInfo[] = []
  private chordBars = 1
  private beat = 4
  private stepsPerBar = 16
  private stepDur = 0.15
  private graph: SongGraph | null = null
  private songIn: GainNode | null = null
  private wob: GainNode | null = null
  private tonal = false
  nextT = 0
  step = 0

  constructor(
    readonly ac: BaseAudioContext,
    private dest: AudioNode,
  ) {
    this.noiseBuf = ac.createBuffer(1, ac.sampleRate, ac.sampleRate)
    const d = this.noiseBuf.getChannelData(0)
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1
  }

  /** Build the graph for `song` and start its first step at time `at`. `solo` mutes all other tracks. */
  load(song: Song, at: number, solo?: number) {
    const { ac } = this
    // Compile first, so a broken song throws before anything changes.
    const chords = song.chords ? song.chords.trim().split(/\s+/).map(parseChord) : []
    const compiled = song.tracks.map(spec => {
      const { inst, p } = instOf(spec.inst)
      return { spec, inst, p, steps: parsePattern(spec.p, Boolean(inst.drum)) }
    })

    this.retire()
    this.song = song
    this.beat = song.beat ?? 4
    this.stepsPerBar = this.beat * (song.barBeats ?? 4)
    this.stepDur = 60 / song.bpm / this.beat
    this.chords = chords
    this.chordBars = song.chordBars ?? 1
    const fx: Fx = song.fx ?? {}
    const nodes: AudioNode[] = []
    const stoppers: AudioScheduledSourceNode[] = []

    // songIn -> [crush] -> [tone] -> out -> destination
    const out = ac.createGain()
    out.connect(this.dest)
    let tail: AudioNode = out
    if (fx.tone) {
      const lp = ac.createBiquadFilter()
      lp.type = "lowpass"
      lp.frequency.value = fx.tone
      lp.Q.value = 0.5
      lp.connect(tail)
      tail = lp
      nodes.push(lp)
    }
    if (fx.crush) {
      const ws = ac.createWaveShaper()
      const levels = 2 ** (clamp(fx.crush, 2, 12) - 1)
      const curve = new Float32Array(4096)
      for (let i = 0; i < curve.length; i++) {
        const x = (i / (curve.length - 1)) * 2 - 1
        curve[i] = Math.round(x * levels) / levels
      }
      ws.curve = curve
      ws.connect(tail)
      tail = ws
      nodes.push(ws)
    }
    const songIn = ac.createGain()
    songIn.connect(tail)
    nodes.push(songIn)

    // Reverb
    const rev = ac.createConvolver()
    rev.buffer = this.impulse(fx.reverb ?? 2)
    rev.connect(songIn)
    const revIn = ac.createGain()
    revIn.connect(rev)
    nodes.push(rev, revIn)

    // Delay (optionally ping-pong)
    let dlyIn: GainNode | null = null
    if (fx.delay) {
      const time = Math.min(4.5, fx.delay.steps * this.stepDur)
      const fb = clamp(fx.delay.feedback, 0, 0.85)
      dlyIn = ac.createGain()
      const lp = ac.createBiquadFilter()
      lp.type = "lowpass"
      lp.frequency.value = 3500
      const d1 = ac.createDelay(5)
      d1.delayTime.value = time
      dlyIn.connect(lp)
      lp.connect(d1)
      if (fx.delay.pingpong) {
        const d2 = ac.createDelay(5)
        d2.delayTime.value = time
        const g12 = ac.createGain()
        g12.gain.value = fb
        const g21 = ac.createGain()
        g21.gain.value = fb
        const pl = ac.createStereoPanner()
        pl.pan.value = -0.75
        const pr = ac.createStereoPanner()
        pr.pan.value = 0.75
        d1.connect(pl)
        pl.connect(songIn)
        d1.connect(g12)
        g12.connect(d2)
        d2.connect(pr)
        pr.connect(songIn)
        d2.connect(g21)
        g21.connect(lp)
        nodes.push(d2, g12, g21, pl, pr)
      } else {
        const g = ac.createGain()
        g.gain.value = fb
        d1.connect(g)
        g.connect(lp)
        d1.connect(songIn)
        nodes.push(g)
      }
      nodes.push(dlyIn, lp, d1)
    }

    // Tape wobble: one slow LFO shared by every pitched voice.
    this.wob = null
    if (fx.wobble) {
      const lfo = ac.createOscillator()
      lfo.frequency.value = 0.55
      const g = ac.createGain()
      g.gain.value = fx.wobble
      lfo.connect(g)
      lfo.start(at)
      this.wob = g
      stoppers.push(lfo)
      nodes.push(g)
    }

    // Tracks
    this.tracks = []
    compiled.forEach(({ spec, inst, p, steps }, i) => {
      if (solo !== undefined && solo !== i) return
      const input = ac.createGain()
      input.gain.value = spec.gain ?? 0.6
      const duck = ac.createGain()
      input.connect(duck)
      // Only pan when asked: a centred StereoPanner would make mono voices 3 dB quieter.
      if (spec.pan) {
        const pan = ac.createStereoPanner()
        pan.pan.value = spec.pan
        duck.connect(pan)
        pan.connect(songIn)
        nodes.push(pan)
      } else duck.connect(songIn)
      const revAmt = spec.rev ?? (inst.drum ? 0.05 : 0.15)
      if (revAmt > 0) {
        const s = ac.createGain()
        s.gain.value = revAmt
        duck.connect(s)
        s.connect(revIn)
        nodes.push(s)
      }
      if (spec.dly && dlyIn) {
        const s = ac.createGain()
        s.gain.value = spec.dly
        duck.connect(s)
        s.connect(dlyIn)
        nodes.push(s)
      }
      nodes.push(input, duck)
      const [period, ...bars] = spec.every ?? []
      this.tracks.push({
        spec,
        inst,
        p,
        steps,
        every: period ? { period, bars } : undefined,
        input,
        duck,
        state: { lastF: 0, lastStepEnd: -1, lastLen: 0 },
      })
    })

    this.graph = { out, nodes, stoppers }
    this.songIn = songIn
    this.nextT = at
    this.step = 0
  }

  /** Fade out and disconnect the previous song's graph (its notes may still be ringing). */
  private retire() {
    const old = this.graph
    if (!old) return
    const t = this.ac.currentTime
    old.out.gain.cancelScheduledValues(t)
    old.out.gain.setValueAtTime(old.out.gain.value, t)
    old.out.gain.linearRampToValueAtTime(0, t + 0.3)
    old.stoppers.forEach(s => s.stop(t + 0.35))
    setTimeout(() => {
      old.out.disconnect()
      old.nodes.forEach(n => n.disconnect())
    }, 4000)
    this.graph = null
  }

  /** Never schedule in the past after a pause. */
  resync(at: number) {
    if (this.nextT < at) this.nextT = at
  }

  /** Schedule every step that starts before `until`. */
  schedule(until: number) {
    const song = this.song
    const h = song.humanize ?? 0
    const fx = song.fx ?? {}
    while (this.nextT < until) {
      const s = this.step
      const bar = Math.floor(s / this.stepsPerBar)
      const chord = this.chords.length ? this.chords[Math.floor(bar / this.chordBars) % this.chords.length] : null
      const t0 = this.nextT + (this.beat === 4 && s % 2 === 1 ? (song.swing ?? 0) * this.stepDur : 0)
      for (const tr of this.tracks) {
        const st = tr.steps[s % tr.steps.length]
        if (!st) continue
        if (tr.every && !tr.every.bars.includes(bar % tr.every.period)) continue
        const t = t0 + (h ? (Math.random() - 0.5) * 0.014 * h : 0)
        const vel = clamp(st.vel * (h ? 1 - Math.random() * 0.18 * h : 1), 0.01, 1)
        const dur = (tr.spec.len ?? st.len) * this.stepDur
        const freqs = this.pitches(st.ev, chord, tr.spec.oct ?? 4)
        const glide = tr.state.lastStepEnd === s && tr.state.lastLen > 1
        this.tonal = !tr.inst.drum
        for (const f of freqs) {
          tr.inst.play({
            r: this,
            t,
            f,
            dur,
            vel,
            peak: tr.inst.level * vel,
            out: tr.input,
            open: st.ev.k === "hit" && st.ev.open,
            glide,
            prevF: tr.state.lastF,
            p: tr.p,
          })
        }
        this.tonal = false
        if (tr.inst.kick && fx.sidechain) this.sidechain(t, fx.sidechain)
        if (freqs.length && freqs[0]) tr.state.lastF = freqs[freqs.length - 1]
        tr.state.lastStepEnd = s + st.len
        tr.state.lastLen = st.len
      }
      if (fx.crackle && this.songIn && Math.random() < fx.crackle * 0.6) {
        this.hit(this.songIn, this.nextT + Math.random() * this.stepDur, "highpass", 4000, 0.02 + Math.random() * 0.03, 0.008)
      }
      this.nextT += this.stepDur
      this.step++
    }
  }

  private pitches(ev: Ev, chord: ChordInfo | null, oct: number): number[] {
    switch (ev.k) {
      case "notes":
        return ev.m.map(mtof)
      case "hit":
        return [ev.m !== undefined ? mtof(ev.m) : 0]
      default: {
        if (!chord) return []
        const rootM = (oct + 1) * 12 + chord.root
        if (ev.k === "root") return [mtof((oct + 1) * 12 + chord.bass + ev.up)]
        if (ev.k === "chord") return chord.iv.map(i => mtof(rootM + i))
        const n = chord.iv.length
        return [mtof(rootM + chord.iv[ev.i % n] + 12 * Math.floor(ev.i / n))]
      }
    }
  }

  private sidechain(t: number, depth: number) {
    for (const tr of this.tracks) {
      if (!tr.spec.duck) continue
      const g = tr.duck.gain
      g.cancelScheduledValues(t)
      g.setValueAtTime(1 - clamp(depth, 0, 0.95), t)
      g.linearRampToValueAtTime(1, t + 0.32)
    }
  }

  /* ---- Building blocks used by instruments ---- */

  osc(type: OscillatorType | PeriodicWave, f: number, t: number, end: number, detune = 0): OscillatorNode {
    const o = this.ac.createOscillator()
    if (typeof type === "string") o.type = type as OscillatorType
    else o.setPeriodicWave(type)
    o.frequency.value = f
    o.detune.value = detune
    const w = this.tonal ? this.wob : null
    if (w) {
      w.connect(o.detune)
      o.onended = () => {
        try {
          w.disconnect(o.detune)
        } catch {
          /* already gone */
        }
      }
    }
    o.start(t)
    o.stop(end)
    return o
  }

  /** Attack then exponential decay (the classic pluck envelope). Returns the gain node to feed. */
  amp(dest: AudioNode, t: number, peak: number, attack: number, decay: number): GainNode {
    const g = this.ac.createGain()
    g.connect(dest)
    g.gain.setValueAtTime(0.0001, t)
    g.gain.linearRampToValueAtTime(Math.max(peak, 0.0002), t + attack)
    g.gain.exponentialRampToValueAtTime(0.0001, t + attack + decay)
    return g
  }

  /** Attack, decay to sustain, hold for the note's length, then release. */
  hold(dest: AudioNode, t: number, peak: number, attack: number, dur: number, sustain: number, release: number, decay = 0.2): GainNode {
    const g = this.ac.createGain()
    g.connect(dest)
    const pk = Math.max(peak, 0.0002)
    const s = Math.max(pk * sustain, 0.0002)
    const holdEnd = t + Math.max(dur, attack + decay)
    g.gain.setValueAtTime(0.0001, t)
    g.gain.linearRampToValueAtTime(pk, t + attack)
    g.gain.linearRampToValueAtTime(s, t + attack + decay)
    g.gain.setValueAtTime(s, holdEnd)
    g.gain.exponentialRampToValueAtTime(0.0001, holdEnd + release)
    return g
  }

  filter(type: BiquadFilterType, freq: number, q: number, dest: AudioNode): BiquadFilterNode {
    const f = this.ac.createBiquadFilter()
    f.type = type
    f.frequency.value = freq
    f.Q.value = q
    f.connect(dest)
    return f
  }

  noise(t: number, end: number): AudioBufferSourceNode {
    const src = this.ac.createBufferSource()
    src.buffer = this.noiseBuf
    src.loop = true
    src.start(t, Math.random() * 0.5)
    src.stop(end)
    return src
  }

  /** Filtered noise burst (drums, crackle). */
  hit(dest: AudioNode, t: number, type: BiquadFilterType, freq: number, peak: number, decay: number, q = 1, attack = 0.002) {
    const g = this.amp(dest, t, peak, attack, decay)
    const f = this.filter(type, freq, q, g)
    this.noise(t, t + attack + decay + 0.05).connect(f)
  }

  /** Breath noise for winds, following a held envelope. */
  breath(t: number, dur: number, peak: number, freq: number, q: number, dest: AudioNode, attack: number) {
    const g = this.hold(dest, t, peak, attack, dur, 0.85, 0.2)
    this.noise(t, t + dur + 0.3).connect(this.filter("bandpass", freq, q, g))
  }

  /** Per-voice LFO added to an AudioParam. */
  lfo(param: AudioParam, rate: number, depth: number, t: number, end: number) {
    const o = this.ac.createOscillator()
    o.frequency.value = rate
    const g = this.ac.createGain()
    g.gain.value = depth
    o.connect(g)
    g.connect(param)
    o.start(t)
    o.stop(end)
  }

  /** Vibrato on detune params (in cents) that fades in after `delay` seconds. */
  vibrato(params: AudioParam[], rate: number, cents: number, t: number, end: number, delay: number) {
    const o = this.ac.createOscillator()
    o.frequency.value = rate
    const g = this.ac.createGain()
    g.gain.setValueAtTime(0, t)
    g.gain.setValueAtTime(0, t + delay)
    g.gain.linearRampToValueAtTime(cents, t + delay + 0.3)
    o.connect(g)
    params.forEach(p => g.connect(p))
    o.start(t)
    o.stop(end)
  }

  /** Soft saturation in front of `dest`. */
  drive(amount: number, dest: AudioNode): WaveShaperNode {
    const ws = this.ac.createWaveShaper()
    const curve = new Float32Array(1024)
    for (let i = 0; i < curve.length; i++) {
      const x = (i / (curve.length - 1)) * 2 - 1
      curve[i] = Math.tanh(x * amount) / Math.tanh(amount)
    }
    ws.curve = curve
    ws.connect(dest)
    return ws
  }

  /** Pulse wave with the given duty cycle (chiptune). */
  pulse(duty: number): PeriodicWave {
    const key = `pulse${duty}`
    let w = this.waveCache.get(key)
    if (!w) {
      const n = 64
      const real = new Float32Array(n)
      const imag = new Float32Array(n)
      for (let k = 1; k < n; k++) real[k] = (2 / (k * Math.PI)) * Math.sin(k * Math.PI * duty)
      w = this.ac.createPeriodicWave(real, imag)
      this.waveCache.set(key, w)
    }
    return w
  }

  /** Drawbar organ: fundamental plus octaves and fifths. */
  organWave(): PeriodicWave {
    let w = this.waveCache.get("organ")
    if (!w) {
      const amps = [0, 1, 0.7, 0.5, 0.4, 0, 0.25, 0, 0.2]
      w = this.ac.createPeriodicWave(new Float32Array(amps.length), new Float32Array(amps))
      this.waveCache.set("organ", w)
    }
    return w
  }

  /** Karplus-Strong plucked string, rendered once per pitch and cached. */
  pluck(
    dest: AudioNode,
    t: number,
    f: number,
    dur: number,
    peak: number,
    o: { bright: number; decay: number; seconds: number; cutoff: number; mute: number; scoop?: number },
  ) {
    const key = `${Math.round(f * 10)}|${o.bright}|${o.decay}|${o.seconds}`
    let buf = this.ksCache.get(key)
    if (!buf) {
      const sr = this.ac.sampleRate
      const len = Math.floor(sr * o.seconds)
      const n = Math.max(2, Math.round(sr / f))
      buf = this.ac.createBuffer(1, len, sr)
      const d = buf.getChannelData(0)
      let prev = 0
      for (let i = 0; i < n && i < len; i++) {
        prev += o.bright * (Math.random() * 2 - 1 - prev)
        d[i] = prev
      }
      for (let i = n; i < len; i++) d[i] = o.decay * 0.5 * (d[i - n] + d[i - n - 1 >= 0 ? i - n - 1 : i - n])
      let max = 0
      for (let i = 0; i < len; i++) max = Math.max(max, Math.abs(d[i]))
      if (max > 0) for (let i = 0; i < len; i++) d[i] /= max
      this.ksCache.set(key, buf)
    }
    const src = this.ac.createBufferSource()
    src.buffer = buf
    if (o.scoop) {
      src.detune.setValueAtTime(o.scoop, t)
      src.detune.linearRampToValueAtTime(0, t + 0.07)
    }
    const w = this.tonal ? this.wob : null
    if (w) {
      w.connect(src.detune)
      src.onended = () => {
        try {
          w.disconnect(src.detune)
        } catch {
          /* already gone */
        }
      }
    }
    const g = this.ac.createGain()
    g.connect(dest)
    const end = t + Math.min(dur, o.seconds)
    g.gain.setValueAtTime(peak, t)
    g.gain.setValueAtTime(peak, end)
    g.gain.exponentialRampToValueAtTime(0.0001, end + o.mute)
    src.connect(this.filter("lowpass", o.cutoff, 0.7, g))
    src.start(t)
    src.stop(end + o.mute + 0.05)
  }

  // A simple synthetic room: decaying stereo noise.
  private impulse(seconds: number) {
    const len = Math.max(1, Math.floor(this.ac.sampleRate * clamp(seconds, 0.2, 10)))
    const buffer = this.ac.createBuffer(2, len, this.ac.sampleRate)
    for (let c = 0; c < 2; c++) {
      const d = buffer.getChannelData(c)
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len) ** 3
    }
    return buffer
  }
}

function compressor(ac: BaseAudioContext) {
  const comp = ac.createDynamicsCompressor()
  comp.threshold.value = -18
  comp.ratio.value = 4
  comp.attack.value = 0.005
  comp.release.value = 0.2
  return comp
}

/* =========================================================================================
   Live player
   ========================================================================================= */

export class FocusBeat {
  on = true
  private ac: AudioContext | null = null
  private master: GainNode | null = null
  private r: Renderer | null = null
  private timer: ReturnType<typeof setInterval> | null = null
  private song: Song = SONGS[0]

  get playing() {
    return this.r !== null && this.timer !== null
  }

  get styleId() {
    return this.song.id
  }

  /** Switch song; if playing, the new one starts right away. */
  setStyle(id: string) {
    this.song = songById(id)
    if (this.r && this.ac) {
      this.safeLoad(this.ac.currentTime + 0.06)
      if (this.playing) this.ramp(this.full, 0.3)
    }
  }

  start() {
    if (!this.on) return
    try {
      if (!this.ac) {
        const Ctx = window.AudioContext ?? (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext
        const ac = new Ctx()
        const comp = compressor(ac)
        const master = ac.createGain()
        master.gain.value = 0
        master.connect(comp)
        comp.connect(ac.destination)
        this.ac = ac
        this.master = master
        this.r = new Renderer(ac, master)
        this.safeLoad(ac.currentTime + 0.08)
      }
      const ac = this.ac
      if (ac.state === "suspended") void ac.resume()
      this.ramp(this.full, 1.2)
      if (!this.timer) {
        this.r!.resync(ac.currentTime + 0.08)
        this.timer = setInterval(() => this.r!.schedule(ac.currentTime + 0.15), 25)
      }
    } catch {
      // Web Audio unavailable: stay silent.
    }
  }

  stop() {
    if (!this.ac) return
    this.ramp(0, 0.4)
    if (this.timer) clearInterval(this.timer)
    this.timer = null
  }

  /** Quieter while narration speaks. */
  duck(on: boolean) {
    if (this.playing) this.ramp(on ? DUCKED * (this.song.level ?? 1) : this.full, 0.3)
  }

  private get full() {
    return FULL * (this.song.level ?? 1)
  }

  private safeLoad(at: number) {
    try {
      this.r!.load(this.song, at)
    } catch (e) {
      console.error(`Music: could not load "${this.song.id}"`, e)
      this.song = SONGS[0]
      this.r!.load(this.song, at)
    }
  }

  private ramp(value: number, seconds: number) {
    if (!this.ac || !this.master) return
    const t = this.ac.currentTime
    const g = this.master.gain
    g.cancelScheduledValues(t)
    g.setValueAtTime(g.value, t)
    g.linearRampToValueAtTime(value, t + seconds)
  }
}

/* =========================================================================================
   Offline tools (music lab)
   ========================================================================================= */

/** Render a song (or one of its tracks) offline and measure its loudness. */
export async function renderSong(which: string | Song, seconds = 10, solo?: number) {
  const song = typeof which === "string" ? songById(which) : which
  const id = song.id
  const sr = 44100
  const ac = new OfflineAudioContext(2, Math.ceil(sr * seconds), sr)
  const comp = compressor(ac)
  const master = ac.createGain()
  master.gain.value = FULL * (song.level ?? 1)
  master.connect(comp)
  comp.connect(ac.destination)
  const r = new Renderer(ac, master)
  r.load(song, 0.05, solo)
  r.schedule(seconds)
  const buf = await ac.startRendering()
  let sum = 0
  let peak = 0
  let n = 0
  for (let c = 0; c < buf.numberOfChannels; c++) {
    const d = buf.getChannelData(c)
    for (let i = 0; i < d.length; i++) {
      sum += d[i] * d[i]
      peak = Math.max(peak, Math.abs(d[i]))
      n++
    }
  }
  const rms = Math.sqrt(sum / n)
  return { id, rms, rmsDb: 20 * Math.log10(rms || 1e-9), peak, ok: Number.isFinite(sum) }
}

/** Parse every song: unknown instruments, bad chords or bad pattern tokens are reported. */
export function validateSongs(): string[] {
  const errors: string[] = []
  const ids = new Set<string>()
  for (const song of SONGS) {
    if (ids.has(song.id)) errors.push(`${song.id}: duplicate id`)
    ids.add(song.id)
    try {
      if (song.chords) song.chords.trim().split(/\s+/).forEach(parseChord)
    } catch (e) {
      errors.push(`${song.id}: ${(e as Error).message}`)
    }
    song.tracks.forEach((tr, i) => {
      try {
        const { inst } = instOf(tr.inst)
        const steps = parsePattern(tr.p, Boolean(inst.drum))
        const needsChord = steps.some(s => s && (s.ev.k === "deg" || s.ev.k === "root" || s.ev.k === "chord"))
        if (needsChord && !song.chords) errors.push(`${song.id} track ${i}: chord-relative tokens but no chords`)
      } catch (e) {
        errors.push(`${song.id} track ${i}: ${(e as Error).message}`)
      }
    })
  }
  return errors
}
