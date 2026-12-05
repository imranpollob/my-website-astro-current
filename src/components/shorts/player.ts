// One short's tap-through player: card navigation, progress bars, the figure animation, the quiz,
// pause, auto-advance, and the side buttons (auto, captions, music). The viewer
// (viewer.ts) creates one Player per short and activates only the short on screen.
import { FocusBeat } from "./music"
import { Narrator, type VoiceState } from "./narration"

const AUTO_GAP_MS = 3000 // pause after the narration ends before auto-advancing
const QUIZ_GAP_MS = 10000 // longer pause on the quiz, so the reader can answer
const DEFAULT_MUSIC = "focus"

/** State shared by every short on the page, so settings carry over between shorts. */
export type Shared = VoiceState & {
  music: FocusBeat
  reduced: boolean
  autoCards: boolean // advance through cards and shorts when the narration ends
  guideOpen: boolean
  justActivated: boolean // the tap that switched sound on: it starts the short, it doesn't pause it
}

const PREFS_KEY = "shorts-prefs"
type Prefs = { voiceOn: boolean; musicOn: boolean; autoCards: boolean }

function loadPrefs(): Partial<Prefs> {
  try {
    return JSON.parse(localStorage.getItem(PREFS_KEY) ?? "{}") as Partial<Prefs>
  } catch {
    return {}
  }
}

export function savePrefs(s: Shared) {
  try {
    const prefs: Prefs = { voiceOn: s.voiceOn, musicOn: s.music.on, autoCards: s.autoCards }
    localStorage.setItem(PREFS_KEY, JSON.stringify(prefs))
  } catch {
    /* private mode: settings just aren't remembered */
  }
}

export function createShared(): Shared {
  const audio = new Audio()
  audio.preload = "auto"
  const prefs = loadPrefs()
  const music = new FocusBeat()
  music.on = prefs.musicOn ?? true
  return {
    music,
    audio,
    voiceOn: prefs.voiceOn ?? true,
    activated: false,
    reduced: matchMedia("(prefers-reduced-motion: reduce)").matches,
    autoCards: prefs.autoCards ?? true,
    guideOpen: false,
    justActivated: false,
  }
}

// A silent clip played on the reader's first tap. Some phones (iOS) only let an audio element play
// later, without a tap, if it has already played once from a tap.
const SILENCE = "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA="
export function unlockAudio(shared: Shared) {
  if (shared.audio.src) return
  shared.audio.src = SILENCE
  shared.audio.play().catch(() => {})
}

type Options = {
  /** Called when the visible card changes while this short is active. */
  onCardChange?: (index: number, previous: number) => void
  onPauseChange?: (paused: boolean) => void
  /** Returns true when a tap beyond the first or last card opens an adjacent short. */
  onEdgeTap?: (direction: -1 | 1) => boolean
  /** Called when the last card has finished with Auto on. */
  onFinished?: () => void
}

export class Player {
  readonly cards: HTMLElement[]
  cur = -1
  paused = false
  private active = false
  private deck: HTMLElement
  private segs: HTMLElement[]
  private narrator: Narrator
  private autoTimer: ReturnType<typeof setTimeout> | undefined
  private narrationDone = false
  private needsNarration = true
  // While a button-driven scroll is in flight, ignore the cards it passes over.
  private target = -1
  private targetTimer: ReturnType<typeof setTimeout> | undefined
  // The current card's progress bar fills from fillFrom (at fillAt) to fillTo over fillMs.
  private fillFrom = 0
  private fillTo = 0
  private fillAt = 0
  private fillMs = 1
  private fillRunning = false
  private fillFrame = 0
  private fillLeft = -1 // ms of filling left when paused, or -1

  constructor(
    readonly root: HTMLElement,
    private shared: Shared,
    private opts: Options = {},
  ) {
    this.deck = root.querySelector<HTMLElement>("[data-deck]")!
    this.cards = [...this.deck.querySelectorAll<HTMLElement>(":scope > .story-card")]
    this.segs = [...root.querySelectorAll<HTMLElement>("[data-segs] i")]
    const audio = root.dataset.audio
    this.narrator = new Narrator(this.cards, shared, audio ? `/shorts/${audio}/audio/` : null, speaking =>
      shared.music.duck(speaking),
    )
    this.narrator.onDone = () => {
      this.narrationDone = true
      this.scheduleAuto(this.gap())
    }
    this.bind()
  }

  get last() {
    return this.cards.length - 1
  }

  /** Start playing this short, at `card` or wherever the reader left it. */
  activate(card?: number) {
    this.active = true
    this.syncToggles()
    // Each short can name its background music.
    const music = this.root.dataset.music || DEFAULT_MUSIC
    if (this.shared.music.styleId !== music) this.shared.music.setStyle(music)
    const start = card ?? Math.max(this.cur, 0)
    if (card !== undefined || this.cur < 0) this.deck.scrollTo({ left: start * this.deck.clientWidth })
    this.cur = -1
    this.set(start)
  }

  deactivate() {
    this.active = false
    clearTimeout(this.autoTimer)
    this.stopFill()
    this.setPaused(false)
    this.cards.forEach(c => c.classList.remove("on"))
    this.narrator.stop()
  }

  /** Read the current card aloud (used right after the reader's first tap). */
  speakCurrent() {
    if (!this.active || this.paused || this.shared.guideOpen || !this.shared.activated) return
    clearTimeout(this.autoTimer) // narration (re)starts: wait for it to finish before auto-advancing
    this.needsNarration = false
    this.narrationDone = false
    if (this.narrator.speak(this.cur)) this.fillToNarrationEnd()
    else this.scheduleSilentAuto()
  }

  holdForGuide() {
    clearTimeout(this.autoTimer)
    this.stopFill()
    if (!this.paused) {
      this.needsNarration = true
      this.narrator.stop()
    }
  }

  go(i: number, smooth = true) {
    i = Math.max(0, Math.min(this.last, i))
    if (i === this.cur && this.paused) this.togglePause() // tapping on while paused resumes
    this.target = i
    clearTimeout(this.targetTimer)
    this.targetTimer = setTimeout(() => (this.target = -1), 1000)
    this.deck.scrollTo({ left: i * this.deck.clientWidth, behavior: smooth && !this.shared.reduced ? "smooth" : "auto" })
    this.set(i)
  }

  resnap() {
    this.deck.scrollTo({ left: Math.max(this.cur, 0) * this.deck.clientWidth })
  }

  togglePause() {
    this.setPaused(!this.paused)
  }

  private setPaused(paused: boolean) {
    if (paused === this.paused) return
    this.paused = paused
    this.root.classList.toggle("paused", paused)
    if (!this.active) return
    if (paused) {
      clearTimeout(this.autoTimer)
      this.fillLeft = this.fillRunning ? Math.max(0, this.fillAt + this.fillMs - performance.now()) : -1
      this.stopFill()
      this.narrator.pause()
      this.shared.music.stop()
    } else {
      if (this.fillLeft >= 0) this.startFill(this.fillTo, this.fillLeft)
      if (this.needsNarration) this.speakCurrent()
      else this.narrator.resume()
      if (this.shared.music.on && this.shared.activated && !this.shared.guideOpen) this.shared.music.start()
      if (this.narrationDone) this.scheduleAuto(this.gap())
    }
    this.opts.onPauseChange?.(paused)
  }

  /* Play the card's animation once from the start. The finished picture then stays,
     so the reader can study it without it fading or replaying. */
  private play(i: number) {
    const card = this.cards[i]
    this.cards.forEach(c => c.classList.remove("on"))
    void card.offsetWidth // restart CSS animations
    card.classList.add("on")
  }

  private set(i: number) {
    if (i === this.cur || !this.active) return
    const previous = this.cur
    this.cur = i
    clearTimeout(this.autoTimer)
    if (this.paused) {
      // Moving to another card ends the pause (its narration and figure start fresh).
      this.paused = false
      this.root.classList.remove("paused")
      if (this.shared.music.on && this.shared.activated && !this.shared.guideOpen) this.shared.music.start()
      this.opts.onPauseChange?.(false)
    }
    this.play(i)
    this.resetFill()
    this.needsNarration = true
    this.narrationDone = false
    this.speakCurrent()
    this.opts.onCardChange?.(i, previous)
  }

  /** Without narration (voice off), wait as long as the narration would have taken, then advance. */
  private scheduleSilentAuto() {
    if (!this.shared.activated || this.shared.guideOpen) return
    clearTimeout(this.autoTimer)
    const at = this.cur
    this.narrator.duration(at).then(seconds => {
      if (this.cur !== at || !this.active || this.shared.voiceOn) return
      this.narrationDone = true
      this.scheduleAuto(Math.max(seconds * 1000, 1500) + this.gap())
    })
  }

  /* Progress bars. Earlier cards are full. With auto mode on, the current card's bar fills
     over the time it will stay: up to the narration's expected end, then the rest over the
     gap once the real timer is set. With auto mode off it is simply full. */
  private resetFill() {
    this.stopFill()
    this.fillFrom = this.fillTo = 0
    this.fillLeft = -1
    this.segs.forEach((s, j) => {
      s.classList.toggle("done", j < this.cur || (j === this.cur && !this.shared.autoCards))
      const bar = s.querySelector<HTMLElement>("b")
      if (bar) bar.style.cssText = ""
    })
    this.drawFill()
  }

  private fillNow() {
    if (!this.fillRunning) return this.fillFrom
    const t = Math.min(1, (performance.now() - this.fillAt) / this.fillMs)
    return this.fillFrom + (this.fillTo - this.fillFrom) * t
  }

  private startFill(to: number, ms: number) {
    if (!this.active || !this.shared.autoCards) return
    const from = this.fillNow()
    this.stopFill()
    this.fillFrom = from
    this.fillTo = Math.max(to, from)
    this.fillAt = performance.now()
    this.fillMs = Math.max(ms, 1)
    this.fillRunning = true
    const tick = () => {
      this.drawFill()
      if (this.fillRunning && this.fillNow() < this.fillTo) this.fillFrame = requestAnimationFrame(tick)
    }
    tick()
  }

  private stopFill() {
    this.fillFrom = this.fillNow()
    this.fillRunning = false
    cancelAnimationFrame(this.fillFrame)
  }

  private drawFill() {
    const bar = this.segs[this.cur]?.querySelector<HTMLElement>("b")
    if (!bar || !this.shared.autoCards) return
    bar.style.transition = "none"
    bar.style.width = `${this.fillNow() * 100}%`
  }

  /** While the narration plays, fill toward the point where it is expected to end. */
  private fillToNarrationEnd() {
    const at = this.cur
    this.narrator.duration(at).then(seconds => {
      if (this.cur !== at || !this.active || this.paused || this.narrationDone) return
      const speech = Math.max(seconds * 1000, 1500)
      const end = speech / (speech + this.gap())
      this.startFill(end, speech * Math.max(0, 1 - this.fillNow() / end))
    })
  }

  /** How long to wait after the narration ends before moving on. */
  private gap() {
    return this.cards[this.cur]?.querySelector(".quiz") ? QUIZ_GAP_MS : AUTO_GAP_MS
  }

  private scheduleAuto(ms: number) {
    clearTimeout(this.autoTimer)
    if (!this.active || this.paused || !this.shared.autoCards || this.shared.guideOpen) return
    const at = this.cur
    this.startFill(1, ms)
    this.autoTimer = setTimeout(() => {
      if (!this.active || this.paused || this.cur !== at) return
      if (at < this.last) this.go(at + 1)
      else this.opts.onFinished?.()
    }, ms)
  }

  private syncToggles() {
    this.button("cc")?.setAttribute("aria-pressed", String(this.shared.voiceOn))
    this.button("music")?.setAttribute("aria-pressed", String(this.shared.music.on))
    this.button("auto")?.setAttribute("aria-pressed", String(this.shared.autoCards))
  }

  private button(action: string) {
    return this.root.querySelector<HTMLButtonElement>(`[data-action="${action}"]`)
  }

  private bind() {
    const observer = new IntersectionObserver(
      entries => {
        if (!this.active) return
        for (const e of entries) {
          if (!e.isIntersecting) continue
          const i = this.cards.indexOf(e.target as HTMLElement)
          if (this.target !== -1 && i !== this.target) continue
          if (i === this.target) this.target = -1
          this.set(i)
        }
      },
      { root: this.deck, threshold: 0.6 },
    )
    this.cards.forEach(c => observer.observe(c))

    // Three tap zones: left third goes back, middle pauses, right third goes forward.
    this.deck.addEventListener("click", e => {
      if ((e.target as Element).closest("button,a")) return
      const r = this.deck.getBoundingClientRect()
      const x = (e.clientX - r.left) / r.width
      if (x < 1 / 3) {
        if (this.cur !== 0 || !this.opts.onEdgeTap?.(-1)) this.go(this.cur - 1)
      } else if (x > 2 / 3) {
        if (this.cur !== this.last || !this.opts.onEdgeTap?.(1)) this.go(this.cur + 1)
      } else if (this.shared.justActivated) this.shared.justActivated = false
      else this.togglePause()
    })
    // Progress bars double as a jump-to-card control.
    this.root.querySelectorAll<HTMLButtonElement>("[data-segs] > button").forEach((b, i) =>
      b.addEventListener("click", () => this.go(i)),
    )
    this.button("again")?.addEventListener("click", () => this.go(0))

    const toggle = (action: string, flip: () => void) =>
      this.button(action)?.addEventListener("click", () => {
        flip()
        this.syncToggles()
        savePrefs(this.shared)
      })
    toggle("cc", () => {
      this.shared.voiceOn = !this.shared.voiceOn
      if (this.paused) return
      if (this.shared.voiceOn) this.speakCurrent()
      else {
        this.narrator.stop()
        this.scheduleSilentAuto()
      }
    })
    toggle("music", () => {
      const music = this.shared.music
      music.on = !music.on
      if (music.on && !this.paused) music.start()
      else music.stop()
    })
    toggle("auto", () => {
      this.shared.autoCards = !this.shared.autoCards
      this.resetFill()
      if (this.narrationDone) this.scheduleAuto(this.gap())
      else if (!this.paused) this.fillToNarrationEnd()
    })

    // Quiz: instant feedback.
    this.root.querySelectorAll<HTMLElement>(".q").forEach(q => {
      const options = [...q.querySelectorAll<HTMLButtonElement>("button")]
      const feedback = q.querySelector<HTMLElement>(".fb")!
      options.forEach(b =>
        b.addEventListener("click", () => {
          const right = b.dataset.v === q.dataset.a
          options.forEach(x => x.classList.remove("ok", "no"))
          b.classList.add(right ? "ok" : "no")
          feedback.textContent = (right ? "Correct. " : "Not quite. ") + q.dataset.why
          if (this.narrationDone) this.scheduleAuto(this.gap()) // time to read the answer
        }),
      )
    })
  }
}
