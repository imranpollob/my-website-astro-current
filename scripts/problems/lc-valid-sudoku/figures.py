"""Generate inner SVG figures for Valid Sudoku."""
import os, sys, json, re
from html import escape

OUT = sys.argv[1]
P, MID, LW, LIME, CORAL, G, MUT = '#003a32', '#0f5a4d', '#e6f5c8', '#b9e769', '#ff6f59', '#00463c', '#c4d8cc'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
path = os.path.join(ROOT, 'public/shorts/lc-valid-sudoku/audio/manifest.json')
manifest = json.load(open(path))['cards'] if os.path.exists(path) else []
def timing(title, word, occurrence=1, default=2):
    for card in manifest:
        if card['text'].startswith(title):
            tokens = card['text'].split()
            hits = [i for i,w in enumerate(tokens) if re.sub(r'[^a-z]', '', w.lower()) == word.lower()]
            if len(tokens) == len(card['words']) and len(hits) >= occurrence:
                return card['words'][hits[occurrence-1]][0]
    return default

def text(x,y,s,size=15,color=LW,cls='',delay=0,anchor='middle'):
    attrs = f' class="{cls}" style="--d:{delay:.2f}s"' if cls else ''
    return f'<text{attrs} x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{escape(str(s))}</text>'
def cap(s,delay=1): return text(180,280,s,15,LIME,'fade',delay)
def panel(x,y,w,h,color=P): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{color}"/>'
def grid(highlights=(), reveal=0.2, conflict=False):
    out=[]; x0=63; y0=12; z=26
    vals={(0,0):'4',(0,3):'7',(1,1):'4' if conflict else '2'}
    for r in range(9):
        for c in range(9):
            fill=CORAL if (r,c) in highlights and conflict else LIME if (r,c) in highlights else MID
            out.append(f'<rect x="{x0+c*z}" y="{y0+r*z}" width="24" height="24" rx="2" fill="{fill}"/>')
            if (r,c) in vals:
                out.append(text(x0+c*z+12,y0+r*z+17,vals[r,c],15,G if (r,c) in highlights else LW,'fade',reveal))
    for k in (3,6):
        out.append(f'<path d="M{x0+k*z-1} {y0} v234 M{x0} {y0+k*z-1} h234" stroke="{LW}" stroke-width="2"/>')
    return '\n'.join(out)
def boxes(lines):
    out=[]
    for i,(title,body) in enumerate(lines):
        y=12+i*70
        out += [f'<g class="up" style="--d:{0.3+i*.5}s">',panel(15,y,330,58),text(30,y+23,title,15,LIME,anchor='start'),text(30,y+45,body,14,LW,anchor='start'),'</g>']
    return '\n'.join(out)
def focus(r,c,at,until=None,color=LIME):
    x=63+c*26; y=12+r*26
    item=f'<rect class="fade" style="--d:{at:.2f}s" x="{x}" y="{y}" width="24" height="24" rx="2" fill="none" stroke="{color}" stroke-width="3"/>'
    if until is not None:
        item=f'<g class="out" style="--d:{until:.2f}s">{item}</g>'
    return item

def changing(labels,times,last_color=CORAL):
    out=[]
    for i,(label,t) in enumerate(zip(labels,times)):
        v=text(180,263,label,15,last_color if i==len(labels)-1 else LW,'fade',t)
        if i < len(labels)-1:v=f'<g class="out" style="--d:{times[i+1]-.35:.2f}s">{v}</g>'
        out.append(v)
    return '\n'.join(out)
fig={}
fig['Cover']=grid([(0,0),(1,1)],conflict=True)+cap('Repeated 4 in one box → false')
fig['Problem']=grid([(0,0),(1,1)],conflict=True)+cap('Same box, same digit: invalid',1.3)
fig['Rules']=boxes([('Nine rows and nine columns','Each cell is a digit or a dot.'),('Nine boxes','Each box is three by three.'),('Only filled cells count','Validity does not promise a solution.')])+cap('Dots do not count as digits.',2)
fig['Think']=grid()+cap('What must be checked for every digit?')
fig['Obvious']=grid(conflict=True)+focus(0,0,0.5)+f'<g class="out" style="--d:2.40s"><rect class="fade" style="--d:1s" x="63" y="12" width="232" height="24" fill="none" stroke="{LIME}" stroke-width="3"/></g>'+f'<g class="out" style="--d:4.40s"><rect class="fade" style="--d:2.50s" x="63" y="12" width="24" height="232" fill="none" stroke="{LIME}" stroke-width="3"/></g>'+f'<rect class="fade" style="--d:4.50s" x="63" y="12" width="76" height="76" fill="none" stroke="{CORAL}" stroke-width="3"/>'+changing(['Start at the first 4','Compare its row and column','Compare its box'],[1,2.5,4.5])
fig['Repeated']=boxes([('First filled cell','Search its row, column and box.'),('Next filled cell','Search those regions again.'),('Repeated work','Overlapping regions get searched again.')])+cap('Many comparisons revisit cells.',2)
fig['KeyIdea']=boxes([('Rows','Remember digits already seen in each row.'),('Columns','Remember digits already seen in each column.'),('Boxes','Remember digits already seen in each box.')])+cap('Check first. Then remember.',2)
fig['Why']=boxes([('Earlier digit','Remembered in all three regions.'),('Later matching digit','Its row, column or box already knows it.'),('No match anywhere','Add it to all three collections.')])+cap('Every repeat has a later digit.',2)
title='Follow the first two digits.'
t1=timing(title,'four',default=2);t2=timing(title,'seven',default=5);t3=timing(title,'remember',occurrence=2,default=7)
def mini_sets(lines, at, until=None, start=0):
    body = []
    for i, (name, contents) in enumerate(lines):
        y = 37 + (i + start) * 59
        body += [panel(245,y,105,50), text(255,y+20,name,13,MUT,anchor='start'), text(255,y+40,contents,14,LIME,anchor='start')]
    element = f'<g class="fade" style="--d:{at:.2f}s">'+''.join(body)+'</g>'
    return f'<g class="out" style="--d:{until:.2f}s">{element}</g>' if until else element
fig['WalkStart']='<g transform="translate(-12 36) scale(.65)">'+grid(conflict=True)+focus(0,0,t1,t2-.35)+focus(0,3,t2)+'</g>'+mini_sets([('row 0','4'),('column 0','4'),('box 0','4')],t1,t2-.35)+mini_sets([('row 0','4, 7'),('column 3','7'),('box 1','7')],t2)+changing(['Remember 4 in three sets','Remember 7 in three sets'],[t1,t2],LIME)
title='The next four reveals the conflict.'
t1=timing(title,'row',default=3); t2=timing(title,'column',default=5);t3=timing(title,'box',default=7)
fig['WalkConflict']='<g transform="translate(-12 36) scale(.65)">'+grid(conflict=True)+focus(1,1,t1,color=CORAL)+focus(0,0,t3,color=CORAL)+'</g>'+mini_sets([('row 1','empty'),('column 1','empty')],t1)+mini_sets([('box 0','4 seen')],t3,start=2)+changing(['Row 1: no 4','Column 1: no 4','Box 0: 4 already seen → false'],[t1,max(t1+.8,t2),max(t2+.8,t3)])
fig['BoxIndex']=boxes([('Row group','row divided by 3, rounded down'),('Column group','column divided by 3, rounded down'),('Box number','row group × 3 + column group')])+cap('Rows 0 to 2 and columns 0 to 2 → box 0',2)
fig['Code']=boxes([('For each cell','Skip dots; find the box number.'),('Check all three sets','If the digit appears, return false.'),('Otherwise remember it','Add to row, column and box sets.'),('After the last cell','Return true.')])
fig['Cost']=boxes([('Repeated comparisons','For each filled cell, scan its regions.'),('Remembered digits','At most 81 cells, three lookups each.'),('Fixed board','Both time and space are bounded.')])+cap('One scan avoids repeated region scans.',2)
fig['Watch']=grid([(0,0),(1,1)],conflict=True)+cap('Checking rows and columns alone misses this.',1.5)
os.makedirs(OUT, exist_ok=True)
for name,body in fig.items():
    assert '{' not in body and '}' not in body
    with open(os.path.join(OUT,name+'.astro'),'w') as f:f.write(body+'\n')
print(len(fig),'figures')
