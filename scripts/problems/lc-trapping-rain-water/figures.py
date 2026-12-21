"""Generate animated SVG fragments for Trapping Rain Water."""
import json
import os
import re
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
MAN = os.path.join(ROOT, 'public/shorts/lc-trapping-rain-water/audio/manifest.json')
CARDS = json.load(open(MAN))['cards'] if os.path.exists(MAN) else None
G, P, MID, LW, LIME, CORAL, MUT = '#00463c', '#003a32', '#0f5a4d', '#e6f5c8', '#b9e769', '#ff6f59', '#c4d8cc'
H = [3, 0, 2, 0, 4]

def esc(s):
    return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('{','&#123;').replace('}','&#125;')

def T(card, phrase, default=1.0, nth=0):
    if not CARDS:
        return default
    words = [re.sub(r'[^a-z0-9]', '', w.lower()) for w in CARDS[card-1]['text'].split()]
    target = [re.sub(r'[^a-z0-9]', '', w.lower()) for w in phrase.split()]
    hits = [i for i in range(len(words)-len(target)+1) if words[i:i+len(target)] == target]
    if len(hits) > nth:
        return CARDS[card-1]['words'][hits[nth]][0]
    raise ValueError((card, phrase, nth))

def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'

def txt(x,y,s,fs=15,fill=LW,anchor='middle',extra=''):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}" {extra}>{esc(s)}</text>'

def caption(s,d=0.5,y=280,color=LIME):
    return g('fade',d,txt(180,y,s,15,color))

def chart():
    out = [f'<path d="M30 210 H330" stroke="{MID}" stroke-width="3"/>']
    for i,h in enumerate(H):
        x=50+i*60
        out.append(f'<rect x="{x-20}" y="{210-h*32}" width="40" height="{h*32}" rx="3" fill="{LW}"/>')
        out.append(txt(x,230,str(h),14,MUT))
    return ''.join(out)

def water(i,d):
    level=[3,3,3,3,3][i]
    h=H[i]
    if level <= h: return ''
    x=50+i*60
    return g('fade',d,f'<rect x="{x-20}" y="{210-level*32}" width="40" height="{(level-h)*32}" fill="{LIME}" fill-opacity=".7"/>')

def pointer(i,label,color=LIME):
    x=50+i*60
    return f'<path d="M{x} 236 l-7 10 h14 z" fill="{color}"/>'+txt(x,263,label,13,color)

def walk(inner,hops):
    for d,dx in hops[::-1]:
        inner=f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{inner}</g>'
    return inner

def swap_text(x,y,values,times,fs=17):
    out=[]
    for i,(v,t) in enumerate(zip(values,times)):
        el=g('fade',t,txt(x,y,v,fs,LIME))
        if i+1<len(values): el=g('out',times[i+1]-.1,el)
        out.append(el)
    return ''.join(out)

def panel(lines):
    out=[]
    for i,line in enumerate(lines):
        y=20+65*i
        out.append(g('up',.3+i*.6,f'<rect x="12" y="{y}" width="336" height="52" rx="8" fill="{P}"/>'+txt(180,y+32,line,15,LW)))
    return ''.join(out)

def code_window(lines):
    out=[f'<rect x="8" y="8" width="344" height="284" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>']
    for i,line in enumerate(lines):
        ind=(len(line)-len(line.lstrip()))//4
        out.append(g('fade',.2+i*.08,txt(20+ind*14,31+i*21,line.strip(),13,LW,'start','class="code"')))
    return ''.join(out)

def source(fn):
    lines=open(os.path.join(HERE,'solution.py')).read().splitlines()
    i=next(i for i,l in enumerate(lines) if l.startswith('def '+fn+'('))
    result=[lines[i]]
    for line in lines[i+1:]:
        if not line.strip() or not line.startswith(' '): break
        result.append(line)
    return result

fig={}
fig['Cover']=chart()+water(1,.3)+water(2,.6)+water(3,.9)+caption('[3, 0, 2, 0, 4]  →  7 units',1.2)
fig['RainFalls']=chart()+water(1,1)+water(2,2)+water(3,3)+caption('3 + 1 + 3 = 7 units',3.5)
fig['ColumnLevel']=chart()+g('fade',1,f'<path d="M50 114 H290" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>')+water(2,2)+caption('At height 2: one unit above it.',2.5)
fig['Rules']=panel(['1 to 20,000 bars', 'Heights are zero or more', 'Each bar has width one', 'Count water, not bar area'])
fig['ThinkWalls']=chart()+g('fade',1,f'<rect x="{150}" y="110" width="40" height="103" fill="none" stroke="{CORAL}" stroke-width="3"/>')+caption('What stops the water on each side?',2)
fig['ThinkHeight']=chart()+g('fade',1,txt(50,85,'3',18,LIME))+g('fade',1.7,txt(290,62,'4',18,LIME))+g('fade',2.4,txt(170,100,'level ?',18,CORAL))
fig['BruteScan']=chart()+g('draw',1,'<path pathLength="1" d="M170 84 H50" fill="none" stroke="#b9e769" stroke-width="3"/>')+g('fade',1.5,txt(80,50,'look left: highest 3',15,LIME,'start'))+g('draw',2,'<path pathLength="1" d="M170 96 H290" fill="none" stroke="#c4d8cc" stroke-width="3"/>')+g('fade',2.5,txt(80,75,'look right: highest 4',15,LIME,'start'))+water(2,3)+caption('min(3, 4) − 2 = 1',3.6)
fig['BruteRepeat']=panel(['For each bar: search left', 'Search right again', '20,000 bars: about 400 million', 'The same bars get reread'])
fig['ArraysIdea']=panel(['Save the highest from the left', 'Save the highest from the right', 'At each bar, use the smaller height', 'One pass in each direction'])
ta=T(11,'From the left',1); tn=T(11,'three three three three and four',2); tb=T(11,'From the right',3); tc=T(11,'Take the smaller height',4)
fig['ArraysWalk']=chart()+g('fade',ta,txt(8,28,'left',13,LIME,'start'))+''.join(g('fade',tn+i*.45,txt(50+i*60,28,v,15,LIME)) for i,v in enumerate(['3','3','3','3','4']))+g('fade',tb,txt(8,51,'right',13,MUT,'start'))+''.join(g('fade',tb+(.25+i*.2),txt(50+i*60,51,'4',15,MUT)) for i in range(5))+water(1,tc)+water(2,tc+.5)+water(3,tc+1)+caption('Saved heights avoid rescanning.',tc+1.5)
fig['ArraysCost']=panel(['Old: quadratic time', 'Saved heights: linear time', 'Two lists: linear extra space', 'Can we keep less?'])
fig['KeyIdea']=chart()+g('fade',1,pointer(0,'left'))+g('fade',1.3,pointer(4,'right',MUT))+caption('Keep the highest seen at each end.',2)
fig['WhySafe']=chart()+g('fade',1,txt(50,68,'left max 3',14,LIME))+g('fade',2,txt(290,47,'right max 4',14,MUT))+g('fade',3,f'<path d="M50 114 H290" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>')+water(2,4)+caption('A right wall at least 3 already exists.',4.5)
# Two separate narrated pieces of the same exact trace.
t0=T(15,'Left sees three',1); t1=T(15,'Right sees four',3)
fig['WalkEnds']=chart()+g('fade',t0,walk(pointer(1,'left'),[(t0+1,-60)]))+g('fade',t1,walk(pointer(3,'right',MUT),[(t1+1,60)]))+swap_text(180,32,['left max 3, right max 0','left max 3, right max 4'],[t0,t1],15)+caption('Both end bars add zero.',t1+.8)
times=[T(16,'add three',1),T(16,'add one',3),T(16,'add three',5,nth=1)]
fig['WalkGaps']=chart()+''.join(water(i,t) for i,t in zip([1,2,3],times))+walk(pointer(4,'left'),[(times[1],-60),(times[2],-60),(times[2]+1.3,-60)])+g('fade',.2,txt(230,80,'right',13,MUT))+swap_text(180,35,['+3  total 3','+1  total 4','+3  total 7'],times,18)+caption('Every bar is settled once.',times[2]+1)
lines=source('trap')
fig['CodeFirst']=code_window(lines[:7])
fig['CodeLast']=code_window(lines[7:])
fig['Cost']=panel(['Scan each side again: O(n²)', 'Saved heights: O(n) space', 'Two pointers: O(n) time', 'Only a few numbers: O(1) space'])
fig['WatchOut']=chart()+g('fade',1,txt(180,28,'height 2 is not a wall of 3',15,CORAL))+water(2,2)+caption('Update the maximum before subtracting.',3)
os.makedirs(OUT,exist_ok=True)
for name,body in fig.items():
    assert '{' not in body and '}' not in body
    open(os.path.join(OUT,name+'.astro'),'w').write(body+'\n')
print(len(fig),'figures')
