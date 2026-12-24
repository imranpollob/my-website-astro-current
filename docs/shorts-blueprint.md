# Shorts blueprint: how to make a new short

This document is everything an agent needs to turn a topic into a finished short on imranpollob.com, with no other context. Follow it in order. **Stop at Step 2 and wait for the owner's approval before building anything.**

A **short** is a tap-through, animated, narrated explainer, like an Instagram story. Each one lives at `/shorts/<slug>/`, appears on `/shorts/`, and is one YAML file plus a set of small SVG figure components. The player, styles, narration and music are shared, so a new short never touches player code.

Good examples to copy: `src/content/shorts/openid-connect.yaml` (10 cards, written from this blueprint) and `src/content/shorts/oauth.yaml` (14 cards). Their figures are in `src/components/shorts/figures/openid-connect/` and `.../oauth/`.

---

## The workflow at a glance

| Step | What you do | Output |
|---|---|---|
| 1. Research | Read the given source, add primary or authoritative sources | Fact list, each fact tied to a source |
| 2. Plan | Draft the card plan and **show it to the owner** | A table of titles and one-line ideas. **Wait for "yes".** |
| 3. Write | Create the YAML entry | `src/content/shorts/<slug>.yaml` |
| 4. Draw | Create one SVG figure per card, plus the cover | `src/components/shorts/figures/<slug>/*.astro` |
| 5. Verify | Type-check, build, check every card at 360×640 | No errors, no overflow, figures look right |
| 6. Narrate | Record the voice with Kokoro, then **rebuild** | `public/shorts/<slug>/audio/` |
| 7. Report | Tell the owner what was made. Don't commit unless asked. | Short summary |

---

## Step 1: Research

1. Read the source the owner gave you in full.
2. Add one or two more authoritative sources when the first one is thin or is a vendor's marketing page. Prefer, in this order:
   - specifications and standards (RFCs, W3C, NIST, EIPs, OpenID specs),
   - OWASP cheat sheets, PortSwigger Web Security Academy, official vendor docs,
   - well-known vendor explainers (Cloudflare Learning Center, Auth0).
3. Write down every fact you plan to use, next to the source it came from.

**Rules (non-negotiable):**
- **Every fact in the short must come from a source listed on the short.** No numbers, dates, percentages or claims from memory.
- If a source doesn't support a point you wanted to make, drop the point or find a source for it.
- Quote nothing longer than a short phrase. Write in your own words.
- Some sites block automated fetching (IEEE Xplore, LinkedIn). If you have a real browser available, read the page there; otherwise ask the owner.

---

## Step 2: Plan the cards, then stop

Show the owner a table like this, and **wait for approval**:

| # | Title | The one idea |
|---|---|---|
| 1 | What is OpenID Connect? | "Sign in with Google" buttons use it. It tells an app who you are. |
| 2 | OAuth gives access, not identity. | OpenID Connect is a layer on top that adds who you are. |
| … | … | … |
| 9 | Quick check | 3 questions |
| 10 | Recap | "Access is not identity." |

Also list the sources you'll use.

**Shape of every short:**
- **Cover card** (card 1): the title as a question or a name, plus a one or two sentence intro.
- **Concept cards**: one idea per card. Use **only as many as the topic needs.** A small topic can be 4 cards; a big one 11. Don't pad to a number. Merge or cut cards that repeat or add minor detail.
- **Quiz card**: 1 to 3 questions (3 is usual).
- **Recap card**: 1 to 3 points plus a one-line tagline. Sources are shown automatically.

Total is usually 7 to 14 cards.

**Writing style (the text is also the narration script):**
- Short sentences, mostly under 12 words. Written to be heard.
- The title states the point as a sentence: "Authentication always comes first." not "Authentication order".
- 1 to 4 sentences of body text per card.
- A concrete example or analogy for every idea (an ID at a ticket counter, a valet key, a visitor badge).
- No brackets, symbols or abbreviations in body text. Spell a term out the first time ("multi-factor authentication"), then the short form can follow.
- No em dashes.
- Use plain words, and the same name for a thing throughout.

---

## Step 3: Write the YAML entry

Create `src/content/shorts/<slug>.yaml`. The slug is lowercase with hyphens, e.g. `jwt`, `sql-injection`. It becomes the URL `/shorts/<slug>/`.

```yaml
title: What is OpenID Connect?
summary: How apps learn who you are when you sign in with another account, like Google.
date: 2026-12-04T12:00:00Z          # UTC; the newest short is listed first (see below)
tags: [auth, security]              # existing tags: auth, passwords, sessions, security
cover:
  figure: openid-connect/cover
  intro: Signing in to a site with your Google account uses it. It is how the app learns who you are.
  size: 36                          # cover title size in px, 30 to 40 (see below)
sources:
  - { title: "Auth0: OpenID Connect Protocol", url: "https://auth0.com/docs/authenticate/protocols/openid-connect-protocol" }
  - { title: OpenID Connect Core 1.0, url: "https://openid.net/specs/openid-connect-core-1_0.html" }

cards:
  - title: OAuth gives access, not identity.
    text: OAuth is about sharing access to your data. OpenID Connect is about logging you in.
    figure: openid-connect/access-vs-identity

  - label: For developers            # optional small lime line above the title, not narrated
    title: Check the badge before trusting it.
    text: Check the signature, so you know the issuer made it. If any check fails, reject it. The Web short on TLS shows the same check.
    figure: openid-connect/check-it
    links: [{ text: "The Web short on TLS", to: tls }]   # a reference to another short becomes a tappable link

  - prompt: Tap your answer.          # optional; this is the default
    quiz:
      - q: What does OpenID Connect add to OAuth?
        options: [Who you are, Faster logins]   # 2 or 3 options
        answer: 0                              # index into options, starting at 0
        why: OAuth handles access. OpenID Connect adds who you are.

  - recap:
      points:                        # 1 to 3
        - title: Access is not identity.
          text: OAuth gives access. OpenID Connect adds a signed ID token that says who you are.
      tagline: Know who your users are, the standard way.
```

**Schema rules** (enforced at build time by `src/content/config.ts`; extra keys are rejected):
- Required: `title`, `summary`, `date`, `tags` (at least 1), `cover` (`figure`, `intro`, optional `size`), `sources` (at least 1, each with a valid `url`), `cards`.
- Optional: `updated`, `draft: true` (hides it from the live site; it still shows in `astro dev`).
- Required: `music: <id>`, the background music. See **Music** below.
- `cards`: concept cards, then a quiz card second to last, then a recap card last.
- A concept card has exactly `title`, `text`, `figure`, and optionally `label` and `links`.
- **Links to other shorts.** Whenever a card's text points to another short ("Part three showed ...", "the System Design short on withdrawals ..."), add `links:` so that phrase is underlined and tappable: `links: [{ text: "<the exact phrase in text>", to: <slug> }]`. The phrase must appear in `text` word for word, and the target must be a published short, or the build fails. Links never change the text, so the narration stays valid. `python3 scripts/lang/link-refs.py <slug>` finds such phrases and the shorts they mean (`--write` adds them); fix by hand any it lists with `?`.

**Music:** there are **8 tracks**, and every short sets one. They rotate in feed order (oldest first), so shorts next to each other in the feed never share a track:

| # | Track id | # | Track id |
|---|---|---|---|
| 1 | `focus` | 5 | `lofi-house` |
| 2 | `deep-house` | 6 | `acoustic` |
| 3 | `chillhop` | 7 | `zen-lullaby-gears` |
| 4 | `marimba` | 8 | `space-star-sequencer` |

To pick the track for a new short: find the newest existing short (latest `date`), take its track, and use the **next** one in this list (after 8 comes 1 again). Check with:

```sh
grep -H "^date:\|^music:" src/content/shorts/*.yaml
```

The build rejects a short without a valid `music:` id. The ids live in `src/components/shorts/music-styles.ts`; listen at `/music-lab/`. If several shorts are added at once, give them consecutive tracks in date order.

**Date and order:** use today's date, at `T12:00:00Z`. Each short gets its own day.
- The /shorts/ feed lists shorts strictly newest first: the latest short is at the top and the oldest is last. Swiping from the feed follows that order.
- Swiping on a playlist page, or on the page of a short that belongs to a playlist, follows part order and stops at the last part.
- In a series released at once, give Part 1 the earliest date and each later part the next day.

**Cover size:** 40 for short titles ("What is MFA?"); 36 to 38 if the title has a long word or wraps to three lines ("What is OpenID Connect?", "How should apps store passwords?").

**YAML gotchas:**
- Quote any value containing `: ` (colon then space), e.g. `title: "Authn: who are you?"`.
- Quote `"Yes"` and `"No"` in quiz options.
- Quote URLs.

---

## Step 4: Draw the figures

Each concept card and the cover needs one figure. The figure name `<slug>/<kebab-name>` maps to the file `src/components/shorts/figures/<slug>/<PascalName>.astro`:

| In the YAML | File |
|---|---|
| `jwt/cover` | `figures/jwt/Cover.astro` |
| `jwt/three-parts` | `figures/jwt/ThreeParts.astro` |
| `openid-connect/sub-not-email` | `figures/openid-connect/SubNotEmail.astro` |

A missing figure fails the build with a message naming the file to create.

### Figure file format

A figure file contains **only the inner SVG elements**: no `<svg>` wrapper, no frontmatter, no scripts. The player wraps it in `<svg viewBox="0 0 360 300">`. Example (`figures/openid-connect/AccessVsIdentity.astro`):

```html
<text class="fade" style="--d:1.6s" x="180" y="30" text-anchor="middle" font-size="15" font-weight="600" fill="#b9e769">Built on top of OAuth</text>
<g class="up" style="--d:.9s">
<rect x="28" y="50" width="304" height="100" rx="14" fill="#b9e769"/>
<text x="114" y="94" class="h" font-size="20" fill="#00463c">OpenID Connect</text>
<text x="114" y="122" font-size="14" fill="#00463c">Who are you?</text>
</g>
```

### Canvas and layout

- The canvas is **360 wide × 300 tall**. Keep everything inside x 8 to 352 and y 10 to 292.
- The figure is scaled to fit the top part of a phone screen, so text smaller than **12px** becomes unreadable. Use 13 to 15 for labels, 16 to 20 for headings in the figure.
- A common layout: the diagram in y 10 to 240, and one lime caption line at y 260 to 285 that sums up the card.
- Keep figures simple: 3 to 8 main shapes. They illustrate the one idea; the text explains it.
- Long text in SVG doesn't wrap. Estimate width as about 0.55 × font-size per character and keep it inside its box.

### Colours (use only these)

| Role | Hex | Use for |
|---|---|---|
| Ground | `#00463c` | The card background; dark text on light shapes |
| Panel | `#003a32` | Boxes and panels on the ground |
| Mid | `#0f5a4d` | Inactive or "off" shapes, dashed guide lines |
| Lime-white | `#e6f5c8` | Main light shapes, arrows, text on dark |
| Lime | `#b9e769` | Allowed, success, the "good" path, captions |
| Coral | `#ff6f59` | Blocked, danger, the "bad" path |
| Coral ink | `#2a0a05` | Text on coral |
| Muted | `#c4d8cc` | Secondary labels |
| White | `#fff` | Phone screens, app windows, paper |

Meaning is consistent across every short: **lime is good, coral is bad.** Use ✓ in lime and ✗ in coral.

### Type

- SVG text is Inter by default. Add `class="h"` for the heading face (Inter Tight bold).
- Use `font-weight="600"` for emphasis, `text-anchor="middle"` to centre on an x.

### Animation

Animations play once when the card becomes active, and the finished picture then stays on screen. They don't repeat, so the reader can study the result. Add a class to an element, and set its start delay with `style="--d:.6s"`. **Each element's normal style is its final state**, so with reduced motion (and on the feed thumbnail) the finished picture is shown.

| Class | Effect |
|---|---|
| `fade` | Fades in |
| `pop` | Scales up from small with a bounce. Good for icons, ticks and badges. |
| `up` | Rises 26px and fades in. Good for rows and cards. |
| `slide` | Slides in from 90px to the left |
| `slide2` | Slides in from 70px to the right, fading in |
| `drop` | Drops in from 20px above with a bounce |
| `draw` | Draws a line or path. **Needs `pathLength="1"` on the path.** |
| `lit` | Fill animates from mid green to its own fill colour (a button "lighting up") |
| `knob` | Slides 26px right into place (toggle switch knob) |
| `grow` | Grows from zero width, left to right (bars) |
| `shrink` | Shrinks to zero width over 3s (a countdown or expiring token). Ends invisible. |
| `gone` | Fades from full to 15% opacity (something removed or outdated) |
| `shake` | Shakes left and right (rejected, wrong) |
| `lift` | Moves up 14px and stays there |
| `door` | Closes from full width to 20%, from the left edge |
| `pass` | Moves 296px to the right over 2s |
| `needle` | Swings from -85° to 5° (a gauge) |
| `drain` | Undraws a path over 3s. Needs `pathLength="1"`. |
| `sweep` | Moves down 54px and back, twice (a scanner) |
| `move` | Slides in from an offset set with `--dx` and `--dy`, for example `style="--d:2s;--dx:56px"`. Nest one `move` group per step to walk a pointer through several positions. |
| `out` | Fades to nothing and stays gone. Wrap a value in `out` and show the next value with `fade` to swap one number for another. |
| `tok`, `a1`, `a2`, `arm` | A token passing through two gates whose arms lift. Used in the authn-vs-authz short; copy from there. |
| `spin`, `zip`, `crawl` | **Loop forever.** Use rarely: constant motion distracts from reading. |

**Animation guidance:**
- Tell the story in order with delays: the cause first, then the effect, then the caption. Finish by about 3 seconds (4 at most).
- Groups animate together: put the class on a `<g>` to move a whole box with its text.
- An element can't have two transform animations at once. Nest groups instead: `<g class="pop"><g class="shake">…</g></g>`.

### Code in figures

- Add `class="code"` to a `<text>` or a `<g>` of texts to set it in Fira Code, the site's code font. Ligatures are off, so `!=` and `:=` show as typed. Use 13 to 15px; at 14px a character is about 8.4px wide.
- Write braces as `&#123;` and `&#125;`, `<` as `&lt;` and `&` as `&amp;`. Indent with the x position (16px per level), because SVG drops leading spaces.
- Code window: a Panel rect with rx 10 to 12 and three dots in the corner. Keywords in Lime, identifiers in Lime-white, strings and comments in Muted, the bad line in Coral.
- Compile and `go vet` every snippet you show (Go series: `docs/go-shorts-plan.md`). Example: `figures/go-why/`.

### Astro gotchas

- **Never write `{` or `}` in a figure file.** Astro treats them as code. (This rules out inline `<style>` and CSS with braces.)
- **One `class` attribute per element.** Write `class="fade h"`, not `class="fade" class="h"`.
- No `id` attributes and no `<script>`.

### The cover figure

The cover figure is also the thumbnail on the `/shorts/` page, shown in its **final state** with no animation. Make sure the finished picture reads well on its own, and that nothing important ends invisible (avoid `shrink` and `gone` on the cover).

---

## Step 5: Verify

Run from the project root:

```sh
npx astro check          # must report 0 errors
npx astro build          # must complete
python3 scripts/check-site.py   # must report "errors": []
npx astro preview        # serves dist/ at http://localhost:4321
```

Then check **every card at 360×640** (the smallest phone we support). With the preview server running, paste this into the browser console on any page of the site. It loads the short in a 360×640 frame and reports cards whose content doesn't fit:

```js
const slug = "openid-connect"; // your slug
const f = Object.assign(document.createElement("iframe"), { src: `/shorts/${slug}/` });
f.style.cssText = "position:fixed;left:0;top:0;width:360px;height:640px;border:0;z-index:99999;background:#fff";
document.body.appendChild(f);
await new Promise(r => (f.onload = r));
await new Promise(r => setTimeout(r, 1500));
const slide = f.contentDocument.querySelector(`[data-short-player][data-slug="${slug}"]`);
[...slide.querySelectorAll(".story-card")].map((c, i) => {
  const inner = c.querySelector(".quiz,.recap");
  const over = c.scrollHeight - c.clientHeight;
  const innerOver = inner ? inner.scrollHeight - inner.clientHeight : 0;
  return `#${i + 1} ${over > 0 || innerOver > 0 ? "OVERFLOW " + Math.max(over, innerOver) + "px" : "ok"}`;
}).join("\n");
```

Every card must say `ok`. Then **look at every card** at that size (open `/shorts/<slug>/#N` for card N, or take screenshots) and check:
- text inside every SVG box, nothing clipped at the edges,
- nothing overlapping that shouldn't,
- the animation tells the story in a sensible order,
- the figure matches the card's text.

**Fixing overflow:** shorten the body text first, then the title. The recap card is the usual culprit: keep recap point titles short (under about 28 characters). A wrapped cover title can be made smaller with `cover.size`.

---

## Step 6: Narrate

Narration is recorded locally with Kokoro (voice `af_heart`). The script reads exactly the text the player highlights, and saves an MP3 plus word timings per card.

```sh
npm run narrate -- <slug>     # only re-records cards whose text changed
npx astro build               # REQUIRED: the preview serves dist/, which needs the new audio
```

- Output: `public/shorts/<slug>/audio/card-NN.mp3` and `manifest.json`. These files are committed with the short.
- If a card's text changes later, re-run `npm run narrate -- <slug>`. Until then the player uses the browser voice for that card, so nothing breaks.
- What is read aloud: the cover title and intro; each card's title and text; "Quick check", the quiz prompt and questions; "Let's recap.", the recap points and tagline. Not read: labels, the tap hint, quiz options and feedback, sources.
- If `.venv-tts` doesn't exist, set it up first (see "Record narration for Shorts" in `scripts/README.md`).

**Pronunciation:** if the voice says a term wrongly (acronyms, product names, versions), add a rule to `src/components/shorts/pronunciations.json`. Rules apply to one displayed word at a time, in order:

```json
{ "match": "^JWT", "flags": "", "say": "J W T" }
```

`match` is a regular expression, `flags` uses `i` (ignore case) and `g` (all matches), and `say` is the spoken replacement. Then re-record with `npm run narrate -- <slug> --force`.

To check the voice is used: open the short in the preview, tap once (browsers block sound until a tap), and confirm the network panel loads `card-NN.mp3`.

### Share image

Make the short's 1200×630 share image (used for `og:image` and in its structured data): `npm run og:shorts -- <slug>`. It renders `/og/shorts/<slug>/` (a dev-only page: the cover figure, title and playlist label) in headless Chrome and writes `public/og/shorts/<slug>.png`. Look at the PNG. Re-run it when the title or cover changes. Without the file, the page falls back to the site's default image.

A short in a series also sets `playlist: { id, part }` (playlists are defined in `src/lib/playlists.ts`). It then shows on that playlist's page, `/shorts/playlists/<id>/`.

---

## Step 7: Report

Tell the owner, briefly:
- the URL (`/shorts/<slug>/`) and number of cards,
- the sources used,
- anything you couldn't verify or had to leave out,
- pronunciation rules you added.

**Don't commit or push unless the owner asks.** When asked, commit the YAML, the figures folder, `public/shorts/<slug>/`, and `pronunciations.json` if changed. Leave unrelated files alone.

---

## Final checklist

- [ ] Every fact comes from a listed source
- [ ] Card plan approved by the owner
- [ ] One idea per card, only as many cards as the topic needs
- [ ] Titles state the point; body text short, spoken, no symbols or abbreviations
- [ ] Quiz second to last (1 to 3 questions), recap last
- [ ] `music:` set to the next track in the rotation (see Music)
- [ ] One figure per concept card plus the cover; colours and classes from this document only
- [ ] No `{` `}`, no duplicate `class`, no `id`, nothing smaller than 12px
- [ ] Cover figure reads well as a static thumbnail
- [ ] `astro check` 0 errors, build passes, `check-site.py` passes
- [ ] Every card fits at 360×640, and each was looked at
- [ ] Narration recorded, site rebuilt, MP3s load
- [ ] Share image made (`npm run og:shorts -- <slug>`) and looked at
- [ ] Report given; nothing committed unless asked

---

## Where things live (for reference)

| Path | What it is |
|---|---|
| `src/content/shorts/<slug>.yaml` | The short's content |
| `src/content/config.ts` | The schema the YAML must match |
| `src/components/shorts/figures/<slug>/` | The short's SVG figures |
| `src/components/shorts/pronunciations.json` | Pronunciation fixes for the narrator |
| `public/shorts/<slug>/audio/` | Recorded narration (generated) |
| `scripts/narrate.py` | The narration recorder (`npm run narrate`) |
| `src/components/shorts/StoryPlayer.astro`, `player.ts`, `player.css` | The shared player. **Don't change these to make a short.** |
