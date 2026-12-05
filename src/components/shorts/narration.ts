// Narration and captions: each card is read aloud and the spoken word is highlighted.
// Recorded voice first: public/shorts/<slug>/audio/ (made by `npm run narrate`), with exact word
// timings. If a card has no recording, or its text changed since recording, the browser voice reads it.
import { say } from "./pronunciation"

type Word = { el: HTMLElement; at: number; len: number }
type Script = { words: Word[]; text: string; display: string }
type RecordedCard = { file: string; text: string; words: [number, number][] }
type Manifest = { cards: RecordedCard[] }

// Text that is shown but not read aloud. Keep in sync with card_blocks() in scripts/narrate.py.
const SKIP = ".lbl,.fb,.src,.hint,.next-hint"

/** Wrap every word of a card in <span class="w"> and build the text the voice will read. */
function buildScript(card: HTMLElement): Script {
  const words: Word[] = []
  let text = ""
  const blocks = [...card.querySelectorAll<HTMLElement>("h1,h2,h3,p")].filter(el => !el.matches(SKIP))
  for (const block of blocks) {
    const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT)
    const nodes: Text[] = []
    while (walker.nextNode()) nodes.push(walker.currentNode as Text)
    for (const node of nodes) {
      const frag = document.createDocumentFragment()
      for (const part of (node.textContent ?? "").split(/(\s+)/)) {
        if (!part) continue
        if (/^\s+$/.test(part)) {
          frag.appendChild(document.createTextNode(part))
          continue
        }
        const span = document.createElement("span")
        span.className = "w"
        span.textContent = part
        frag.appendChild(span)
        const spoken = say(part)
        if (spoken.trim()) {
          words.push({ el: span, at: text.length, len: spoken.length })
          text += spoken + " "
        }
      }
      node.replaceWith(frag)
    }
    // Pause between blocks, e.g. after a title with no period.
    if (!/[.?!:]\s*$/.test(text)) text = text.trimEnd() + ". "
  }
  return { words, text, display: words.map(w => w.el.textContent).join(" ") }
}

const PREFERRED = /natural|aria|jenny|guy|samantha|google us english|daniel/i
const HIGHLIGHT_TAIL = 0.15 // keep a word lit briefly after it ends, so the highlight doesn't flicker

/** Shared by every short on the page. */
export type VoiceState = {
  voiceOn: boolean // the CC toggle
  activated: boolean // the reader has tapped, so the browser allows sound
  audio: HTMLAudioElement // one element for every recording, unlocked by the first tap (iOS)
}

export class Narrator {
  private scripts: Script[]
  private syn: SpeechSynthesis | null = "speechSynthesis" in window ? window.speechSynthesis : null
  private voice: SpeechSynthesisVoice | null = null
  private utt: SpeechSynthesisUtterance | null = null
  private wordTimer: ReturnType<typeof setTimeout> | undefined
  private frame = 0
  private run = 0 // increases on every speak/stop, so stale callbacks can tell they're stale
  private lit: HTMLElement | null = null
  private manifest: Promise<Manifest | null> | null = null
  private resumeFn: (() => void) | null = null // restarts playback after a pause
  private speaking = false
  /** Called when a card's narration finishes on its own (not when stopped). */
  onDone: (() => void) | null = null

  constructor(
    cards: HTMLElement[],
    private state: VoiceState,
    private audioBase: string | null,
    private onSpeaking: (speaking: boolean) => void,
  ) {
    this.scripts = cards.map(buildScript)
    if (this.syn) {
      this.pickVoice()
      this.syn.addEventListener("voiceschanged", () => this.pickVoice())
    }
  }

  /** Returns false when nothing will be read (CC off, no tap yet, or an empty card). */
  speak(i: number): boolean {
    this.stop()
    const script = this.scripts[i]
    // Browsers only allow sound after a user gesture, so nothing plays before the first tap.
    if (!this.state.voiceOn || !this.state.activated || !script?.words.length) return false
    const run = this.run
    this.recordings().then(manifest => {
      if (run !== this.run) return
      const card = manifest?.cards[i]
      if (card && card.text === script.display && card.words.length === script.words.length) this.playRecorded(card, script, run)
      else this.speakWithBrowser(script, run)
    })
    return true
  }

  /** Number of narrated words on a card (used to time auto-advance when there is no narration). */
  wordCount(i: number) {
    return this.scripts[i]?.words.length ?? 0
  }

  /** How long the card's narration lasts in seconds: exact from the recording, else estimated. */
  async duration(i: number): Promise<number> {
    const script = this.scripts[i]
    if (!script?.words.length) return 0
    const card = (await this.recordings())?.cards[i]
    if (card && card.text === script.display && card.words.length) return card.words[card.words.length - 1][1] + 0.3
    return script.words.length * 0.42 + 0.8
  }

  pause() {
    clearTimeout(this.wordTimer)
    cancelAnimationFrame(this.frame)
    const { audio } = this.state
    if (!audio.paused) audio.pause()
    if (this.syn?.speaking) this.syn.pause()
    if (this.speaking) this.onSpeaking(false)
  }

  resume() {
    if (this.resumeFn) this.resumeFn()
    else if (this.syn?.paused) this.syn.resume()
    if (this.speaking) this.onSpeaking(true)
  }

  stop() {
    this.run++
    clearTimeout(this.wordTimer)
    cancelAnimationFrame(this.frame)
    this.utt = null
    this.resumeFn = null
    this.speaking = false
    this.syn?.cancel()
    const { audio } = this.state
    if (!audio.paused) audio.pause()
    this.highlight(null)
    this.onSpeaking(false)
  }

  private recordings() {
    this.manifest ??= this.audioBase
      ? fetch(this.audioBase + "manifest.json")
          .then(r => (r.ok ? (r.json() as Promise<Manifest>) : null))
          .catch(() => null)
      : Promise.resolve(null)
    return this.manifest
  }

  private playRecorded(card: RecordedCard, script: Script, run: number) {
    const { audio } = this.state
    audio.src = this.audioBase + card.file
    audio.onended = () => {
      if (run !== this.run) return
      cancelAnimationFrame(this.frame)
      this.highlight(null)
      this.speaking = false
      this.resumeFn = null
      this.onSpeaking(false)
      this.onDone?.()
    }
    // Light the word whose recorded time span contains the playback position.
    const follow = () => {
      if (run !== this.run) return
      const t = audio.currentTime
      let k = -1
      for (let j = 0; j < card.words.length; j++) if (card.words[j][0] <= t) k = j
      this.highlight(k >= 0 && t <= card.words[k][1] + HIGHLIGHT_TAIL ? script.words[k].el : null)
      this.frame = requestAnimationFrame(follow)
    }
    this.resumeFn = () => {
      audio.play().then(() => {
        if (run === this.run) follow()
      }, () => {})
    }
    audio
      .play()
      .then(() => {
        if (run !== this.run) return
        this.speaking = true
        this.onSpeaking(true)
        follow()
      })
      .catch(() => {
        if (run === this.run) this.speakWithBrowser(script, run) // e.g. the file failed to load
      })
  }

  private speakWithBrowser(script: Script, run: number) {
    const syn = this.syn
    if (!syn) return
    const u = new SpeechSynthesisUtterance(script.text)
    this.utt = u
    if (this.voice) u.voice = this.voice
    u.lang = this.voice?.lang ?? "en-US"
    u.rate = 1
    u.onstart = () => {
      if (u !== this.utt) return
      this.speaking = true
      this.onSpeaking(true)
      this.estimate(script, 0) // until the voice reports real word positions
    }
    u.onboundary = e => {
      if (u !== this.utt || (e.name && e.name !== "word")) return
      clearTimeout(this.wordTimer)
      let hit: Word | null = null
      for (const w of script.words) {
        if (w.at <= e.charIndex) hit = w
        else break
      }
      this.highlight(hit?.el ?? null)
    }
    const finish = (done: boolean) => {
      if (u !== this.utt) return
      clearTimeout(this.wordTimer)
      this.highlight(null)
      this.speaking = false
      this.onSpeaking(false)
      if (done) this.onDone?.()
    }
    u.onend = () => finish(true)
    u.onerror = () => finish(false)
    setTimeout(() => {
      if (u === this.utt && run === this.run) syn.speak(u)
    }, 60)
  }

  private pickVoice() {
    const english = this.syn!.getVoices().filter(v => /^en/i.test(v.lang))
    this.voice = english.find(v => PREFERRED.test(v.name)) ?? english.find(v => v.localService) ?? english[0] ?? null
  }

  private highlight(el: HTMLElement | null) {
    if (el === this.lit) return
    this.lit?.classList.remove("hl")
    this.lit = el
    el?.classList.add("hl")
  }

  // Fallback timing based on word length, for browser voices that send no boundary events.
  private estimate(script: Script, k: number) {
    const word = script.words[k]
    if (!word) return this.highlight(null)
    this.highlight(word.el)
    this.wordTimer = setTimeout(() => this.estimate(script, k + 1), 110 + word.len * 58)
  }
}
