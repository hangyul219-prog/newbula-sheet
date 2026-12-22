# the sheet's game screens (tools/sheet): every page, equipment preview = what equipping really does, game dialogs, creation, level-up, keys, guide
# usage: python -I -X utf8 tests/sheet_screens_test.py [theme] [WxH]      SX_CHROMIUM=1 uses the bundled browser instead of Edge
import json, os, pathlib, sys
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).parent; TH = sys.argv[1] if len(sys.argv) > 1 else 'octo'; W, H = map(int, (sys.argv[2] if len(sys.argv) > 2 else '1440x810').split('x')); U = (D.parent / 'index.html').as_uri(); R = []
COVER = "()=>{const a=document.querySelector('.sx-art')?.getBoundingClientRect();if(!a?.width)return [];return [...document.querySelectorAll('.sx-win,.sx-nav,.sx-heroes>*')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>a.left+1&&r.left<a.right-1&&r.bottom>a.top+1&&r.top<a.bottom-1}).map(e=>e.className)}"
def ok(lab, c, v=''): R.append(bool(c)); print('OK  ' if c else 'FAIL', lab, '' if c else json.dumps(v, ensure_ascii=False)[:400])
with sync_playwright() as p:
    b = p.chromium.launch(**({} if os.environ.get('SX_CHROMIUM') else {'channel': 'msedge'})); pg = b.new_context(viewport={'width': W, 'height': H}).new_page(); errs = []; native = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: (native.append(d.message), d.dismiss())); E = pg.evaluate; w = pg.wait_for_timeout
    def enter(): w(1200); pg.keyboard.press('Enter'); w(1000)
    pg.goto(U); E("s=>{localStorage.clear();for(const k in s)localStorage.setItem(k,s[k])}", {'fu.user': 'P1', 'fu.role': 'pl', 'fu.room': '', 'fu.fbcfg': 'offline', 'fu.theme': json.dumps(TH), 'fu.tut.seen': '1'}); pg.reload(); enter()
    ok('empty: the first-hero screen', pg.locator('.sx-card.none').is_visible())
    # ---- creation, all by clicks
    pg.locator('.sx-card [data-act="wizard"]').click(); nx = lambda: (pg.click('#modal [data-act="wnext"]'), w(120))
    pg.click('#modal [data-v="custom"]'); nx(); pg.fill('#w-identity', '왕국을 떠난 기사'); ok('the preview follows the typing', W < H or pg.inner_text('.sx-prev .idn') == '왕국을 떠난 기사'); nx()
    pg.click('#modal .wc >> nth=0'); nx(); pg.fill('#w-origin', '왕도'); nx(); pg.click('#modal [data-v="다크블레이드"]'); pg.click('#modal [data-v="엘리멘탈리스트"]'); nx()
    for _ in range(3): pg.click('#modal [data-act="wsl"][data-c="다크블레이드"][data-v="1"]:not(:disabled) >> nth=0')
    for _ in range(2): pg.click('#modal [data-act="wsl"][data-c="엘리멘탈리스트"][data-s="원소 마법"][data-v="1"]')
    nx(); pg.click('#modal [data-act="wtype"] >> nth=1')
    for k in ('dex', 'ins', 'mig', 'wlp'): pg.click(f'#modal [data-da="{k}"]:not(:disabled):not(.on) >> nth=0')
    ok('dice are dealt out by buttons', E("()=>wizValid('attr')"), E("()=>W.attr")); nx()
    z = E("()=>wGear().cost"); pg.click('.sx-shelf [data-buy="철제 너클"]'); w(150); ok('the shop buys', E("()=>[W.gear.main,wGear().cost]") == ['철제 너클', z + 150], E("()=>[W.gear,wGear().cost]"))
    pg.click('.sx-shop [data-sl="shield"]'); w(150); pg.click('.sx-shelf .sx-r:not(:disabled) >> nth=1'); w(150); ok('and never past the 500 zenit', E("()=>!!W.gear.shield&&wGear().cost<=500&&[...document.querySelectorAll('.sx-shelf [data-buy]:not(:disabled)')].length>1")); nx()
    for _ in range(2): pg.click('#modal [data-act="wspell"]:not(.on) >> nth=0'); w(60)
    nx(); pg.fill('#w-name', "레온'<b>"); pg.click('#modal [data-act="wfinish"]'); w(500); ok('the hero is born', E("()=>{const c=C();return !!c&&c.name===\"레온'<b>\"&&c.spells.length===2&&c.equip.main.name==='철제 너클'&&!!document.querySelector('.cel')}"), E("()=>C()?.name")); E("()=>{document.querySelector('#fxo').innerHTML=''}")
    # ---- pages
    for t in ('ov', 'roll', 'cls', 'eq', 'sp', 'bd', 'img', 'memo'):
        pg.locator(f'.sx-nav [data-tab="{t}"]').click(); w(450); v = E("""()=>{const q=[...document.querySelectorAll('.sx *')].filter(e=>e.childElementCount===0&&(e.textContent||'').trim()&&e.getBoundingClientRect().width).filter(e=>{const r=e.getBoundingClientRect();let p=e.parentElement,sc=false;while(p){if(/auto|scroll|hidden/.test(getComputedStyle(p).overflowX+getComputedStyle(p).overflowY)&&!p.matches('#app>.sx'))sc=true;p=p.parentElement}return !sc&&!e.closest('.sx-word')&&(r.right>innerWidth+1||r.left<-1||(innerWidth>innerHeight&&r.bottom>innerHeight+1))}).map(e=>e.textContent.trim().slice(0,20));return [document.querySelector('.sx')?.dataset.page,q]}""")
        ok(f'page {t}: drawn, nothing off the screen', v[0] == t and not v[1], v)
        if W > H: c = E(COVER); ok(f'page {t}: no window over the hero', not c, c)
    # ---- equipment: preview = result
    pg.locator('.sx-nav [data-tab="eq"]').click(); w(200)
    bad = E("""()=>{const out=[];for(const sl of['main','off','armor','shield','acc'])for(const x of SX.cands(C(),sl).filter(x=>!x.no&&x.n!==(C().equip[sl]?.name||'')).slice(0,14)){const keep=JSON.stringify(C()),t=SX.tryOn(sl,x.n);if(JSON.stringify(C())!==keep){out.push(['preview changed the hero',sl,x.n]);continue}SX.feed(sl,x.n);const a=JSON.stringify(SX.nums(C()));if(a!==JSON.stringify(t.v)||!SX.sim&&(C().equip[sl]?.name||'')!==x.n&&x.n!=='방어구 없음')out.push([sl,x.n,a,JSON.stringify(t.v)]);CH[cur]=JSON.parse(keep)}save(1);render();return out}""")
    ok('equipment preview equals the real result, and leaves the hero alone', not bad, bad[:3])
    pg.click('.sx-r.slot[data-v="armor"]'); w(150); pg.locator('.sx-ca .sx-r:not(.on):not(.no)').first.click(); w(150); n = E("()=>SX.s.eqn"); pg.click('.sx-cmp .sx-go'); w(200); ok('equip by clicks', E("()=>C().equip.armor.name") == n, n)
    # ---- resources, bonds, dialogs
    h = E("()=>C().hp"); pg.click('.sx-g.hp'); pg.fill('#adj-hp', '7'); pg.click('.sx-adj [data-s="-1"]'); w(150); ok('HP is lowered from the gauge', E("()=>C().hp") == h - 7, [h, E("()=>C().hp")]); pg.keyboard.press('Escape'); w(100)
    pg.locator('.sx-nav [data-tab="bd"]').click(); w(200); pg.click('[data-act="addbond"]'); w(150); pg.fill('.sx-bond input', '미라'); pg.click('.emo [data-v="존경"]'); w(150); pg.click('.emo [data-v="증오"]'); w(150); ok('a bond by clicks', E("()=>{const b=C().bonds[0];return b.to==='미라'&&b.adm==='존경'&&b.aff==='증오'&&bondStr(b)===2}"), E("()=>C().bonds"))
    pg.click('[data-act="delbond"]'); ok('our own question window', pg.locator('.sx-ask').is_visible()); pg.keyboard.press('Escape'); w(150); ok('Esc keeps the bond', E("()=>C().bonds.length===1&&!document.querySelector('.sx-ask')"))
    pg.click('[data-act="delbond"]'); pg.click('.sx-ask [data-q="1"]'); w(200); ok('yes removes it', E("()=>C().bonds.length") == 0)
    # ---- roll
    pg.locator('.sx-nav [data-tab="roll"]').click(); w(200); pg.click('.sx-table .sx-go'); pg.wait_for_function("()=>last&&!last._anim&&!TRAY.busy", timeout=15000); w(300); ok('the dice land and show a total', E("()=>+document.querySelector('.t-total')?.textContent===last.total")); E("()=>document.querySelectorAll('.opp,.oppo,#opp').forEach(x=>x.remove())")
    # ---- level-up
    E("()=>{document.querySelectorAll('#modal>*').forEach(x=>x.remove());C().exp=10;tab='ov';save(1);render()}"); L = E("()=>C().level"); pg.locator('.sx [data-act="levelup"]').click(); w(200); pg.click('#modal [data-act="lcls"] >> nth=0'); pg.click('#modal [data-act="lnext"]'); w(120); pg.click('#modal [data-act="lskill"]:not(.dis) >> nth=0'); w(120)
    pv = E("()=>[...document.querySelectorAll('.sx-prev .sx-vs>div')].map(d=>+(d.querySelector('strong')||d.querySelector('b')).textContent)"); pg.click('#modal [data-act="lnext"]'); w(120)
    if pg.locator('#modal [data-act="lspell"]').count(): pg.click('#modal [data-act="lspell"] >> nth=0'); pg.click('#modal [data-act="lnext"]'); w(120)
    pg.click('#modal [data-act="lfinish"]'); w(400); ok('level-up, and the preview told the truth', E("()=>C().level") == L + 1 and (W < H or pv == E("()=>{const d=derive(C());return [d.maxHp,d.maxMp,d.maxIp]}")), [pv, E("()=>{const d=derive(C());return [d.maxHp,d.maxMp,d.maxIp]}")]); E("()=>{document.querySelector('#fxo').innerHTML=''}")
    # ---- keys + menu
    t0 = E("()=>tab"); pg.keyboard.press('ArrowRight'); w(120); ok('→ turns the page', E("()=>tab") != t0); pg.keyboard.press('e'); w(150); ok('E opens the forms', pg.locator('.sx-leg').is_visible())
    for t in ('ov', 'roll', 'cls', 'eq', 'sp', 'bd', 'img', 'memo'): E("t=>{tab=t;render()}", t); w(80)
    ok('forms stay open from page to page', pg.locator('.sx-leg').is_visible()); pg.keyboard.press('e'); w(150); pg.keyboard.press('Escape'); w(200); ok('Esc opens the menu', pg.locator('.sx-menu').is_visible())
    E("()=>SX.pick('set')"); w(100); o = E("()=>SX.th()"); E("()=>SX.pick('theme')"); w(400); ok('the theme changes from the menu', E("()=>SX.th()") != o and pg.locator('.sx-menu').is_visible()); pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); w(150); ok('Esc twice closes it', pg.locator('.sx-menu').count() == 0)
    E("()=>SX.pick('net')"); w(150); ok('the room code is asked in our window', pg.locator('.sx-ask input').is_visible()); pg.keyboard.press('Escape'); w(150)
    # ---- guide: every step finds its place
    miss = E("""async()=>{const out=[];for(const ch of TUT_CH){if(ch.need&&!ch.need())continue;for(const s of ch.steps){if(!s.sel)continue;s.go?.();await new Promise(r=>setTimeout(r,60));let t=null;try{t=typeof s.sel==='function'?s.sel():document.querySelector(s.sel)}catch(e){}if(!t||!t.getBoundingClientRect().width)out.push(ch.n+' / '+s.t);if(!cur){cur=Object.keys(CH)[0];render()}}}SX.menu(false);return out}""")
    ok('every guide step points at something', not miss, miss)
    # ---- lobby
    E("()=>SX.pick('lobby')"); w(300); ok('back to the hero screen', pg.locator('.sx-heroes .sx-h.on').is_visible()); c = E(COVER) if W > H else []; ok('hero select: no window over the hero', not c, c); pg.click('.sx-card [data-act="delc"]'); pg.click('.sx-ask [data-q="1"]'); w(300); ok('a hero is deleted after our question', E("()=>Object.keys(CH).length") == 0)
    ok('the browser never asked anything itself', not native, native); ok('no page errors', not errs, errs[:4]); b.close()
print(sum(R), '/', len(R)); sys.exit(0 if all(R) else 1)
