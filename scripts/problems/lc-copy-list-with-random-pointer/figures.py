"""Draw original and copied nodes. Walk delays follow narration sentence timings."""
import html
import json
import os
import re
import sys

OUT = sys.argv[1]
MANIFEST = 'public/shorts/lc-copy-list-with-random-pointer/audio/manifest.json'
L, W, M, P, G, C = '#b9e769', '#e6f5c8', '#c4d8cc', '#003a32', '#00463c', '#ff6f59'
X = [72, 180, 288]


def text(x, y, s, color=W, size=15, delay=0):
    return f'<text class="fade" style="--d:{delay:.2f}s" x="{x}" y="{y}" text-anchor="middle" font-size="{size}" fill="{color}">{html.escape(s)}</text>'


def node(x, y, val, copy=False, delay=0):
    color = L if copy else W
    return (f'<g class="pop" style="--d:{delay:.2f}s"><circle cx="{x}" cy="{y}" r="22" fill="{color}"/>'
            f'<text x="{x}" y="{y+6}" text-anchor="middle" font-size="19" font-weight="600" fill="{G}">{val}</text></g>')


def arrow(x1, y1, x2, y2, color=W, delay=0, dashed=False):
    # Arrowheads are drawn explicitly, so no shared SVG ids are needed.
    import math
    angle = math.atan2(y2-y1, x2-x1)
    bx, by = x2-9*math.cos(angle), y2-9*math.sin(angle)
    px, py = 4*math.sin(angle), -4*math.cos(angle)
    dash = ' stroke-dasharray="5 4"' if dashed else ''
    return (f'<g class="fade" style="--d:{delay:.2f}s"><path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="2.5"{dash}/>'
            f'<path d="M{x2} {y2} L{bx+px:.1f} {by+py:.1f} L{bx-px:.1f} {by-py:.1f} Z" fill="{color}"/></g>')


def row(y, clone=False, delay=0, nodes=3, links=True):
    out = [node(X[i], y, [4, 9, 4][i], clone, delay+i*.25) for i in range(nodes)]
    if links:
        out += [arrow(X[i]+24, y, X[i+1]-24, y, L if clone else W, delay+.5+i*.25) for i in range(nodes-1)]
    return '\n'.join(out)


def random_arc(y, src, dst, delay=0, color=M, offset=-34):
    # An arched line ends beside the node; small arrowhead shows direction.
    a, b = X[src], X[dst]
    h = y+offset
    sign = 1 if b>a else -1
    return (f'<g class="fade" style="--d:{delay:.2f}s"><path d="M{a} {y-23} V{h} H{b} V{y-27}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="5 4"/>'
            f'<path d="M{b} {y-23} l-5 -8 h10 Z" fill="{color}"/></g>')


def timing(title, defaults):
    if not os.path.exists(MANIFEST):
        return defaults
    for card in json.load(open(MANIFEST))['cards']:
        if card['text'].startswith(title):
            tokens = card['text'].split()
            starts = [0] + [i+1 for i, token in enumerate(tokens) if re.search(r'[.?!]$', token) and i+1 < len(tokens)]
            if len(tokens) == len(card['words']) and len(starts) >= len(defaults):
                return [card['words'][i][0] for i in starts[:len(defaults)]]
    return defaults


def base(y=92):
    return [text(180, 25, 'original', M), row(y), random_arc(y, 0, 2, .5), text(180, 150, 'dashed = random', M, 13)]

figs = {}
figs['Cover'] = '\n'.join([text(180, 24, 'original', M), row(70), random_arc(70, 0, 2), text(180, 140, 'independent copy', L), row(200, True), random_arc(200, 0, 2, 1, L), text(180, 277, 'same links, new nodes', L)])
figs['TheProblem'] = '\n'.join(base(90) + [text(180, 182, 'make new nodes', L, 15, 1), row(228, True, 1.3), random_arc(228, 0, 2, 2.3, L)])
figs['TheRules'] = '\n'.join([text(180, 30, 'same value, different nodes', M), row(80), text(180, 155, 'random may point to itself', M, 14, 1), f'<g class="fade" style="--d:1.2s"><path d="M175 103 C145 145 215 145 185 103" fill="none" stroke="{L}" stroke-width="3"/><path d="M185 103 l-2 9 l8 -4 Z" fill="{L}"/></g>', text(180, 212, 'empty list → empty copy', L, 16, 2), text(180, 251, 'up to 1,000 nodes', M, 14, 2.5)])
figs['ThinkFirst'] = '\n'.join(base(100) + [text(180, 194, 'first 4 points to last 4', W, 16, 1), text(180, 232, 'Which copied 4 is its target?', L, 15, 2)])
t = timing('Search for the target in both lists.', [0, 2, 5, 8, 11, 13])
figs['Scanning'] = '\n'.join([text(180, 24, 'original', M), row(76), random_arc(76, 0, 2, .4), text(35, 147, 'copy', M, delay=t[1]), row(190, True, t[1]), *[arrow(X[i], 100, X[i], 165, C, t[3]+i*(t[4]-t[3])/2, True) for i in range(3)], text(180, 270, 'scan both lists together', L, 15, t[3])])
figs['ScanCost'] = '\n'.join([text(180, 30, 'find each random target again', W), row(88), *[text(180, 155+i*30, s, C, 15, .6+i*.65) for i,s in enumerate(['first node: scan from head', 'second node: scan from head', 'third node: scan from head'])], text(180, 270, 'up to n × n node visits', L, 16, 3)])
figs['KeyIdea'] = '\n'.join([text(180, 24, 'original node → its copy', L), row(78), row(200, True, .6), *[arrow(X[i], 103, X[i], 174, L, 1.3+i*.4, True) for i in range(3)], text(180, 275, 'one entry per original node', M, 14, 2.8)])
figs['WhyWorks'] = '\n'.join([text(180, 24, 'all copies exist before linking', W), row(76), random_arc(76, 0, 2, .6), row(200, True, 1), arrow(X[2], 100, X[2], 175, L, 1.6, True), random_arc(200, 0, 2, 2.5, L), text(180, 274, 'look up the target’s copy', L, 15, 3)])
# Each step in the three walk cards appears at its narrated sentence.
t = timing('Make all the copies first.', [0, 2, 4, 6, 8])
figs['WalkCopies'] = '\n'.join([text(180, 24, 'original', M), row(80), text(180, 150, 'copies', M), *[node(X[i], 205, [4,9,4][i], True, t[i+1]) for i in range(3)], *[arrow(X[i], 105, X[i], 178, L, t[i+1]+.3, True) for i in range(3)], text(180, 275, 'three identity pairs', L, 15, t[4])])
t = timing('Translate the next links.', [0, 2, 4, 6])
figs['WalkNext'] = '\n'.join([text(180, 24, 'original', M), row(80), text(180, 151, 'copy', M), row(210, True, 0, links=False), arrow(96, 210, 156, 210, L, t[1]), arrow(204, 210, 264, 210, L, t[2]), text(180, 277, 'last next stays empty', L, 15, t[3])])
t = timing('Translate the random links.', [0, 2, 4, 6, 8])
figs['WalkRandom'] = '\n'.join([text(40, 132, 'original', M), row(75), random_arc(75, 0, 2, 0), random_arc(75, 1, 0, t[2], M, -48), random_arc(75, 2, 1, t[3], M, -60), text(40, 153, 'copy', M), row(220, True), random_arc(220, 0, 2, t[1], L), random_arc(220, 1, 0, t[2], L, -48), random_arc(220, 2, 1, t[3], L, -60), text(180, 280, 'no copy points to an original', L, 15, t[4])])
figs['MapCode'] = '\n'.join([text(180, 35, 'two passes', L, 18), text(180, 83, '1. Make a copy for each node', W, 15, .4), text(180, 130, '2. Translate both links', W, 15, 1), text(180, 177, '3. Return the copied head', W, 15, 1.6), text(180, 240, 'empty links map to empty', M, 15, 2.2)])
t = timing('Borrow the next links as temporary storage.', [0, 2, 5, 8, 11])
woven = [text(180, 26, 'each copy follows its original', W, 15)]
woven += [node(38+i*56, 100, v, i%2==1, t[1]+i*.2) for i,v in enumerate([4,4,9,9,4,4])]
woven += [arrow(60+i*56, 100, 72+i*56, 100, W, t[1]+1+i*.1) for i in range(5)]
woven += [f'<g class="fade" style="--d:{t[2]:.2f}s"><path d="M38 76 V45 H262 V76" fill="none" stroke="{M}" stroke-width="2" stroke-dasharray="5 4"/><path d="M262 78 l-5 -8 h10 Z" fill="{M}"/></g>',
          f'<g class="fade" style="--d:{t[3]:.2f}s"><path d="M94 124 V151 H318 V124" fill="none" stroke="{L}" stroke-width="2" stroke-dasharray="5 4"/><path d="M318 122 l-5 8 h10 Z" fill="{L}"/></g>',
          text(180, 184, 'original target → its next is the copy', L, 14, t[2])]
split = [text(180, 26, 'split and restore', L, 16, t[4]), text(180, 65, 'original', M, 14, t[4]), row(105, False, t[4]), random_arc(105, 0, 2, t[4]+.5, M),
         text(180, 172, 'copy', M, 14, t[4]), row(220, True, t[4]), random_arc(220, 0, 2, t[4]+.5, L)]
figs['Interleave'] = '\n'.join([f'<g class="out" style="--d:{t[4]:.2f}s">' + '\n'.join(woven) + '</g>', *split])
figs['Costs'] = '\n'.join([text(180, 28, 'up to 1,000 nodes', W), text(34, 70, 'scan', M, 14), f'<rect class="grow" style="--d:.5s" x="78" y="51" width="260" height="24" fill="{C}"/>', text(220, 69, 'about 1,000,000', G, 14, .7), text(34, 130, 'map', M, 14), f'<rect class="grow" style="--d:1.3s" x="78" y="111" width="1" height="24" fill="{L}"/>', text(130, 130, 'about 1,000', W, 14, 1.5), text(180, 175, 'bars approximate the scale', M, 13, 1.7), text(180, 210, 'map uses n extra entries', W, 15, 2), text(180, 245, 'interleave uses constant extra space', L, 14, 2.7), text(180, 280, 'every method creates output nodes', M, 12, 3)])
figs['WatchOut'] = '\n'.join([text(180, 28, 'equal values are not the same node', W), row(86), arrow(72, 110, 72, 175, C, 1, True), arrow(288, 110, 288, 175, L, 1.8, True), node(72, 205, 4, True, 1), node(288, 205, 4, True, 1.8), text(180, 270, 'use node identity, not value', L, 15, 2.6)])
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert '{' not in body and '}' not in body
    with open(os.path.join(OUT, name+'.astro'), 'w') as f:
        f.write(body+'\n')
print(len(figs), 'figures generated')
