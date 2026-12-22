# inserts the sheet's game screens (sx.css + pmgl.js + sx.js) before </body>; re-runnable (replaces its own block)
# usage: python -I -X utf8 tools/sheet/sx_apply.py index.html
# sx.css shorthand: "24u" = 24 units of the 1600x900 stage. Declarations become !important inside @layer sx, which outranks the older unlayered !important theme rules.
# "!n" at the end keeps a declaration plain. tools/sheet/pmgl.js is a copy of the play tool's tools/pausemenu/pmgl.js (the painted night sea behind the FF menu).
import sys,pathlib,re,base64
p=pathlib.Path(sys.argv[1]);D=pathlib.Path(__file__).parent;b=p.read_bytes().decode()
rd=lambda n:(D/n).read_bytes().replace(b'\r\n',b'\n').decode()
S='<style id="sx-css">';E='<!--/sx-->'
if S in b:i=b.index(S);b=b[:i]+b[b.index(E,i)+len(E):]
emb=re.search(r'--mtp-emb:(url\([^)]*\))',b)[1];vil=re.search(r'--ots-bg:(url\([^)]*\))',b)[1]
u=lambda c:re.sub(r'(?<![\w#.\-])(-?\d*\.?\d+)u\b',r'calc(\1*var(--u))',c)
c=u(re.sub(r'/\*.*?\*/','',rd('sx.css'),flags=re.S))
def split(t):
    o=[];d=0;q='';s=''
    for ch in t:
        if q:q='' if ch==q else q
        elif ch in '"\'':q=ch
        elif ch=='(':d+=1
        elif ch==')':d-=1
        if ch==';' and not d and not q:o.append(s);s=''
        else:s+=ch
    return [x.strip() for x in o+[s] if x.strip()]
def imp(m):
    o=[]
    for x in split(m[1]):
        if x.endswith('!n'):x=x[:-2].strip()
        elif not x.startswith('--') and '!important' not in x:x+='!important'
        o.append(x)
    return '{'+';'.join(o)+'}'
i=c.index('@keyframes');rules,keys=c[:i]+u(re.sub(r'/\*.*?\*/','',rd('themes.css'),flags=re.S)),c[i:]
rules=re.sub(r'\{([^{}]*)\}',imp,rules)
# ui/*.webp: windows, strips, paper, paint and the chart, modelled and lit in Blender (tools/sheet/blender) -> --ui-<name>
ui=''.join('--ui-%s:url(data:image/webp;base64,%s);'%(f.stem.replace('_','-'),base64.b64encode(f.read_bytes()).decode()) for f in sorted((D/'ui').glob('*.webp')))
css=':root{--sx-emb:'+emb+';'+ui+'}\n@layer sx{'+re.sub(r'\n\s*','\n',rules)+'}\n'+keys
blk=S+css+'</style><script id="sx-js">'+rd('pmgl.js')+rd('sx.js')+'</script>'+E
k=b.rindex('</body>');b=b[:k]+blk+b[k:]
p.write_bytes(b.encode());print('ok',len(blk))
