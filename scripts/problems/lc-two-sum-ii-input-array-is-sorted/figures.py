"""Generate animated figures for Two Sum II."""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
SLUG = 'lc-two-sum-ii-input-array-is-sorted'
OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, MUT = '#00463c', '#003a32', '#0f5a4d', '#e6f5c8', '#b9e769', '#ff6f59', '#c4d8cc'
NUMS = [-4, 0, 2, 5, 9, 12]
manifest = os.path.join(ROOT, 'public/shorts', SLUG, 'audio/manifest.json')
CARDS = json.load(open(manifest))['cards'] if os.path.exists(manifest) else None

def esc(s):
    return html.escape(str(s)).replace('{', '&#123;').replace('}', '&#125;')

def T(card, phrase, default):
    if not CARDS:
        return default
    norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
    words = [norm(w) for w in CARDS[card - 1]['text'].split()]
    phrase = [norm(w) for w in phrase.split()]
    matches = [i for i in range(len(words) - len(phrase) + 1) if words[i:i + len(phrase)] == phrase]
    assert matches, (card, phrase)
    return CARDS[card - 1]['words'][matches[0]][0]

def txt(x, y, s, fs=15, color=LW, cls='', d=0):
    anim = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ''
    return f'<text{anim} x="{x}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(s)}</text>'

def caption(s, d=0.5, y=275):
    return txt(180, y, s, 15, LIME, 'fade', d)

def cell(x, y, v, state='on'):
    color = {'on': LW, 'off': MID, 'hit': LIME, 'bad': CORAL}[state]
    ink = MUT if state == 'off' else G
    return f'<rect x="{x}" y="{y}" width="46" height="46" rx="6" fill="{color}"/><text x="{x+23}" y="{y+30}" text-anchor="middle" font-size="18" font-weight="600" fill="{ink}">{esc(v)}</text>'

def row(y=65, states=None):
    states = states or ['on'] * 6
    return ''.join(cell(19+i*54, y, n, states[i]) for i,n in enumerate(NUMS))

def ptr(x, y, label, color=LIME):
    return f'<path d="M{x} {y} l-7 11 h14 z" fill="{color}"/><text x="{x}" y="{y+28}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>'

def walk(inner, hops):
    for d, dx in reversed(hops):
        inner = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{inner}</g>'
    return inner

def swap_text(x, y, values, times, fs=18):
    parts=[]
    for i,(v,t) in enumerate(zip(values,times)):
        el=txt(x,y,v,fs,LIME if i == len(values)-1 else LW,'fade',t)
        if i < len(values)-1:
            el=f'<g class="out" style="--d:{max(0, times[i+1]-0.35):.2f}s">{el}</g>'
        parts.append(el)
    return ''.join(parts)

def code_window(lines):
    out=[f'<rect x="8" y="8" width="344" height="284" rx="12" fill="{P}" stroke="{MID}"/>']
    for i,line in enumerate(lines):
        indent=(len(line)-len(line.lstrip()))//4
        out.append(f'<text class="fade code" style="--d:{.2+i*.12:.2f}s" x="{20+indent*15}" y="{30+i*22}" font-size="13" fill="{LW}">{esc(line.strip())}</text>')
    return ''.join(out)

def panel(lines):
    return ''.join(f'<g class="up" style="--d:{.3+i*.6:.2f}s"><rect x="20" y="{30+i*65}" width="320" height="52" rx="9" fill="{P}"/>{txt(180,62+i*65,line,16,LW)}</g>' for i,line in enumerate(lines))

def animated_pairs(card, phrases, equations, default_times):
    times=[T(card,p,d) for p,d in zip(phrases,default_times)]
    return row() + txt(180,30,'target = 7',15,MUT) + swap_text(180,180,equations,times,22) + caption('Return positions, starting at 1.',times[-1]+1)

figs={}
figs['Cover']=row(states=['on','on','hit','hit','on','on'])+txt(180,35,'target = 7',16,MUT)+txt(180,165,'2 + 5 = 7',23,LIME)+caption('positions 3 and 4',.4)
figs['Example']=animated_pairs(2,['negative four and twelve','two and five'],['-4 + 12 = 8','2 + 5 = 7'],[2,5])
figs['Positions']=row(states=['on','on','hit','hit','on','on'])+''.join(txt(42+i*54,140,str(i+1),14,MUT,'fade',.3+i*.15) for i in range(6))+caption('Answer: [3, 4]',1.6)
figs['Rules']=panel(['Sorted, including duplicates','Exactly one pair, distinct positions','At most 30,000; constant extra space'])
figs['Think']=row()+txt(180,30,'target = 7',15,MUT)+txt(180,175,'-4 + 12 = 8',22,CORAL,'pop',1)+caption('What happens with a smaller partner?',2)
figs['Obvious']=animated_pairs(7,['negative four and zero','negative four and twelve','two and five'],['-4 + 0 = -4','-4 + 12 = 8','2 + 5 = 7'],[2,5,9])
figs['BruteCost']=panel(['First value: up to 29,999 partners','Next value: up to 29,998 partners','Nearly 450 million pairs in total'])
figs['KeyIdea']=row()+ptr(42,120,'left')+ptr(312,120,'right')+txt(180,190,'-4 + 12 = 8',22,CORAL,'fade',1)+caption('Too high: move the right end.',2)
figs['WhyHigh']=row(states=['on','on','on','on','on','bad'])+txt(180,160,'-4 + 12 = 8 > 7',20,CORAL,'fade',.6)+txt(180,205,'All others are at least -4.',16,LW,'fade',1.2)+caption('No partner for 12 can work.',2)
figs['WhyLow']=row(states=['bad','on','on','on','on','off'])+txt(180,160,'-4 + 9 = 5 < 7',20,CORAL,'fade',.6)+txt(180,205,'All remaining partners are at most 9.',15,LW,'fade',1.2)+caption('No remaining partner for -4 works.',2)
# Narration timings control the walk and its pointer moves.
times=[T(12,p,d) for p,d in zip(['negative four plus twelve','negative four plus nine','zero plus nine','zero plus five','two plus five'],[2,5,8,11,14])]
moves=[times[i+1]-.35 for i in range(4)]
parts=[row(),txt(180,30,'target = 7',15,MUT)]
for i,idx in enumerate([5,0,4,1]):
    parts.append(f'<g class="fade" style="--d:{moves[i]:.2f}s">{cell(19+idx*54,65,NUMS[idx],"off")}</g>')
parts.append(f'<g class="pop" style="--d:{times[-1]:.2f}s">{cell(127,65,2,"hit")}{cell(181,65,5,"hit")}</g>')
parts.append(walk(ptr(150,120,'left'),[(moves[1],-54),(moves[3],-54)]))
parts.append(walk(ptr(204,120,'right'),[(moves[0],54),(moves[2],54)]))
parts.append(swap_text(180,200,['-4 + 12 = 8','-4 + 9 = 5','0 + 9 = 9','0 + 5 = 5','2 + 5 = 7'],times,22))
parts.append(caption('Return [3, 4].',times[-1]+1.2))
figs['Walk']=''.join(parts)
src=open(os.path.join(HERE,'solution.py')).read().splitlines()
start=src.index('def two_sum(numbers, target):')
end=next(i for i in range(start+1,len(src)) if not src[i].strip())
figs['Code']=code_window(src[start:end])
figs['Cost']=(txt(180,25,'comparisons at 30,000 numbers',14,MUT)+txt(180,58,'every pair: up to 449,985,000',16,LW,'fade',.3)+f'<rect class="grow" style="--d:.5s" x="16" y="70" width="328" height="24" rx="4" fill="{CORAL}"/>'+txt(180,145,'inward walk: at most 29,999',16,LW,'fade',1)+f'<rect class="grow" style="--d:1.2s" x="16" y="158" width="0.022" height="24" fill="{LIME}"/>'+txt(180,215,'Bars drawn to the same scale.',14,MUT,'fade',1.6)+caption('Constant extra space.',2.0))
figs['WatchOut']=row(states=['on','on','hit','hit','on','on'])+txt(150,145,'2',15,MUT)+txt(204,145,'3',15,MUT)+txt(180,170,'zero-based indexes',13,MUT)+txt(180,205,'add 1 to each index',18,LIME,'fade',1)+caption('Return [3, 4], not [2, 3].',2)
os.makedirs(OUT,exist_ok=True)
for name,body in figs.items():
    assert '{' not in body and '}' not in body
    with open(os.path.join(OUT,name+'.astro'),'w') as f:
        f.write(body+'\n')
print(len(figs), 'figures')
