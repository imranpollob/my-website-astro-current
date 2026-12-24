#!/usr/bin/env python3
"""Find spoken references to other shorts in card text and turn them into in-text links.

A card's text often points to another short: "Part three showed ..." (a part of the same playlist)
or "The System Design short on streaming shows ..." (a short in another playlist). This adds
`links: [{ text, to }]` to such cards, so the phrase is underlined and tappable. The card text
itself is never changed, so the recorded narration stays valid.

How a target is found, with no guessing:
  "Part three"                 -> part 3 of this short's playlist
  "the <Playlist> short on X"  -> this short's own sources that link a short in that playlist:
                                  one candidate, or the one whose title best matches the topic X.
Anything it cannot resolve, and every other sentence that mentions a short or a part, is listed
for a person to decide.

Usage: python3 scripts/lang/link-refs.py [--write] [slug ...]   (no slugs: every short)
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "src/content/shorts"

NUMS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
        "sixteen seventeen eighteen nineteen").split()
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
NUMWORD = r"(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[- ](?:one|two|three|four|five|six|seven|eight|nine))?|" + "|".join(NUMS[1:]) + r"|\d+"
PART = re.compile(r"\b[Pp]arts? (" + NUMWORD + r")\b")

# The playlist name a card says, mapped to playlist ids.
NAMES = {
    "Go": "go", "Rust": "rust", "Solidity": "solidity", "Blockchain": "blockchain",
    "System Design": "system-design", "Distributed Systems": "distributed-systems",
    "Databases": "databases", "Database": "databases", "Linux": "systems-performance",
    "Cryptography": "cryptography", "Identity": "identity", "Web": "web", "Web Security": "web",
    "Solana": "solana", "Smart Accounts": "smart-accounts", "Wallets": "smart-accounts",
    "Tokenization": "tokenization", "Coding Patterns": "patterns", "Patterns": "patterns",
}
NAME = "|".join(sorted(map(re.escape, NAMES), key=len, reverse=True))
# Words that end a topic: the verb after "the X short on <topic>".
STOP = set("""shows showed show covers covered cover explains explained explain has had is was are were walks walked
teaches taught goes went built builds lists listed found finds made makes said says already also will would can could
did does met meets calls called introduced introduces tests lets let gives gave uses used added adds keeps kept turns
turned draws drew started starts handles handled ran runs looked looks asked asks took takes saw sees go holds
hold helps helped means meant tells told counts counted designs designed promised promises explores advises
leans backs caps picks tracks deals split splits tags skips reads puts saves teach follows checks""".split())
TOPIC = re.compile(r"\b([Tt]he|[Oo]ur|[Aa]n?) (" + NAME + r") short\b(?: (on|about) )?")


def number(word: str) -> int:
    word = word.lower()
    if word.isdigit():
        return int(word)
    parts = re.split(r"[- ]", word)
    n = TENS.get(parts[0], 0) or NUMS.index(parts[0])
    return n + (NUMS.index(parts[1]) if len(parts) > 1 else 0)


# Cards whose spoken part number is wrong in the text: fixed and linked by hand.
HAND = {("lc-merge-k-sorted-lists", "Join four sorted chains into one."), ("lc-merge-k-sorted-lists", "Merge the lists in, one at a time."),
        ("lc-search-in-rotated-sorted-array", "Find the turn first.")}

# References the rules cannot settle, decided by hand: (short, phrase) -> target.
HANDLINKS = {
    ("cr-signature-schemes", "the Blockchain short on keys"): "bc-keys-addresses",
    ("ds-logs", "the System Design short on indexing"): "sd-block-indexer",
    ("ds-replication", "The System Design short on serving calls to nodes"): "sd-rpc-gateway",
    ("os-page-cache", "The Databases short on the buffer pool"): "db-buffer-pool",
    ("os-page-cache", "The Databases short on what saved really means"): "db-crash-recovery",
    ("sd-cross-chain-relayer", "the Blockchain short on bridges"): "bc-bridges",
    # The spoken number is wrong here (it means the NeetCode problem, not Coding Patterns).
    ("lc-merge-k-sorted-lists", "Part one"): "lc-merge-two-sorted-lists",
    ("lc-merge-k-sorted-lists", "part one"): "lc-merge-two-sorted-lists",
    ("lc-search-in-rotated-sorted-array", "Part four"): "lc-find-minimum-in-rotated-sorted-array",
}

JOIN = set("a an the of to on in for and or its your what how why who is does".split())


def topic_words(text: str, m: re.Match) -> list[str]:
    """The words after 'the X short on', up to its verb, a comma or eight words."""
    if not m.group(3):
        return []
    out = []
    for w in text[m.end():].split()[:8]:
        bare = w.strip(".,;:!?)'\"").lower()
        if not bare:
            break
        out.append(w)
        if re.search(r"[.,;:!?)]$", w):
            break
    return out


def stem(w: str) -> str:
    w = w.lower().strip(".,;:!?)'\"")
    w = re.sub(r"'s$", "", w)
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def words(s: str) -> set[str]:
    return {stem(w) for w in re.findall(r"[A-Za-z0-9']+", s) if len(w) > 2} - {"the", "and", "short", "how", "why", "what", "does", "your"}


def main() -> int:
    write = "--write" in sys.argv
    slugs = [a for a in sys.argv[1:] if not a.startswith("--")]
    shorts = {p.stem: yaml.safe_load(p.read_text()) for p in sorted(CONTENT.glob("*.yaml"))}
    if "--all" not in sys.argv:
        # Link only to shorts already committed, so every commit builds on its own.
        import subprocess
        tracked = {Path(x).stem for x in subprocess.run(["git", "ls-files", "src/content/shorts"], cwd=ROOT, capture_output=True, text=True).stdout.split()}
        live = {k for k in shorts if k in tracked}
    else:
        live = set(shorts)
    by_part = {}
    for slug, s in shorts.items():
        if s.get("playlist") and not s.get("draft"):
            if slug in live:
                by_part[(s["playlist"]["id"], s["playlist"]["part"])] = slug
    added = unresolved = 0
    for slug in slugs or sorted(live):
        s = shorts[slug]
        pl = (s.get("playlist") or {}).get("id")
        mine = (s.get("playlist") or {}).get("part")
        src = [re.search(r"/shorts/([a-z0-9-]+)/", x["url"]) for x in s.get("sources", [])]
        src = [(m.group(1), x["title"]) for m, x in zip(src, s.get("sources", [])) if m and m.group(1) in live]
        plan = {}  # card title -> [links]
        for card in s.get("cards", []):
            if "text" not in card or "figure" not in card:
                continue
            t, links = card["text"], []
            have = {l["text"] for l in card.get("links", [])}
            hand = [{"text": ph, "to": to} for (sl, ph), to in HANDLINKS.items() if sl == slug and to in live and re.search(r"(?<![A-Za-z])" + re.escape(ph) + r"(?![A-Za-z])", t) and ph not in have]
            if (slug, card["title"]) in HAND:
                if hand:
                    plan[card["title"]] = hand
                    for l in hand:
                        print(f"+ {slug} | {l['text']!r} -> {l['to']} (by hand)")
                continue
            links = list(hand)
            have = {l["text"] for l in card.get("links", [])}
            for m in PART.finditer(t):
                n = number(m.group(1))
                # NeetCode problem shorts number the Coding Patterns parts ("two pointers, part one").
                target = by_part.get(("patterns" if pl == "neetcode-150" else pl, n)) if pl else None
                if pl == "neetcode-150":
                    mine = None
                phrase = m.group(0)
                if phrase in have or any(l["text"] == phrase for l in links):
                    continue
                if not target or n == mine:
                    unresolved += 1
                    print(f"? {slug} | {card['title']} | {phrase!r}: no part {n} in {pl}" + (" (own part)" if n == mine else ""))
                    continue
                links.append({"text": phrase, "to": target})
            for m in TOPIC.finditer(t):
                tw = topic_words(t, m)
                want_pl = NAMES[m.group(2)]
                cands = [(c, title) for c, title in src if (shorts[c].get("playlist") or {}).get("id") == want_pl]
                known = lambda c, title: words(title) | words(shorts[c]["title"]) | words(c.replace("-", " "))
                cut = next((i for i, w in enumerate(tw) if w.lower().strip(".,;:!?)'\"") in STOP), len(tw))
                if len(cands) > 1 and tw:
                    scored = sorted(((len(words(" ".join(tw[:cut])) & known(c, title)), c) for c, title in cands), reverse=True)
                    if scored[0][0] > scored[1][0]:
                        cands = [x for x in cands if x[0] == scored[0][1]]
                head = m.group(0).rstrip()
                if any(x.lower().startswith(head.lower()) and t.find(x) == m.start() for x in [l["text"] for l in links] + list(have)):
                    continue  # settled by hand
                if len(cands) != 1:
                    unresolved += 1
                    print(f"? {slug} | {card['title']} | {(head + ' ' + ' '.join(tw)).strip()!r}: {len(cands)} candidates {[c for c, _ in cands][:6]}")
                    continue
                # The link covers the topic words the target's own title or sources share, plus small
                # joining words between them; it ends before the verb ("... on caches shows ...").
                c, title = cands[0]
                raw = {stem(w) for w in re.findall(r"[A-Za-z0-9'-]+", f"{title} {shorts[c]['title']} {c.replace('-', ' ')}")}
                near = lambda w: stem(w) in raw or any(len(stem(w)) > 4 and r[:5] == stem(w)[:5] for r in raw)
                keep = 0
                for i, w in enumerate(tw):
                    if re.match(r"(and )?(the|The|our|a) (" + NAME + r") short", " ".join(tw[i:])):
                        break  # a second reference starts
                    if w.lower().strip(".,;:!?)'\"") in STOP or (stem(w).endswith("ed") and stem(w) not in raw):
                        break
                    if near(w):
                        keep = i + 1
                    elif stem(w) not in JOIN:
                        break
                tw = tw[:keep]
                phrase = (head + " " + " ".join(tw)).strip().rstrip(".,;:!?)'\"") if tw else head.removesuffix(" on").removesuffix(" about")
                if phrase in have or any(l["text"] == phrase for l in links):
                    continue
                links.append({"text": phrase, "to": cands[0][0]})
            if links:
                plan[card["title"]] = links
                for l in links:
                    print(f"+ {slug} | {l['text']!r} -> {l['to']}")
        added += sum(map(len, plan.values()))
        if write and plan:
            insert(slug, plan)
    print(f"{added} links {'written' if write else 'found'}, {unresolved} to decide by hand")
    return 0


def insert(slug: str, plan: dict) -> None:
    """Add a `links:` line after each planned card's figure line, editing the text in place."""
    p = CONTENT / f"{slug}.yaml"
    lines = p.read_text().split("\n")
    for title, links in plan.items():
        flow = "[" + ", ".join("{ text: %s, to: %s }" % (json.dumps(l["text"], ensure_ascii=False), l["to"]) for l in links) + "]"
        t_at = next(i for i, line in enumerate(lines) if re.match(r"\s*(- )?title: ", line) and yaml.safe_load(line.strip().lstrip("- "))["title"] == title)
        f_at = next(i for i in range(t_at, len(lines)) if re.match(r"\s+figure: ", lines[i]))
        indent = re.match(r"\s+", lines[f_at]).group(0)
        l_at = next((i for i in range(t_at, f_at + 2) if i < len(lines) and re.match(r"\s+links: ", lines[i])), None)
        if l_at is not None:
            old = yaml.safe_load(lines[l_at].strip())["links"]
            links = old + [l for l in links if l["text"] not in {o["text"] for o in old}]
            flow = "[" + ", ".join("{ text: %s, to: %s }" % (json.dumps(l["text"], ensure_ascii=False), l["to"]) for l in links) + "]"
            lines[l_at] = f"{indent}links: {flow}"
        else:
            lines.insert(f_at + 1, f"{indent}links: {flow}")
    text = "\n".join(lines)
    yaml.safe_load(text)
    p.write_text(text)


if __name__ == "__main__":
    sys.exit(main())
