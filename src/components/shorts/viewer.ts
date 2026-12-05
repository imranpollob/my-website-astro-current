// The full-screen Shorts viewer, like YouTube Shorts / Instagram stories:
// - swipe up / scroll down (or ↑ ↓ keys) moves between shorts, one at a time;
// - inside a short, tap or ← → moves between cards (player.ts);
// - shorts load from their own pages as you get near them, so the page stays light.
// Two modes: "page" on /shorts/<slug>/ (always open), "feed" on /shorts/ (opens when a cover is clicked).
import { Player, createShared, unlockAudio } from "./player"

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
  const shared = createShared()
  const feedTitle = document.title
  let open = mode === "page"
  let active = -1
  let opener: HTMLElement | null = null

  const cardHash = (card: number) => (card > 0 ? `#${card + 1}` : "")
  const updateUrl = (slide: Slide, card: number) => {
    if (open) history.replaceState(history.state, "", slide.href + cardHash(card))
  }

  const mount = (slide: Slide, el: HTMLElement) => {
    slide.player = new Player(el, shared, {
      onCardChange: card => {
        if (slides[active] === slide) updateUrl(slide, card)
      },
      // "Next short" is on and the last card has finished.
      onFinished: () => {
        if (slides[active] === slide) step(1)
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

  const step = (direction: number) => {
    const i = active + direction
    if (!slides[i]) return
    scrollToSlide(i, true)
    setActive(i)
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

  // Mouse wheel / trackpad: one short per gesture, however long the scroll momentum lasts.
  let wheelSum = 0
  let wheelLocked = false
  let wheelTimer: ReturnType<typeof setTimeout> | undefined
  track.addEventListener(
    "wheel",
    e => {
      if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return // sideways swipe: let the cards scroll
      e.preventDefault()
      clearTimeout(wheelTimer)
      wheelTimer = setTimeout(() => {
        wheelLocked = false
        wheelSum = 0
      }, 220)
      if (wheelLocked) return
      wheelSum += e.deltaY
      if (Math.abs(wheelSum) >= 40) {
        wheelLocked = true
        step(Math.sign(wheelSum))
      }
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
      Escape: () => close(),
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
    if (!paused && !(target as Element | null)?.closest?.('[data-action="music"]')) shared.music.start()
    if (shared.activated) return
    shared.activated = true
    shared.justActivated = true
    setTimeout(() => (shared.justActivated = false), 600)
    unlockAudio(shared)
    setTimeout(() => slides[active]?.player?.speakCurrent(), 350)
  }
  root.addEventListener("pointerdown", e => wake(e.target))
  document.addEventListener("keydown", e => wake(e.target))

  root.addEventListener("click", e => {
    const target = e.target as Element
    if (target.closest("[data-close]")) {
      e.preventDefault()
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
    slides[active]?.player?.deactivate()
    shared.music.stop()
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
    shared.music.start()
    history.pushState({ shortsViewer: true }, "", slides[i].href)
    show(i)
  })

  addEventListener("popstate", () => {
    const i = openFrom(location.pathname)
    if (history.state?.shortsViewer && i >= 0) {
      if (!open) show(i)
    } else if (open) hide()
  })
}
