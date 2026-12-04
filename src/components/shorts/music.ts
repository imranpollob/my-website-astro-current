// Generated background music: a focus beat around 100 BPM in A minor (Web Audio).
// Kick, clap, hats, saw bass, square-wave arpeggio, a pad ducked under the kick, and a compressor.

const BPM = 100
const S16 = 60 / BPM / 4 // one sixteenth note, in seconds

const PROGRESSION = [
  { root: 110, arp: [440, 523.25, 659.25, 523.25, 880, 659.25, 523.25, 659.25], pad: [220, 261.63, 329.63] },
  { root: 87.31, arp: [349.23, 440, 523.25, 440, 698.46, 523.25, 440, 523.25], pad: [174.61, 220, 261.63] },
  { root: 130.81, arp: [392, 523.25, 659.25, 523.25, 783.99, 659.25, 523.25, 659.25], pad: [261.63, 329.63, 392] },
  { root: 98, arp: [392, 493.88, 587.33, 493.88, 783.99, 587.33, 493.88, 587.33], pad: [196, 246.94, 293.66] },
]

const FULL = 0.55 // normal music volume
const DUCKED = 0.14 // volume while narration speaks

type Graph = { ac: AudioContext; master: GainNode; padBus: GainNode; noise: AudioBuffer }

export class FocusBeat {
  on = true
  private g: Graph | null = null
  private timer: ReturnType<typeof setInterval> | null = null
  private nextT = 0
  private step = 0

  get playing() {
    return this.g !== null && this.timer !== null
  }

  start() {
    if (!this.on) return
    try {
      const g = (this.g ??= this.build())
      if (g.ac.state === "suspended") void g.ac.resume()
      this.ramp(FULL, 1.2)
      if (!this.timer) {
        this.nextT = g.ac.currentTime + 0.08
        this.timer = setInterval(() => this.tick(), 25)
      }
    } catch {
      // Web Audio unavailable: stay silent.
    }
  }

  stop() {
    if (!this.g) return
    this.ramp(0, 0.4)
    if (this.timer) clearInterval(this.timer)
    this.timer = null
  }

  /** Quieter while narration speaks. */
  duck(on: boolean) {
    if (this.playing) this.ramp(on ? DUCKED : FULL, 0.3)
  }

  private build(): Graph {
    const Ctx = window.AudioContext ?? (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext
    const ac = new Ctx()
    const comp = ac.createDynamicsCompressor()
    comp.threshold.value = -18
    comp.ratio.value = 4
    comp.attack.value = 0.005
    comp.release.value = 0.2
    const master = ac.createGain()
    master.gain.value = 0
    const padBus = ac.createGain()
    padBus.connect(master)
    master.connect(comp)
    comp.connect(ac.destination)
    const noise = ac.createBuffer(1, ac.sampleRate, ac.sampleRate)
    const data = noise.getChannelData(0)
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1
    return { ac, master, padBus, noise }
  }

  private ramp(value: number, seconds: number) {
    if (!this.g) return
    const { ac, master } = this.g
    const t = ac.currentTime
    master.gain.cancelScheduledValues(t)
    master.gain.setValueAtTime(master.gain.value, t)
    master.gain.linearRampToValueAtTime(value, t + seconds)
  }

  private env(gain: GainNode, t: number, attack: number, peak: number, decay: number) {
    gain.gain.setValueAtTime(0.0001, t)
    gain.gain.linearRampToValueAtTime(peak, t + attack)
    gain.gain.exponentialRampToValueAtTime(0.0001, t + attack + decay)
  }

  private osc(type: OscillatorType, freq: number, t: number, dur: number, peak: number, dest: AudioNode, cutoff?: number, attack = 0.005) {
    const { ac } = this.g!
    const o = ac.createOscillator()
    const gain = ac.createGain()
    o.type = type
    o.frequency.value = freq
    let out: AudioNode = gain
    if (cutoff) {
      const lp = ac.createBiquadFilter()
      lp.type = "lowpass"
      lp.frequency.value = cutoff
      lp.Q.value = 4
      gain.connect(lp)
      out = lp
    }
    o.connect(gain)
    out.connect(dest)
    this.env(gain, t, attack, peak, dur)
    o.start(t)
    o.stop(t + attack + dur + 0.05)
  }

  private kick(t: number) {
    const { ac, master, padBus } = this.g!
    const o = ac.createOscillator()
    const gain = ac.createGain()
    o.frequency.setValueAtTime(150, t)
    o.frequency.exponentialRampToValueAtTime(42, t + 0.18)
    o.connect(gain)
    gain.connect(master)
    this.env(gain, t, 0.003, 1, 0.38)
    o.start(t)
    o.stop(t + 0.45)
    // Duck the pad under each kick.
    padBus.gain.cancelScheduledValues(t)
    padBus.gain.setValueAtTime(0.25, t)
    padBus.gain.linearRampToValueAtTime(1, t + 0.32)
  }

  private hit(t: number, type: BiquadFilterType, freq: number, peak: number, decay: number) {
    const { ac, master, noise } = this.g!
    const src = ac.createBufferSource()
    const filter = ac.createBiquadFilter()
    const gain = ac.createGain()
    src.buffer = noise
    filter.type = type
    filter.frequency.value = freq
    src.connect(filter)
    filter.connect(gain)
    gain.connect(master)
    this.env(gain, t, 0.002, peak, decay)
    src.start(t)
    src.stop(t + decay + 0.05)
  }

  private tick() {
    const { ac, padBus, master } = this.g!
    while (this.nextT < ac.currentTime + 0.15) {
      const t = this.nextT
      const s = this.step % 16
      const chord = PROGRESSION[Math.floor(this.step / 16) % 4]
      const second = Math.floor(this.step / 64) % 2 === 1
      if (s % 4 === 0 || s === 10) this.kick(t)
      if (s === 4 || s === 12) this.hit(t, "bandpass", 1800, 0.45, 0.18)
      if (s % 2 === 0) this.hit(t, "highpass", 7500, s % 4 === 2 ? 0.16 : 0.08, 0.05)
      if (second && s % 2 === 1) this.hit(t, "highpass", 9000, 0.05, 0.03)
      if ([0, 3, 6, 8, 11, 14].includes(s)) this.osc("sawtooth", s === 14 ? chord.root * 2 : chord.root, t, S16 * 1.6, 0.28, master, 420)
      this.osc("square", chord.arp[s % 8], t, S16 * 0.9, second ? 0.05 : 0.035, padBus, 2600)
      if (s === 0)
        for (const f of chord.pad) {
          this.osc("sawtooth", f, t, S16 * 15, 0.03, padBus, 900, 0.25)
          this.osc("sawtooth", f * 1.006, t, S16 * 15, 0.02, padBus, 900, 0.25)
        }
      this.nextT += S16
      this.step++
    }
  }
}
