#!/usr/bin/env python3
"""Check that every card's words on the rendered page match the words its narration was recorded from.

Recorded audio and word timings are used only when the player's words equal the manifest's, so markup
such as in-text links must never add, drop or split a word. Compares the page's narrated blocks
(h1, h2, h3, p, minus the classes player's narration.ts skips) with narrate.py's card_blocks().

Usage: python3 scripts/check-card-text.py <dist-dir-or-base-url> [slug ...]   (no slugs: every short)
"""
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

import yaml

CONTENT = Path(__file__).resolve().parent.parent / "src/content/shorts"


def card_blocks(short: dict) -> list[list[str]]:
    """Same as card_blocks() in scripts/narrate.py (kept apart: narrate.py loads the audio libraries)."""
    cards = [[short["title"], short["cover"]["intro"]]]
    for card in short["cards"]:
        if "quiz" in card:
            cards.append(["Quick check", card.get("prompt", "Tap your answer.")] + [item["q"] for item in card["quiz"]])
        elif "recap" in card:
            blocks = ["Let's recap."]
            for point in card["recap"]["points"]:
                blocks += [point["title"], point["text"]]
            cards.append(blocks + [card["recap"]["tagline"]])
        else:
            cards.append([card["title"], card["text"]])
    return cards

SKIP = {"lbl", "fb", "src", "hint", "next-hint"}
BLOCKS = {"h1", "h2", "h3", "p"}


class Cards(HTMLParser):
    VOID = {"br", "img", "input", "meta", "link", "source", "hr", "wbr"}

    def __init__(self):
        super().__init__()
        self.cards, self.stack, self.depth, self.in_card = [], [], 0, False

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        cls = set((dict(attrs).get("class") or "").split())
        card = tag == "section" and "story-card" in cls
        if card:
            self.cards.append([])
            self.in_card = True
        reading = self.in_card and tag in BLOCKS and not (cls & SKIP)
        self.stack.append((reading, card))
        if reading:
            self.depth += 1

    def handle_endtag(self, tag):
        if tag in self.VOID or not self.stack:
            return
        reading, card = self.stack.pop()
        if reading:
            self.depth -= 1
            self.cards[-1].append(" ")
        if card:
            self.in_card = False

    def handle_data(self, data):
        if self.depth and self.in_card:
            self.cards[-1].append(data)


def page(src: str, slug: str) -> str:
    if src.startswith("http"):
        return urllib.request.urlopen(f"{src.rstrip('/')}/shorts/{slug}/", timeout=300).read().decode()
    return (Path(src) / "shorts" / slug / "index.html").read_text()


def main() -> int:
    src, slugs = sys.argv[1], sys.argv[2:] or sorted(p.stem for p in CONTENT.glob("*.yaml"))
    bad = 0
    for slug in slugs:
        short = yaml.safe_load((CONTENT / f"{slug}.yaml").read_text())
        if short.get("draft"):
            continue
        parser = Cards()
        parser.feed(page(src, slug))
        want = [" ".join(" ".join(map(str, b)).split()) for b in card_blocks(short)]
        got = [" ".join("".join(c).split()) for c in parser.cards]
        if len(got) != len(want):
            print(f"{slug}: page has {len(got)} cards, YAML {len(want)}"); bad += 1; continue
        for i, (g, w) in enumerate(zip(got, want), start=1):
            if g != w:
                bad += 1
                print(f"{slug} card {i}:\n  page: {g[:200]}\n  yaml: {w[:200]}")
    print(f"{len(slugs)} shorts checked, {bad} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
