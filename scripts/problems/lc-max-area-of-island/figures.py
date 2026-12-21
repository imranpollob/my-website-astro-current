"""Generate the figures; walk timing follows the narration manifest."""
import json
import os
import re
import sys
from html import escape

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
path = os.path.join(ROOT, 'public/shorts/lc-max-area-of-island/audio/manifest.json')
MAN = json.load(open(path)) if os.path.exists(path) else None
G, P, MID, LW, LIME, CORAL, MUT = '#00463c', '#003a32', '#0f5a4d', '#e6f5c8', '#b9e769', '#ff6f59', '#c4d8cc'
GRID = [[1,1,0,0,1],[1,0,0,1,1],[0,0,0,1,0],[1,1,0,0,0]]
A = [(0,0),(0,1),(1,0)]
B = [(0,4),(1,4),(1,3),(2,3)]
C = [(3,0),(3,1)]

def at(card, phrase, default):
    if MAN is None: return default
    norm = lambda s: re.sub(r'[^a-z0-9\']', '', s.lower())
    record = MAN['cards'][card-1]
    words = [norm(w) for w in record['text'].split()]
    parts = [norm(w) for w in phrase.split()]
    for i in range(len(words)-len(parts)+1):
        if words[i:i+len(parts)] == parts: return record['words'][i][0]
    raise ValueError((card, phrase))

def txt(x,y,s,fs=15,color=LW,anchor='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{color}">{escape(str(s))}</text>'
def g(cls,d,body): return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'
def caption(s,d=0.2): return g('fade',d,txt(180,275,s,16,LIME))
def grid():
    result=[]
    for r,row in enumerate(GRID):
        for c,v in enumerate(row):
            x,y=65+46*c,25+46*r
            result.append(f'<rect x="{x}" y="{y}" width="40" height="40" rx="6" fill="{LW if v else MID}"/>')
            result.append(txt(x+20,y+26,str(v),16,G if v else MUT))
    return ''.join(result)
def mark(rc,number,delay,color=LIME):
    r,c=rc; x,y=65+46*c,25+46*r
    return g('pop',delay,f'<rect x="{x}" y="{y}" width="40" height="40" rx="6" fill="{color}"/>'+txt(x+20,y+26,number,16,G))
def ring(rc,delay,end=None):
    r,c=rc; x,y=61+46*c,21+46*r
    body=g('fade',delay,f'<rect x="{x}" y="{y}" width="48" height="48" rx="9" fill="none" stroke="{CORAL}" stroke-width="3"/>')
    return g('out',end,body) if end is not None else body
def bar(y,label,value,width,d,color=LIME):
    return g('fade',d,txt(20,y,label,14,MUT,'start')+txt(340,y,value,14,LW,'end')+f'<rect x="20" y="{y+9}" width="{width}" height="20" rx="5" fill="{color}"/>')
def panel(lines):
    out=[]
    for i,line in enumerate(lines):
        y=20+i*53
        out.append(g('up',0.3+i*0.6,f'<rect x="18" y="{y}" width="324" height="43" rx="9" fill="{P}"/>'+txt(180,y+27,line,15,LW)))
    return ''.join(out)
def colored(order,start,step=0.35): return ''.join(mark(rc,i+1,start+i*step) for i,rc in enumerate(order))
fig={}
fig['Cover']=grid()+colored(B,.5,.25)+caption('Largest area = 4',1.8)
fig['Question']=grid()+colored(A,at(2,'three',3),.3)+colored(B,at(2,'four',6),.3)+colored(C,at(2,'bottom',10),.3)+caption('Largest area = 4',at(2,'answer',9))
fig['Corners']=grid()+ring((0,4),1.0,3.4)+ring((1,3),1.0,3.4)+caption('Corners alone do not connect.',3.5)
fig['Rules']=panel(['1 = land    0 = water','Only four directions connect','At most 50 rows and 50 columns','No land? Return 0'])
fig['Think']=grid()+colored(B,1,.25)+ring((0,4),3,5)+ring((1,3),5,7)+caption('Same island from either cell?',7)
repeat_first = at(7,'first',3)
repeat_again = at(7,'again',7)
fig['Repeated'] = (grid() + g('out', repeat_again - .4, colored(B, repeat_first, .3))
                   + ring((0,4), repeat_first, repeat_again - .4)
                   + colored([(1,3),(1,4),(0,4),(2,3)], repeat_again, .3)
                   + ring((1,3), repeat_again)
                   + caption('Same four cells, measured again.', repeat_again + 1.4))
fig['RepeatCost']=panel(['Full grid: 2,500 land cells','Start from each: 2,500 starts','Each start measures 2,500 cells','Total: 6,250,000 land visits'])
fig['KeyIdea']=grid()+colored(A,1,.35)+colored(B,3,.35)+colored(C,5,.35)+caption('Measure once, keep marks.',7)
fig['WhyWorks']=grid()+colored(B,1,.3)+ring((1,3),3)+caption('Already marked: skip this start.',5)
# The two timed walks follow the exact stack order in solution.area_from.
t=[at(11,'first cell',2),at(11,'second cell',4),at(11,'third cell',6)]
fig['WalkFirst']=grid()+''.join(mark(rc,i+1,t[i]) for i,rc in enumerate(A))+caption('First island: area 3',at(11,'three',8))
t=[at(12,'top right',2),at(12,'below',4),at(12,'left',6),at(12,'down',8)]
fig['WalkLargest']=grid()+''.join(mark(rc,i+1,t[i]) for i,rc in enumerate(B))+colored(A,.1,.1)+colored(C,at(12,'bottom',12),.3)+caption('New best: 4',at(12,'four',10))
fig['Overview']=panel(['Scan the grid for unmarked land','Mark it and put it on the stack','Pop, count, add unmarked neighbours','Keep the largest completed area'])
fig['Cost']=panel(['Full grid: 2,500 cells','Repeated: 6,250,000 land visits','Marked: 2,500 land visits','Plus four checks per land visit'])
fig['WatchOut']=grid()+ring((0,4),1,3)+ring((1,3),3)+caption('Mark on entry, before adding.',5)
for name in ('Cover','Question','Think','Repeated','KeyIdea','WhyWorks','WalkFirst','WalkLargest'):
    fig[name] += txt(180, 234, 'green numbers: visit count', 13, MUT)
os.makedirs(OUT,exist_ok=True)
for name,body in fig.items():
    assert '{' not in body and '}' not in body
    with open(os.path.join(OUT,name+'.astro'),'w') as f: f.write(body+'\n')
print(len(fig),'figures generated')
