// The full-screen Shorts viewer, like YouTube Shorts / Instagram stories:
// - swipe up / scroll down (or ↑ ↓ keys) moves between shorts, one at a time;
// - inside a short, tap or ← → moves between cards (player.ts);
// - shorts load from their own pages as you get near them, so the page stays light.
// Two modes: "page" on /shorts/<slug>/ (always open), "feed" on /shorts/ (opens when a cover is clicked).
import { Player, createShared, unlockAudio } from "./player"

const GUIDE_KEY = "shorts-controls-demo-seen"
const GUIDE_STEPS = ["next-short", "previous-short", "next-card", "previous-card", "pause", "play", "progress", "auto", "cc", "music"] as const
type GuideStep = (typeof GUIDE_STEPS)[number]

type Slide = {
  el: HTMLElement
  href: string
  pageTitle: string
  player?: Player
  loading?: Promise<void>
}

export function initViewer(root: HTMLElement) {
  const mode = root.dataset.mode as "page" | "feed"
  const track = root.querySelector<HTMLElement>("[data-track]")!
  const slides: Slide[] = [...track.querySelectorAll<HTMLElement>(":scope > [data-slide]")].map(el => ({
    el,
    href: el.dataset.href!,
    pageTitle: el.dataset.pageTitle!,
  }))
  const upButton = root.querySelector<HTMLButtonElement>("[data-step='-1']")
  const downButton = root.querySelector<HTMLButtonElement>("[data-step='1']")
  const guide = root.querySelector<HTMLElement>("[data-guide]")!
  const cues = [...guide.querySelectorAll<HTMLElement>("[data-cue]")]
  const guideNext = guide.querySelector<HTMLButtonElement>("[data-advance-guide]")!
  const shared = createShared()
  const feedTitle = document.title
  let open = mode === "page"
  let active = -1
  let opener: HTMLElement | null = null
  let guideSeen = false
  let guideStep: GuideStep | null = null
  try {
    guideSeen = localStorage.getItem(GUIDE_KEY) === "1"
  } catch {
    // The guide can still be dismissed for this visit when storage is unavailable.
  }

  const setGuideStep = (step: GuideStep) => {
    guideStep = step
    guide.dataset.lesson = step
    cues.forEach(cue => (cue.hidden = cue.dataset.cue !== step))
    guideNext.hidden = GUIDE_STEPS.indexOf(step) < GUIDE_STEPS.indexOf("progress")
    guideNext.textContent = step === "music" ? "Done" : "Next"
  }

  const showGuide = () => {
    if (shared.guideOpen) return
    shared.guideOpen = true
    setGuideStep(slides[active + 1] ? "next-short" : slides[active - 1] ? "previous-short" : "next-card")
    guide.hidden = false
    slides[active]?.player?.holdForGuide()
    shared.music.stop()
  }

  const dismissGuide = (resume = true) => {
    if (!shared.guideOpen) return
    shared.guideOpen = false
    guideStep = null
    delete guide.dataset.lesson
    guideSeen = true
    const restoreFocus = guide.contains(document.activeElement)
    guide.hidden = true
    try {
      localStorage.setItem(GUIDE_KEY, "1")
    } catch {
      // The in-memory state still prevents the guide from reopening on the next short.
    }
    const player = slides[active]?.player
    if (restoreFocus && resume) root.focus({ preventScroll: true })
    if (resume && shared.activated && !player?.paused) {
      shared.music.start()
      player?.speakCurrent()
    }
  }

  const advanceGuide = () => {
    if (!guideStep) return
    const next = GUIDE_STEPS[GUIDE_STEPS.indexOf(guideStep) + 1]
    if (next) setGuideStep(next)
    else dismissGuide()
  }

  const cardHash = (card: number) => (card > 0 ? `#${card + 1}` : "")
  const updateUrl = (slide: Slide, card: number) => {
    if (open) history.replaceState(history.state, "", slide.href + cardHash(card))
  }

  const mount = (slide: Slide, el: HTMLElement) => {
    slide.player = new Player(el, shared, {
      onCardChange: (card, previous) => {
        if (slides[active] !== slide) return
        updateUrl(slide, card)
        if (!guideSeen && card === 0) showGuide()
        if (previous < 0) return
        if ((guideStep === "next-card" && card > previous) || (guideStep === "previous-card" && card < previous)) {
          advanceGuide()
        }
      },
      onPauseChange: paused => {
        if (slides[active] === slide && guideStep === (paused ? "pause" : "play")) advanceGuide()
      },
      onEdgeTap: direction => slides[active] === slide && step(direction, 0),
      onFinished: () => {
        if (slides[active] === slide) step(1, 0)
      },
    })
  }

  // Fetch a short's own page and take its player.
  const load = (i: number) => {
    const slide = slides[i]
    if (!slide || slide.player || slide.loading) return
    slide.loading = fetch(slide.href)
      .then(r => (r.ok ? r.text() : Promise.reject(new Error(String(r.status)))))
      .then(html => {
        const found = new DOMParser().parseFromString(html, "text/html").querySelector("[data-short-player]")
        if (!found) throw new Error("No player on " + slide.href)
        const el = document.importNode(found, true) as HTMLElement
        slide.el.replaceChildren(el)
        mount(slide, el)
        if (open && active === i) slide.player!.activate()
      })
      .catch(() => {
        slide.loading = undefined // try again next time
      })
  }

  const setActive = (i: number, card?: number) => {
    if (i === active || !slides[i]) return
    slides[active]?.player?.deactivate()
    active = i
    const slide = slides[i]
    ;[i, i + 1, i - 1].forEach(load)
    slide.player?.activate(card)
    updateUrl(slide, slide.player?.cur ?? card ?? 0)
    document.title = slide.pageTitle
    if (upButton) upButton.disabled = i === 0
    if (downButton) downButton.disabled = i === slides.length - 1
  }

  const scrollToSlide = (i: number, smooth: boolean) =>
    track.scrollTo({ top: i * track.clientHeight, behavior: smooth && !shared.reduced ? "smooth" : "auto" })

  const step = (direction: number, card?: number) => {
    const i = active + direction
    if (!slides[i]) return false
    const teachingShorts = guideStep === "next-short" || guideStep === "previous-short"
    const completesStep = guideStep === (direction === 1 ? "next-short" : "previous-short")
    scrollToSlide(i, true)
    setActive(i, card ?? (teachingShorts ? 0 : undefined))
    if (completesStep) advanceGuide()
    return true
  }

  // The short on screen becomes active.
  const observer = new IntersectionObserver(
    entries => {
      if (!open) return
      for (const e of entries) if (e.isIntersecting) setActive(slides.findIndex(s => s.el === e.target))
    },
    { root: track, threshold: 0.6 },
  )
  slides.forEach(s => observer.observe(s.el))
  // Shorts rendered into this page by the server.
  slides.forEach(s => {
    const el = s.el.querySelector<HTMLElement>("[data-short-player]")
    if (el) mount(s, el)
  })

  let wheel: { lastAt: number; lastDelta: number; sum: number; stepped: number } | null = null
  // Each nested scroll container permits native horizontal panning. The viewer owns vertical
  // swipes and lets an overflowing quiz consume them until it reaches the edge in that direction.
  type TouchSwipe = {
    x: number
    y: number
    startedAt: number
    vertical: boolean
    quiz: HTMLElement | null
    quizStart: number | null
  }
  let touch: TouchSwipe | null = null

  const updateVerticalSwipe = (swipe: TouchSwipe, point: Touch) => {
    const dy = point.clientY - swipe.y
    if (!swipe.vertical) {
      const dx = point.clientX - swipe.x
      if (Math.abs(dy) < 8 || Math.abs(dy) <= Math.abs(dx)) return
      swipe.vertical = true
      const quiz = swipe.quiz
      if (quiz) {
        const remaining = dy < 0 ? quiz.scrollHeight - quiz.clientHeight - quiz.scrollTop : quiz.scrollTop
        if (remaining > 1) swipe.quizStart = quiz.scrollTop
      }
    }
    if (swipe.quizStart !== null && swipe.quiz) swipe.quiz.scrollTop = swipe.quizStart - dy
    return dy
  }

  root.addEventListener(
    "touchstart",
    e => {
      touch = null
      if (!open || e.touches.length !== 1) return
      const { clientX: x, clientY: y } = e.touches[0]
      const quiz = (e.target as Element).closest<HTMLElement>(".quiz")
      touch = { x, y, startedAt: e.timeStamp, vertical: false, quiz, quizStart: null }
    },
    { capture: true, passive: true },
  )
  root.addEventListener(
    "touchmove",
    e => {
      if (!touch || e.touches.length !== 1) return
      if (!e.cancelable) {
        touch = null // Native scrolling has taken over.
        return
      }
      if (updateVerticalSwipe(touch, e.touches[0]) !== undefined) e.preventDefault()
    },
    { capture: true, passive: false },
  )
  root.addEventListener(
    "touchend",
    e => {
      const swipe = touch
      touch = null
      if (!swipe) return
      // A fast drag can deliver both endpoints without a touchmove.
      const dy = updateVerticalSwipe(swipe, e.changedTouches[0])
      if (dy === undefined) return
      if (e.cancelable) e.preventDefault()
      if (swipe.quizStart !== null) return
      const quick = e.timeStamp - swipe.startedAt < 300
      if (Math.abs(dy) >= (quick ? 25 : 40)) step(dy < 0 ? 1 : -1)
    },
    { capture: true, passive: false },
  )
  root.addEventListener("touchcancel", () => {
    touch = null
  }, { capture: true, passive: true })

  // Listen on the whole viewer, so scrolling over the close and up/down buttons works too.
  root.addEventListener(
    "wheel",
    e => {
      if (!open || e.ctrlKey || e.shiftKey) return
      const mode = e.deltaMode
      if (Math.abs(e.deltaY) <= Math.abs(e.deltaX)) return
      e.preventDefault()

      const unit = mode === WheelEvent.DOM_DELTA_LINE ? 16 : mode === WheelEvent.DOM_DELTA_PAGE ? track.clientHeight : 1
      const delta = e.deltaY * unit
      const direction = Math.sign(delta)
      const previousDistance = wheel ? wheel.lastDelta * direction : 0
      // Wheel events have no gesture phase. A quiet gap or a strong push after a fading
      // momentum tail starts a new gesture. A reversal must build up enough motion on its own.
      const freshPush = wheel?.stepped === direction && previousDistance > 0 && previousDistance <= 5 && Math.abs(delta) >= 16
      if (!wheel || e.timeStamp - wheel.lastAt >= 140 || freshPush) {
        wheel = { lastAt: e.timeStamp, lastDelta: 0, sum: 0, stepped: 0 }
      }
      wheel.lastAt = e.timeStamp
      wheel.lastDelta = delta
      if (wheel.stepped === direction) {
        wheel.sum = 0
        return
      }
      wheel.sum = Math.sign(wheel.sum) === direction ? wheel.sum + delta : delta
      if (Math.abs(wheel.sum) < 28) return
      wheel.stepped = direction
      wheel.sum = 0
      step(direction)
    },
    { passive: false },
  )

  document.addEventListener("keydown", e => {
    if (!open || e.altKey || e.ctrlKey || e.metaKey) return
    if ((e.target as Element).closest?.("input,textarea,select")) return
    if (e.key === " " && (e.target as Element).closest?.("button,a")) return // Space presses the focused button
    const player = slides[active]?.player
    const keys: Record<string, () => void> = {
      " ": () => player?.togglePause(),
      ArrowRight: () => player?.go(player.cur + 1),
      ArrowLeft: () => player?.go(player.cur - 1),
      ArrowDown: () => step(1),
      PageDown: () => step(1),
      ArrowUp: () => step(-1),
      PageUp: () => step(-1),
      Escape: () => (shared.guideOpen ? dismissGuide() : close()),
    }
    const action = keys[e.key]
    if (!action) return
    e.preventDefault()
    action()
  })

  // Sound may only start after a tap or key press inside the viewer (browser autoplay rules).
  const wake = (target: EventTarget | null) => {
    if (!open) return
    const paused = slides[active]?.player?.paused
    if (!shared.guideOpen && !paused && !(target as Element | null)?.closest?.('[data-action="music"]')) shared.music.start()
    if (shared.activated) return
    shared.activated = true
    shared.justActivated = !shared.guideOpen
    setTimeout(() => (shared.justActivated = false), 600)
    unlockAudio(shared)
    if (!shared.guideOpen) setTimeout(() => slides[active]?.player?.speakCurrent(), 350)
  }
  root.addEventListener("pointerdown", e => wake(e.target))
  document.addEventListener("keydown", e => {
    if (e.key !== "Escape") wake(e.target)
  })

  root.addEventListener("click", e => {
    const target = e.target as Element
    if (target.closest("[data-dismiss-guide]")) {
      dismissGuide()
      wake(target)
      return
    }
    if (target.closest("[data-advance-guide]")) {
      advanceGuide()
      return
    }
    const player = slides[active]?.player
    if (guideStep && player?.root.contains(target)) {
      const setting = target.closest<HTMLElement>(".rail [data-action]")
      if (setting?.dataset.action === guideStep || (guideStep === "progress" && target.closest("[data-segs] button"))) {
        advanceGuide()
      }
    }
    if (target.closest("[data-close]")) {
      e.preventDefault()
      dismissGuide(false)
      close()
    } else if (target.closest("[data-next-short]")) {
      e.preventDefault()
      step(1)
    } else {
      const stepButton = target.closest<HTMLElement>("[data-step]")
      if (stepButton) step(Number(stepButton.dataset.step))
    }
  })

  addEventListener("resize", () => {
    if (!open) return
    scrollToSlide(active, false)
    slides.forEach(s => s.player?.resnap())
  })

  const lockPage = (lock: boolean) => {
    document.documentElement.style.overflow = lock ? "hidden" : ""
    // No pull-to-refresh or rubber-band bounce while the viewer is open.
    document.documentElement.style.overscrollBehavior = lock ? "none" : ""
  }

  const show = (i: number, card?: number) => {
    open = true
    root.hidden = false
    lockPage(true)
    active = -1
    scrollToSlide(i, false)
    setActive(i, card)
    root.focus({ preventScroll: true })
  }

  const hide = () => {
    dismissGuide(false)
    slides[active]?.player?.deactivate()
    shared.music.stop()
    touch = null
    wheel = null
    open = false
    active = -1
    root.hidden = true
    lockPage(false)
    document.title = feedTitle
    opener?.focus({ preventScroll: true })
  }

  function close() {
    if (mode === "feed") {
      // We pushed a history entry when opening, so Back closes the viewer too.
      if (history.state?.shortsViewer) history.back()
      else {
        hide()
        history.replaceState(null, "", "/shorts/" + location.search)
      }
      return
    }
    // A short opened directly: go to the list (back to it, if that's where the reader came from).
    const from = document.referrer && new URL(document.referrer)
    if (from && from.origin === location.origin && from.pathname === "/shorts/") history.back()
    else location.assign("/shorts/")
  }

  if (mode === "page") {
    const start = slides.findIndex(s => s.player)
    const n = parseInt(location.hash.slice(1), 10)
    const card = Number.isFinite(n) ? n - 1 : undefined
    lockPage(true)
    scrollToSlide(start, false)
    setActive(start, card)
    return
  }

  // Feed: open the viewer when a cover is clicked, like Instagram.
  const openFrom = (href: string) => slides.findIndex(s => s.href === href)
  document.addEventListener("click", e => {
    if (open || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return
    const link = (e.target as Element).closest<HTMLAnchorElement>("a[data-open-short]")
    if (!link) return
    const i = openFrom(link.getAttribute("href")!)
    if (i < 0) return
    e.preventDefault()
    opener = link
    shared.activated = true // the click itself allows sound
    unlockAudio(shared)
    history.pushState({ shortsViewer: true }, "", slides[i].href)
    show(i)
    if (guideSeen) shared.music.start()
  })

  addEventListener("popstate", () => {
    const i = openFrom(location.pathname)
    if (history.state?.shortsViewer && i >= 0) {
      if (!open) show(i)
    } else if (open) hide()
  })
}
