// One short's tap-through player: card navigation, progress bars, the animation loop, the quiz,
// and the replay / captions / music buttons. The viewer (viewer.ts) creates one Player per short
// and activates only the short on screen.
import { FocusBeat } from "./music"
import { Narrator, type VoiceState } from "./narration"

const HOLD_MS = 3000 // pause on the finished picture before it replays
const FADE_MS = 600 // figure fade-out (0.5 s transition + a small margin)

/** State shared by every short on the page, so music and the CC setting carry over between shorts. */
export type Shared = VoiceState & { music: FocusBeat; reduced: boolean }

export function createShared(): Shared {
  const audio = new Audio()
  audio.preload = "auto"
  return {
    music: new FocusBeat(),
    audio,
    voiceOn: true,
    activated: false,
    reduced: matchMedia("(prefers-reduced-motion: reduce)").matches,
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
  onCardChange?: (index: number) => void
}

export class Player {
  readonly cards: HTMLElement[]
  cur = -1
  private active = false
  private loopId = 0
  private deck: HTMLElement
  private segs: HTMLElement[]
  private counter: HTMLElement
  private narrator: Narrator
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
    this.counter = root.querySelector<HTMLElement>("[data-counter]")!
    const slug = root.dataset.slug
    this.narrator = new Narrator(this.cards, shared, slug ? `/shorts/${slug}/audio/` : null, speaking =>
      shared.music.duck(speaking),
    )
    this.bind()
  }

  get last() {
    return this.cards.length - 1
  }

  /** Start playing this short, at `card` or wherever the reader left it. */
  activate(card?: number) {
    this.active = true
    this.syncToggles()
    const start = card ?? Math.max(this.cur, 0)
    if (card !== undefined || this.cur < 0) this.deck.scrollTo({ left: start * this.deck.clientWidth })
    this.cur = -1
    this.set(start)
  }

  deactivate() {
    this.active = false
    this.loopId++
    this.cards.forEach(c => c.classList.remove("on"))
    this.narrator.stop()
  }

  /** Read the current card aloud (used right after the reader's first tap). */
  speakCurrent() {
    if (this.active) this.narrator.speak(this.cur)
  }

  go(i: number, smooth = true) {
    i = Math.max(0, Math.min(this.last, i))
    this.target = i
    clearTimeout(this.targetTimer)
    this.targetTimer = setTimeout(() => (this.target = -1), 1000)
    this.deck.scrollTo({ left: i * this.deck.clientWidth, behavior: smooth && !this.shared.reduced ? "smooth" : "auto" })
    this.set(i)
  }

  resnap() {
    this.deck.scrollTo({ left: Math.max(this.cur, 0) * this.deck.clientWidth })
  }

  /* Play the card's animation; when every animation on the figure has finished,
     hold, fade the figure out, and play it again. Only the figure loops. */
  private play(i: number) {
    const id = ++this.loopId
    const card = this.cards[i]
    const fig = card.querySelector<HTMLElement>(".fig")
    this.cards.forEach(c => c.classList.remove("on"))
    void card.offsetWidth // restart CSS animations
    card.classList.add("on")
    if (!fig) return
    fig.classList.remove("out")
    if (this.shared.reduced || !fig.getAnimations) return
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
    this.cur = i
    this.play(i)
    this.narrator.speak(i)
    this.segs.forEach((s, j) => s.classList.toggle("done", j <= i))
    this.counter.textContent = `${i + 1} / ${this.cards.length}`
    this.opts.onCardChange?.(i)
  }

  private syncToggles() {
    this.button("cc")?.setAttribute("aria-pressed", String(this.shared.voiceOn))
    this.button("music")?.setAttribute("aria-pressed", String(this.shared.music.on))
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

    // Tap the right 70% to go forward, the left 30% to go back. The last card stays put.
    this.deck.addEventListener("click", e => {
      if ((e.target as Element).closest("button,a")) return
      const r = this.deck.getBoundingClientRect()
      this.go(e.clientX - r.left < r.width * 0.3 ? this.cur - 1 : this.cur + 1)
    })
    // Progress bars double as a jump-to-card control.
    this.root.querySelectorAll<HTMLButtonElement>("[data-segs] > button").forEach((b, i) =>
      b.addEventListener("click", () => this.go(i)),
    )
    this.button("prev")?.addEventListener("click", () => this.go(this.cur - 1))
    this.button("next")?.addEventListener("click", () => this.go(this.cur + 1))
    this.button("again")?.addEventListener("click", () => this.go(0))
    this.button("replay")?.addEventListener("click", () => {
      this.play(this.cur)
      this.narrator.speak(this.cur)
    })

    this.button("cc")?.addEventListener("click", () => {
      this.shared.voiceOn = !this.shared.voiceOn
      this.syncToggles()
      if (this.shared.voiceOn) this.narrator.speak(this.cur)
      else this.narrator.stop()
    })
    this.button("music")?.addEventListener("click", () => {
      const music = this.shared.music
      music.on = !music.on
      this.syncToggles()
      if (music.on) music.start()
      else music.stop()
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
