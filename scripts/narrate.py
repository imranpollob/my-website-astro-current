"""Record narration for shorts with Kokoro, a local text-to-speech model.

    npm run narrate -- oauth            # one short
    npm run narrate -- oauth mfa        # several
    npm run narrate -- --all            # every short
    npm run narrate -- oauth --force    # re-record even unchanged cards

For each card it writes public/shorts/<slug>/audio/card-NN.mp3, plus one manifest.json holding
the start and end time of every displayed word. The player uses these files when they match the
card's current text, and falls back to the browser voice when they don't (e.g. after an edit).

The text read for each card must match what the player wraps in word spans
(src/components/shorts/narration.ts): same blocks, same order, same pronunciation rules.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "src/content/shorts"
OUT = ROOT / "public/shorts"
RULES = json.loads((ROOT / "src/components/shorts/pronunciations.json").read_text())
SAMPLE_RATE = 24_000
MODEL = "hexgrad/Kokoro-82M"


def say(word: str) -> str:
    """Python twin of say() in pronunciation.ts."""
    for rule in RULES:
        flags = re.I if "i" in rule["flags"] else 0
        count = 0 if "g" in rule["flags"] else 1
        word = re.sub(rule["match"], rule["say"].replace("\\", "\\\\"), word, count=count, flags=flags)
    return word


def card_blocks(short: dict) -> list[list[str]]:
    """The narrated text blocks of every card, in the order the player shows them.
    Not narrated: labels, the tap hint, quiz options and feedback, sources, the next-short hint."""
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


def script_for(blocks: list[str]):
    """Return (displayed words, spoken text, [(start, end) char span of each word in the text])."""
    shown, spans, lines = [], [], []
    offset = 0
    for block in blocks:
        line = ""
        for part in str(block).split():
            spoken = say(part)
            if not spoken.strip():
                continue
            if line:
                line += " "
            spans.append((offset + len(line), offset + len(line) + len(spoken)))
            shown.append(part)
            line += spoken
        if not re.search(r"[.?!:]\s*$", line):
            line += "."  # pause after a title with no period, like the browser voice
        lines.append(line)
        offset += len(line) + 1  # "\n"
    return shown, "\n".join(lines), spans


def word_times(tokens_by_chunk, text: str, spans) -> list[list[float]]:
    """Map Kokoro's token timings onto the displayed words by character position."""
    timed = []  # (char_start, char_end, t_start, t_end)
    cursor = 0
    for chunk_offset, tokens in tokens_by_chunk:
        for tok in tokens:
            if not tok.text or tok.start_ts is None or tok.end_ts is None:
                continue
            at = text.find(tok.text, cursor)
            if at < 0:
                continue
            cursor = at + len(tok.text)
            timed.append((at, cursor, chunk_offset + tok.start_ts, chunk_offset + tok.end_ts))
    times: list[list[float] | None] = []
    for a, b in spans:
        hits = [(s, e) for (ta, tb, s, e) in timed if ta < b and tb > a]
        times.append([min(s for s, _ in hits), max(e for _, e in hits)] if hits else None)
    # Words the model didn't report: borrow the gap between their neighbours.
    for i, t in enumerate(times):
        if t is None:
            prev_end = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
            next_start = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev_end + 0.3)
            times[i] = [prev_end, max(next_start, prev_end + 0.05)]
    return [[round(s, 3), round(e, 3)] for s, e in times]


def to_mp3(audio: np.ndarray, dest: Path) -> None:
    with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
        sf.write(wav.name, audio, SAMPLE_RATE)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-ac", "1", "-codec:a", "libmp3lame", "-b:a", "48k", str(dest)],
            check=True,
        )


def narrate(slug: str, pipeline, voice: str, speed: float, force: bool) -> None:
    short = yaml.safe_load((CONTENT / f"{slug}.yaml").read_text())
    out = OUT / slug / "audio"
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    old = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    old_cards = old.get("cards", []) if old.get("voice") == voice and old.get("speed") == speed else []

    cards = []
    for n, blocks in enumerate(card_blocks(short), start=1):
        shown, text, spans = script_for(blocks)
        file = f"card-{n:02d}.mp3"
        display = " ".join(shown)
        previous = old_cards[n - 1] if n - 1 < len(old_cards) else None
        if not force and previous and previous.get("text") == display and (out / file).exists():
            cards.append(previous)
            print(f"  {slug} card {n}: unchanged")
            continue
        chunks, tokens_by_chunk, elapsed = [], [], 0.0
        for result in pipeline(text, voice=voice, speed=speed, split_pattern=r"\n+"):
            audio = result.audio.numpy()
            tokens_by_chunk.append((elapsed, result.tokens or []))
            chunks.append(audio)
            elapsed += len(audio) / SAMPLE_RATE
        to_mp3(np.concatenate(chunks), out / file)
        cards.append({"file": file, "text": display, "words": word_times(tokens_by_chunk, text, spans)})
        print(f"  {slug} card {n}: {elapsed:.1f}s")

    # Drop audio for cards that no longer exist.
    for stale in out.glob("card-*.mp3"):
        if int(stale.stem.split("-")[1]) > len(cards):
            stale.unlink()
    manifest = {"model": MODEL, "voice": voice, "speed": speed, "cards": cards}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"{slug}: {len(cards)} cards -> {out.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("slugs", nargs="*", help="short slugs (file names in src/content/shorts)")
    parser.add_argument("--all", action="store_true", help="narrate every short")
    parser.add_argument("--voice", default="af_heart", help="Kokoro voice, e.g. af_heart, af_bella, am_michael, bf_emma")
    parser.add_argument("--speed", type=float, default=1.0)
    parser.add_argument("--force", action="store_true", help="re-record cards even if their text is unchanged")
    args = parser.parse_args()

    slugs = sorted(p.stem for p in CONTENT.glob("*.yaml")) if args.all else args.slugs
    if not slugs:
        parser.error("name at least one short, or use --all")
    missing = [s for s in slugs if not (CONTENT / f"{s}.yaml").exists()]
    if missing:
        sys.exit(f"No such short: {', '.join(missing)}")

    from kokoro import KPipeline  # slow import; after argument checks

    pipeline = KPipeline(lang_code="a" if args.voice.startswith("a") else "b", repo_id=MODEL)
    for slug in slugs:
        narrate(slug, pipeline, args.voice, args.speed, args.force)


if __name__ == "__main__":
    main()
