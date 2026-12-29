# hand-made armor and shield typed in the equipment tab: numbers count, the menu shows them, they survive a reload
# usage: python -I -X utf8 tests/custom_armor_test.py [theme] [shot.png]
import pathlib,sys,json
from playwright.sync_api import sync_playwright
TH=sys.argv[1] if len(sys.argv)>1 else 'ff';URL=(pathlib.Path(__file__).resolve().parent.parent/'index.html').as_uri()
C={'id':'c1','name':'T','owner':'me','level':5,'attr':{'dex':8,'ins':8,'mig':8,'wlp':8},'classes':[],'equip':{}}
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True,args=['--disable-3d-apis']);pg=b.new_page(viewport={'width':1400,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.evaluate("s=>{localStorage.clear();for(const k in s)localStorage.setItem(k,s[k])}",{'fu.fbcfg':'offline','fu.user':'me','fu.gfv':'0','fu.theme':json.dumps(TH),'fu.sheet.cur':'"c1"','fu.chars':json.dumps({'c1':C})});pg.reload();pg.wait_for_timeout(2000)
    pg.evaluate("()=>{document.getElementById('title')?.remove();tab='eq';render()}")
    st=lambda:pg.evaluate("()=>{const d=derive(C());return[d.def,d.mdef,d.init]}");d0=st()
    def put(path,v):
        pg.evaluate("p=>{const e=document.querySelector(`[data-b=\"${p}\"]`);e.closest('details').open=true}",path);e=pg.locator(f'[data-b="{path}"]').first
        if e.evaluate("e=>e.tagName")=='SELECT':e.evaluate("(e,v)=>{e.value=v;for(const t of['input','change'])e.dispatchEvent(new Event(t,{bubbles:true}))}",v)
        else:e.fill(v);e.press('Tab')
    for k,v in [('armor.name','용비늘 갑옷'),('armor.base','12'),('armor.martial','1'),('armor.def','1'),('armor.mdef','2'),('armor.init','-3'),('armor.sp','화염 피해에 저항'),('shield.name','거울 방패'),('shield.def','2'),('shield.mdef','1')]:put('equip.'+k,v)
    d1=st();pg.wait_for_timeout(600);pg.reload();pg.wait_for_timeout(2000);pg.evaluate("()=>{document.getElementById('title')?.remove();tab='eq';render()}");d2=st()
    lab=pg.evaluate("()=>['armor','shield'].map(k=>document.querySelector(`select[data-${k}]`).selectedOptions[0].textContent)")
    if len(sys.argv)>2:
        pg.evaluate("()=>document.querySelectorAll('[data-b^=\"equip.armor\"],[data-b^=\"equip.shield\"]').forEach(e=>e.closest('details').open=true)");pg.locator('select[data-armor]').first.evaluate("e=>e.closest('.slotc').scrollIntoView({block:'start'})");pg.wait_for_timeout(500);pg.screenshot(path=sys.argv[2])
    pg.locator('select[data-armor]').first.evaluate("e=>{e.value=RULES.armor.find(a=>a.n!=='방어구 없음'&&!a.mil).n;e.dispatchEvent(new Event('change',{bubbles:true}))}");nm=pg.evaluate("()=>C().equip.armor.name");b.close()
R=[(f'before {d0}',d0==[8,8,0]),(f'custom numbers {d1}',d1==[15,11,-3]),('kept after reload',d2==d1),(f'menu shows them {lab}','용비늘 갑옷' in lab[0] and '거울 방패' in lab[1]),(f'back to a rulebook armor: {nm}',nm and nm!='용비늘 갑옷'),(f'no page errors {errs[:2]}',not errs)]
for t,ok in R:print('PASS' if ok else 'FAIL',TH,t)
sys.exit(0 if all(ok for _,ok in R) else 1)
