// One short's tap-through player: card navigation, progress bars, the animation loop, the quiz,
// pause, auto-advance, and the side buttons (auto, captions, music). The viewer
// (viewer.ts) creates one Player per short and activates only the short on screen.
import { FocusBeat } from "./music"
import { Narrator, type VoiceState } from "./narration"

const HOLD_MS = 3000 // pause on the finished picture before it replays
const FADE_MS = 600 // figure fade-out (0.5 s transition + a small margin)
const AUTO_GAP_MS = 2500 // pause after the narration ends before auto-advancing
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
  private loopId = 0
  private deck: HTMLElement
  private segs: HTMLElement[]
  private narrator: Narrator
  private autoTimer: ReturnType<typeof setTimeout> | undefined
  private narrationDone = false
  private needsNarration = true
  // While a button-driven scroll is in flight, ignore the cards it passes over.
  private target = -1
  private targetTimer: ReturnType<typeof setTimeout> | undefined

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
      this.scheduleAuto(AUTO_GAP_MS)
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
    this.loopId++
    clearTimeout(this.autoTimer)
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
    if (!this.narrator.speak(this.cur)) this.scheduleSilentAuto()
  }

  holdForGuide() {
    clearTimeout(this.autoTimer)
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
      this.loopId++ // stop the figure loop where it is
      this.narrator.pause()
      this.shared.music.stop()
    } else {
      this.watch(this.cur)
      if (this.needsNarration) this.speakCurrent()
      else this.narrator.resume()
      if (this.shared.music.on && this.shared.activated && !this.shared.guideOpen) this.shared.music.start()
      if (this.narrationDone) this.scheduleAuto(AUTO_GAP_MS)
    }
    this.opts.onPauseChange?.(paused)
  }

  /* Play the card's animation; when every animation on the figure has finished,
     hold, fade the figure out, and play it again. Only the figure loops. */
  private play(i: number) {
    const card = this.cards[i]
    const fig = card.querySelector<HTMLElement>(".fig")
    this.cards.forEach(c => c.classList.remove("on"))
    void card.offsetWidth // restart CSS animations
    card.classList.add("on")
    fig?.classList.remove("out")
    this.watch(i)
  }

  private watch(i: number) {
    const id = ++this.loopId
    const fig = this.cards[i]?.querySelector<HTMLElement>(".fig")
    if (!fig || this.shared.reduced || !fig.getAnimations) return
    const running = fig.getAnimations({ subtree: true })
    Promise.all(running.map(a => a.finished.catch(() => {}))).then(() => {
      if (id !== this.loopId) return
      setTimeout(() => {
        if (id !== this.loopId) return
        fig.classList.add("out")
        setTimeout(() => {
          if (id === this.loopId) this.play(i)
        }, FADE_MS)
      }, HOLD_MS)
    })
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
    this.needsNarration = true
    this.narrationDone = false
    this.speakCurrent()
    this.segs.forEach((s, j) => s.classList.toggle("done", j <= i))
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
      this.scheduleAuto(Math.max(seconds * 1000, 1500) + AUTO_GAP_MS)
    })
  }

  private scheduleAuto(ms: number) {
    clearTimeout(this.autoTimer)
    if (!this.active || this.paused || !this.shared.autoCards || this.shared.guideOpen) return
    const card = this.cards[this.cur]
    if (card?.querySelector(".quiz")) return // let the reader answer
    const at = this.cur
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
      if (this.narrationDone) this.scheduleAuto(AUTO_GAP_MS)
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
        }),
      )
    })
  }
}
