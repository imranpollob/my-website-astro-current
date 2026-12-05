// Background music for Shorts: the song catalogue. music.ts synthesizes and plays these live with
// Web Audio, so there are no audio files and no licences to track.
//
// SONG FORMAT (new songs)
// - Grid: one bar = `beat` steps per beat (4 = sixteenths, 3 = triplets) x `barBeats` beats.
// - `chords`: chord symbols, one per `chordBars` bars, e.g. "Dm7 G7 Cmaj7 Cmaj7".
// - Each track plays one instrument (see INSTRUMENTS in music.ts) from a pattern string, one token
//   per step: `.` rest, `-` tie, notes `A4` `Bb3`, absolute chords `A3+C4+E4`, chord-relative
//   `0`..`9` (n-th chord tone from `oct`), `r`/`R` root (octave up), `c` whole chord, drums `x X g o`,
//   suffixes `!` accent, `?` soft, `@0.5` exact velocity. Patterns loop at their own length.
// - `every: [period, ...bars]` plays a track only in those bars of each `period`-bar cycle.
// - `fx`: reverb seconds, delay (steps, feedback, pingpong), tape wobble (cents), crush (bits),
//   tone (master low-pass Hz), crackle, sidechain (pump depth for tracks with `duck`).

export type Mood = "picked" | "focus" | "work" | "zen" | "space" | "dramatic"

export type InstSpec = string | { type: string; [param: string]: string | number | boolean }

export type TrackSpec = {
  inst: InstSpec
  p: string
  oct?: number // octave for chord-relative tokens (default 4)
  gain?: number // 0..1 (default 0.6)
  pan?: number // -1..1
  rev?: number // reverb send 0..1
  dly?: number // delay send 0..1
  duck?: boolean // pumped by kick-type drums when fx.sidechain is set
  every?: number[] // [period, ...bars]
  len?: number // fixed note length in steps (overrides ties)
}

export type Fx = {
  reverb?: number
  delay?: { steps: number; feedback: number; pingpong?: boolean }
  wobble?: number
  crush?: number
  tone?: number
  crackle?: number
  sidechain?: number
}

export type Song = {
  id: string
  mood: Mood
  name: string
  description: string
  bpm: number
  beat?: 3 | 4
  barBeats?: number
  swing?: number
  humanize?: number
  chords?: string
  chordBars?: number
  level?: number // loudness trim, default 1
  fx?: Fx
  tracks: TrackSpec[]
}

/* ---- The owner's six picks, kept in the first engine's format and converted below ---------- */

type LegacyChord = { bass: string; pad?: string[]; arp?: (string | null)[]; bassLine?: (string | null)[] }
type Legacy = {
  id: string
  mood: Mood
  name: string
  description: string
  bpm: number
  swing?: number
  level?: number
  space?: number
  chords: LegacyChord[]
  kick?: { steps: number[]; gain?: number; from?: number; to?: number; decay?: number }
  snare?: { steps: number[]; kind: "clap" | "snare" | "rim"; gain?: number }
  hats?: { steps: number[]; gain: number; accent?: number[]; accentGain?: number; open?: number[] }
  bass?: { steps: number[]; wave: OscillatorType; gain: number; cutoff: number; len?: number; up?: number[] }
  arp?: { wave: OscillatorType; gain: number; cutoff?: number; len?: number; attack?: number; harmonic?: number }
  stab?: { steps: number[]; wave: OscillatorType; gain: number; cutoff?: number; len?: number }
  pad?: { wave: OscillatorType; gain: number; cutoff: number; attack?: number; detune?: number; bars?: number }
  crackle?: number
  sectionB?: { hats?: number[]; hatGain?: number; arpGain?: number }
}

const EVEN = [0, 2, 4, 6, 8, 10, 12, 14]
const OFF = [2, 6, 10, 14]
const ODD = [1, 3, 5, 7, 9, 11, 13, 15]
const ALL = [...Array(16).keys()]
const _ = null

const PICKS: Legacy[] = [
  {
    id: "focus",
    mood: "picked",
    name: "Focus beat",
    description: "The current track. Driving and bright, A minor, 100 BPM.",
    bpm: 100,
    chords: [
      { bass: "A2", pad: ["A3", "C4", "E4"], arp: ["A4", "C5", "E5", "C5", "A5", "E5", "C5", "E5"] },
      { bass: "F2", pad: ["F3", "A3", "C4"], arp: ["F4", "A4", "C5", "A4", "F5", "C5", "A4", "C5"] },
      { bass: "C3", pad: ["C4", "E4", "G4"], arp: ["G4", "C5", "E5", "C5", "G5", "E5", "C5", "E5"] },
      { bass: "G2", pad: ["G3", "B3", "D4"], arp: ["G4", "B4", "D5", "B4", "G5", "D5", "B4", "D5"] },
    ],
    kick: { steps: [0, 4, 8, 10, 12] },
    snare: { steps: [4, 12], kind: "clap", gain: 0.45 },
    hats: { steps: EVEN, gain: 0.08, accent: OFF, accentGain: 0.16 },
    bass: { steps: [0, 3, 6, 8, 11, 14], wave: "sawtooth", gain: 0.28, cutoff: 420, len: 1.6, up: [14] },
    arp: { wave: "square", gain: 0.035, cutoff: 2600, len: 0.9 },
    pad: { wave: "sawtooth", gain: 0.03, cutoff: 900, attack: 0.25, detune: 1.006 },
    sectionB: { hats: ODD, hatGain: 0.05, arpGain: 0.05 },
  },
  {
    id: "deep-house",
    mood: "picked",
    name: "Deep house",
    description: "Four-on-the-floor kick, off-beat open hats, warm minor-seventh stabs. 122 BPM.",
    bpm: 122,
    space: 0.3,
    chords: [
      { bass: "A1", pad: ["G3", "C4", "E4"] },
      { bass: "A1", pad: ["G3", "C4", "E4"] },
      { bass: "D2", pad: ["F3", "A3", "C4"] },
      { bass: "E2", pad: ["G3", "B3", "D4"] },
    ],
    kick: { steps: [0, 4, 8, 12], gain: 0.95 },
    snare: { steps: [4, 12], kind: "clap", gain: 0.3 },
    hats: { steps: [...ODD, ...OFF], gain: 0.03, accent: OFF, accentGain: 0.1, open: OFF },
    bass: { steps: [0, 3, 6, 10, 13], wave: "triangle", gain: 0.3, cutoff: 500, len: 1.8 },
    stab: { steps: [3, 11], wave: "sawtooth", gain: 0.03, cutoff: 1300, len: 1.6 },
  },
  {
    id: "chillhop",
    mood: "picked",
    name: "Chillhop jazz",
    description: "Swung drums, a walking bass and jazzy seventh chords. 86 BPM.",
    bpm: 86,
    swing: 0.18,
    space: 0.22,
    chords: [
      { bass: "D2", pad: ["F3", "A3", "C4"], bassLine: ["D2", _, _, _, "F2", _, _, _, "A2", _, _, _, "C3", _, _, _] },
      { bass: "G2", pad: ["F3", "B3", "D4"], bassLine: ["G2", _, _, _, "B2", _, _, _, "D3", _, _, _, "F2", _, _, _] },
      { bass: "C2", pad: ["E3", "G3", "B3"], bassLine: ["C2", _, _, _, "E2", _, _, _, "G2", _, _, _, "B2", _, _, _] },
      { bass: "A2", pad: ["G3", "C#4", "E4"], bassLine: ["A2", _, _, _, "C#3", _, _, _, "E3", _, _, _, "G2", _, _, _] },
    ],
    kick: { steps: [0, 10], gain: 0.75, decay: 0.3 },
    snare: { steps: [4, 12], kind: "rim", gain: 0.3 },
    hats: { steps: EVEN, gain: 0.05, accent: OFF, accentGain: 0.09 },
    bass: { steps: [0, 4, 8, 12], wave: "triangle", gain: 0.3, cutoff: 700, len: 3.2 },
    stab: { steps: [0, 6], wave: "triangle", gain: 0.04, cutoff: 1800, len: 5 },
    crackle: 0.15,
  },
  {
    id: "marimba",
    mood: "picked",
    name: "Marimba bounce",
    description: "Friendly marimba plucks over a light shaker and soft beat. A common choice for explainers. C major, 104 BPM.",
    bpm: 104,
    space: 0.2,
    chords: [
      { bass: "C2", arp: ["C5", _, "E5", "G5", _, "E5", "C5", _, "G4", _, "C5", "E5", _, "G5", _, _] },
      { bass: "A1", arp: ["A4", _, "C5", "E5", _, "C5", "A4", _, "E4", _, "A4", "C5", _, "E5", _, _] },
      { bass: "F1", arp: ["F4", _, "A4", "C5", _, "A4", "F4", _, "C5", _, "F5", "C5", _, "A4", _, _] },
      { bass: "G1", arp: ["G4", _, "B4", "D5", _, "B4", "G4", _, "D5", _, "G5", "D5", _, "B4", _, _] },
    ],
    kick: { steps: [0, 8], gain: 0.6, decay: 0.3 },
    snare: { steps: [4, 12], kind: "clap", gain: 0.2 },
    hats: { steps: ALL, gain: 0.02, accent: OFF, accentGain: 0.05 },
    bass: { steps: [0, 6, 8], wave: "triangle", gain: 0.24, cutoff: 600, len: 2 },
    arp: { wave: "sine", gain: 0.075, len: 1.2, attack: 0.002, harmonic: 0.35 },
  },
  {
    id: "lofi-house",
    mood: "picked",
    name: "Lo-fi house",
    description: "Between deep house and chillhop: four-on-the-floor, dusty chord stabs, vinyl crackle. 118 BPM.",
    bpm: 118,
    swing: 0.08,
    space: 0.3,
    crackle: 0.3,
    chords: [
      { bass: "F2", pad: ["E3", "A3", "C4"] },
      { bass: "E2", pad: ["D3", "G3", "B3"] },
      { bass: "D2", pad: ["C3", "F3", "A3"] },
      { bass: "C2", pad: ["B2", "E3", "G3"] },
    ],
    kick: { steps: [0, 4, 8, 12], gain: 0.85, decay: 0.3 },
    snare: { steps: [4, 12], kind: "clap", gain: 0.25 },
    hats: { steps: [...ODD, ...OFF], gain: 0.025, accent: OFF, accentGain: 0.08, open: OFF },
    bass: { steps: [0, 3, 10], wave: "triangle", gain: 0.28, cutoff: 450, len: 2 },
    stab: { steps: [2, 7, 10], wave: "sawtooth", gain: 0.028, cutoff: 900, len: 2 },
  },
  {
    id: "acoustic",
    mood: "picked",
    name: "Acoustic pluck",
    description: "Fingerpicked, guitar-like chords with a soft shaker. Warm and human. G major, 96 BPM.",
    bpm: 96,
    space: 0.3,
    chords: [
      { bass: "G2", arp: ["G3", _, "D4", _, "B4", _, "G4", _, "D4", _, "B4", _, "G4", _, "D4", _] },
      { bass: "E2", arp: ["E3", _, "B3", _, "G4", _, "E4", _, "B3", _, "G4", _, "E4", _, "B3", _] },
      { bass: "C2", arp: ["C3", _, "G3", _, "E4", _, "C4", _, "G3", _, "E4", _, "C4", _, "G3", _] },
      { bass: "D2", arp: ["D3", _, "A3", _, "F#4", _, "D4", _, "A3", _, "F#4", _, "D4", _, "A3", _] },
    ],
    kick: { steps: [0, 8], gain: 0.45, decay: 0.3 },
    snare: { steps: [4, 12], kind: "rim", gain: 0.12 },
    hats: { steps: ALL, gain: 0.015, accent: OFF, accentGain: 0.04 },
    bass: { steps: [0], wave: "triangle", gain: 0.14, cutoff: 400, len: 7 },
    arp: { wave: "triangle", gain: 0.065, cutoff: 3000, len: 2.5, attack: 0.002, harmonic: 0.15 },
  },
]

const NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
/** "A2" -> "A3" */
function octaveUp(note: string) {
  const m = /^([A-G]#?)(\d)$/.exec(note)!
  return `${NAMES[NAMES.indexOf(m[1])]}${Number(m[2]) + 1}`
}

/** Convert a first-engine score into tracks that play it note for note with the same sounds. */
function fromLegacy(s: Legacy): Song {
  const steps = 16 * s.chords.length
  const pattern = (token: (bar: number, step: number) => string | null) =>
    Array.from({ length: steps }, (_, i) => token(Math.floor(i / 16), i % 16) ?? ".").join(" ")
  const space = s.space ?? 0
  const tracks: TrackSpec[] = []
  if (s.kick) {
    const k = s.kick
    tracks.push({ inst: { type: "legacyKick", from: k.from ?? 150, to: k.to ?? 42, decay: k.decay ?? 0.38 }, gain: k.gain ?? 1, rev: 0, p: pattern((_, st) => (k.steps.includes(st) ? "x!" : null)) })
  }
  if (s.snare) {
    const k = s.snare
    const type = k.kind === "clap" ? "legacyClap" : k.kind === "rim" ? "legacyRim" : "legacySnare"
    tracks.push({ inst: type, gain: k.gain ?? 0.4, rev: 0, p: pattern((_, st) => (k.steps.includes(st) ? "x!" : null)) })
  }
  if (s.hats) {
    const h = s.hats
    const top = Math.max(h.gain, h.accentGain ?? h.gain)
    tracks.push({
      inst: "legacyHat",
      gain: top,
      rev: 0,
      p: pattern((_, st) => {
        if (!h.steps.includes(st)) return null
        const g = h.accent?.includes(st) ? (h.accentGain ?? h.gain) : h.gain
        return `${h.open?.includes(st) ? "o" : "x"}@${g / top}`
      }),
    })
  }
  if (s.sectionB?.hats) {
    const b = s.sectionB
    tracks.push({ inst: { type: "legacyHat", freq: 9000, decay: 0.03 }, gain: b.hatGain ?? 0.05, rev: 0, every: [8, 4, 5, 6, 7], p: pattern((_, st) => (b.hats!.includes(st) ? "x!" : null)) })
  }
  if (s.bass) {
    const b = s.bass
    tracks.push({
      inst: { type: "synth", wave: b.wave, cutoff: b.cutoff },
      gain: b.gain,
      len: b.len ?? 1.6,
      rev: 0,
      p: pattern((bar, st) => {
        const ch = s.chords[bar]
        const note = ch.bassLine ? ch.bassLine[st] : b.steps.includes(st) ? ch.bass : null
        return note ? `${b.up?.includes(st) ? octaveUp(note) : note}!` : null
      }),
    })
  }
  if (s.arp) {
    const a = s.arp
    const base: TrackSpec = {
      inst: { type: "synth", wave: a.wave, cutoff: a.cutoff ?? 0, attack: a.attack ?? 0.005, harmonic: a.harmonic ?? 0 },
      len: a.len ?? 0.9,
      duck: true,
      rev: space,
      p: pattern((bar, st) => {
        const arr = s.chords[bar].arp
        const n = arr ? arr[st % arr.length] : null
        return n ? `${n}!` : null
      }),
    }
    if (s.sectionB?.arpGain) {
      tracks.push({ ...base, gain: a.gain, every: [8, 0, 1, 2, 3] })
      tracks.push({ ...base, gain: s.sectionB.arpGain, every: [8, 4, 5, 6, 7] })
    } else tracks.push({ ...base, gain: a.gain })
  }
  if (s.stab) {
    const k = s.stab
    tracks.push({
      inst: { type: "synth", wave: k.wave, cutoff: k.cutoff ?? 0 },
      gain: k.gain,
      len: k.len ?? 1.5,
      duck: true,
      rev: space,
      p: pattern((bar, st) => (k.steps.includes(st) && s.chords[bar].pad ? `${s.chords[bar].pad!.join("+")}!` : null)),
    })
  }
  if (s.pad) {
    const k = s.pad
    const bars = k.bars ?? 1
    tracks.push({
      inst: { type: "synth", wave: k.wave, cutoff: k.cutoff, attack: k.attack ?? 0.25, detune: k.detune ?? 0 },
      gain: k.gain,
      len: 16 * bars - 1,
      duck: true,
      rev: space,
      p: pattern((bar, st) => (st === 0 && bar % bars === 0 && s.chords[bar].pad ? `${s.chords[bar].pad!.join("+")}!` : null)),
    })
  }
  return {
    id: s.id,
    mood: s.mood,
    name: s.name,
    description: s.description,
    bpm: s.bpm,
    swing: s.swing,
    level: s.level,
    fx: { reverb: 2.6, crackle: s.crackle, sidechain: 0.75 },
    tracks,
  }
}

/* ---- New songs --------------------------------------------------------------------------- */

// Designed with a music-production advisor: 5 per mood, every lead instrument different, most not in 4/4.
const NEW_SONGS: Song[] = [
  {
    id: "zen-lullaby-gears",
    mood: "zen",
    name: "Lullaby Gears",
    description: "A slow, slightly tape-warped music-box lullaby over a soft pad and sine bass, with one ringing triangle every other bar. A flat major, 84 BPM, 3/4.",
    bpm: 84,
    level: 2.46, // loudness trim, measured in the music lab
    barBeats: 3,
    chords: "Abmaj7 Dbmaj7 Fm7 Ebsus4",
    chordBars: 2,
    fx: { reverb: 3, wobble: 14, tone: 5500 },
    tracks: [
      { inst: "musicbox", p: "Eb5 - - - - - - - C5 - - - | Bb4 - - - C5 - - - - - - - | F5 - - - - - - - Eb5 - - - | C5 - - - - - - - . . . . | Ab4 - - - C5 - - - F5 - - - | Eb5 - - - - - - - - - - - | Bb4 - - - - - - - Ab4 - - - | . . . . . . . . . . . .", gain: 0.38, rev: 0.4 },
      { inst: "pad", p: "c - - - - - - - - - - - | - - - - - - - - - - - .", oct: 3, gain: 0.28, rev: 0.5 },
      { inst: "sub", p: "r - - - - - - - - - - - | - - - - - - - - - - - .", oct: 2, gain: 0.35 },
      { inst: "triangle", p: ". . . . . . . . o? . . . | . . . . . . . . . . . .", gain: 0.2, pan: 0.35, rev: 0.5 },
    ],
  },
  {
    id: "space-star-sequencer",
    mood: "space",
    name: "Star Sequencer",
    description: "Berlin-school space sequencer in 5/4: an echoing bass sequence moves through F sharp, D and E while a gliding synth lead floats on top every other phrase, over a slow 808 pulse. F sharp minor, 118 BPM.",
    bpm: 118,
    level: 0.81, // loudness trim, measured in the music lab
    barBeats: 5,
    chords: "F#m D E F#m",
    chordBars: 2,
    fx: { reverb: 4, delay: { steps: 3, feedback: 0.5, pingpong: true } },
    tracks: [
      {
        inst: "bass",
        p: "F#2 . F#3 . C#3 . F#2 . G#3 . F#2 . E3 . C#3 . B2 . C#3 . | F#2 . F#3 . C#3 . F#2 . G#3 . F#2 . E3 . C#3 . B2 . C#3 . | D2 . D3 . A2 . D2 . E3 . D2 . C#3 . A2 . F#2 . A2 . | D2 . D3 . A2 . D2 . E3 . D2 . C#3 . A2 . F#2 . A2 . | E2 . E3 . B2 . E2 . F#3 . E2 . D3 . B2 . G#2 . B2 . | E2 . E3 . B2 . E2 . F#3 . E2 . D3 . B2 . G#2 . B2 . | F#2 . F#3 . C#3 . F#2 . A3 . F#2 . G#3 . E3 . C#3 . B2 . | F#2 . F#3 . C#3 . F#2 . G#3 . F#2 . E3 . C#3 . B2 . C#3 .",
        gain: 0.45,
        dly: 0.4,
      },
      {
        inst: "lead",
        p: "C#5 - - - - - - - - - - - - - - - - - - - | B4 - - - - - - - A4 - - - - - - - - - - - | F#4 - - - - - - - - - - - - - - - . . . . | . . . . . . . . A4 - - - B4 - - - C#5 - - - | E5 - - - - - - - - - - - D5 - - - - - - - | C#5 - - - - - - - - - - - B4 - - - - - - - | C#5 - - - - - - - - - - - - - - - - - - - | . . . . . . . . . . . . . . . . . . . .",
        gain: 0.35,
        rev: 0.4,
        dly: 0.3,
        every: [16, 8, 9, 10, 11, 12, 13, 14, 15],
      },
      { inst: "pad", p: "c - - - - - - - - - - - - - - - - - - - | - - - - - - - - - - - - - - - - - - - .", oct: 3, gain: 0.28, rev: 0.5 },
      { inst: "kick808", p: "X . . . . . . . . . . . x . . . . . . .", gain: 0.75 },
      { inst: "hat", p: ". . x . . . x . . . x . . . x . . . x .", gain: 0.15, pan: 0.3 },
    ],
  },
]

export const SONGS: Song[] = [...PICKS.map(fromLegacy), ...NEW_SONGS]
/** Older name, kept for existing imports. */
export const STYLES = SONGS
export const songById = (id: string | undefined) => SONGS.find(s => s.id === id) ?? SONGS[0]
export const styleById = songById
