/* ================= game feel (sheet): the open character reads like a game status screen */
// view mode (default): dropdowns, empty inputs, unticked conditions and upload buttons are hidden so the page reads as
// a status screen; E (or the EDIT chip) switches to edit mode and back. Esc (or the MENU mark) slides the old top bar down. fu.gfv='0' keeps edit mode.
const GFS={edit:localStorage.getItem('fu.gfv')==='0',
  popup(){return !!document.querySelector('.modal,#modal>*,#tut')},
  sync(){const open=!!cur&&!document.querySelector('#app .wiz,#app .wizard');const h=document.documentElement,tut=!!document.getElementById('tut');
    h.classList.toggle('gfc',open);h.classList.toggle('gfv',open&&!this.edit&&!tut);h.classList.toggle('gfs-tut',open&&tut);// the tutorial points at the bar and the ± buttons
    if(!open||this.popup())h.classList.remove('gf-top');
    let b=document.getElementById('gfs-edit'),m=document.getElementById('gfs-menu');if(!open){b?.remove();m?.remove();return}
    if(!b){b=document.createElement('button');b.id='gfs-edit';b.onclick=()=>this.toggle();document.body.append(b)}
    if(!m){m=document.createElement('button');m.id='gfs-menu';m.innerHTML='MENU<small>ESC</small>';m.onclick=()=>h.classList.toggle('gf-top');document.body.append(m)}
    if(b._ed!==this.edit){b._ed=this.edit;b.innerHTML=this.edit?'<b>DONE</b><small>E · 편집 끝내기</small>':'<b>EDIT</b><small>E · 편집</small>'}},
  syncLabels(){// empty fields are judged from their current value (the value attribute is stale after typing)
    document.querySelectorAll('#app label').forEach(l=>{const f=l.querySelector(':scope>input:not([type=checkbox]),:scope>textarea');l.classList.toggle('gfs-empty',!!f&&!String(f.value).trim())})},
  toggle(){if(this.popup())return;this.edit=!this.edit;localStorage.setItem('fu.gfv',this.edit?'0':'1');this.sync();this.syncLabels()},
  key(e){if(e.isComposing||e.keyCode===229||document.getElementById('title'))return;const t=e.target;if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)))return;
    if(!document.documentElement.classList.contains('gfc')||this.popup())return;
    if((e.key==='e'||e.key==='E'||e.key==='ㄷ')&&!e.ctrlKey&&!e.altKey&&!e.metaKey){e.preventDefault();this.toggle()}
    else if(e.key==='Escape'){e.preventDefault();document.documentElement.classList.toggle('gf-top')}}};
// list + description window (FF / Octopath style): in view mode equipment slots and spells show only their name line; the full text
// of the row under the pointer (or the one clicked) shows in a window placed in the free column beside the list, never over it.
// With no free column (narrow screens, FF's right-hand list) the row itself opens in place.
const DESC={pin:null,cur:null,rows:'#app .slotc,#app .spc',W:340,
  show(r){const h=document.documentElement;if(!h.classList.contains('gfv')||!r)return;
    if(r===this.cur&&(document.getElementById('gfs-desc')?.isConnected||r.classList.contains('gfs-open')))return;
    this.cur=r;
    document.querySelectorAll('#app .gfs-on,#app .gfs-open').forEach(x=>x.classList.remove('gfs-on','gfs-open'));r.classList.add('gfs-on');
    const box=(r.closest('.card,.panel,section')||r.parentElement).getBoundingClientRect(),rr=r.getBoundingClientRect(),gapR=innerWidth-box.right-24,gapL=box.left-24;
    let d=document.getElementById('gfs-desc');
    if(gapR<this.W&&gapL<this.W){d?.remove();r.classList.add('gfs-open');return}
    if(!d){d=document.createElement('div');d.id='gfs-desc';d.className='panel';document.body.append(d)}
    const w=Math.min(480,Math.max(gapR,gapL)-8);d.style.width=w+'px';d.style.left=(gapR>=this.W?box.right+16:box.left-16-w)+'px';d.style.right='auto';
    d.style.top=Math.max(70,Math.min(rr.top,innerHeight-d.offsetHeight-90))+'px';
    const c=r.cloneNode(true);c.classList.remove('gfs-on');c.removeAttribute('style');c.querySelectorAll('button,select,details,.fs,input,textarea,label').forEach(x=>x.remove());
    d.replaceChildren(c);d.style.top=Math.max(70,Math.min(rr.top,innerHeight-d.offsetHeight-90))+'px'},
  clear(){document.getElementById('gfs-desc')?.remove();this.pin=null;this.cur=null}};
document.addEventListener('mouseover',e=>{const r=e.target.closest(DESC.rows);if(r)DESC.show(r);else if(DESC.pin?.isConnected&&e.target.closest('#app'))DESC.show(DESC.pin)});
document.addEventListener('click',e=>{const r=e.target.closest(DESC.rows);if(r&&!e.target.closest('button,select,input,textarea,a')){DESC.pin=r;DESC.show(r)}});
document.addEventListener('input',e=>{const l=e.target.closest?.('#app label');if(l&&e.target.matches(':scope>input:not([type=checkbox]),:scope>textarea'))l.classList.toggle('gfs-empty',!String(e.target.value).trim())});
{const r0=render;render=function(){const v=r0.apply(this,arguments);GFS.sync();GFS.syncLabels();DESC.clear();return v}}
// capture phase: runs before the sheet's own document handlers, so an Esc that closes a popup does not also drop the bar
addEventListener('keydown',e=>GFS.key(e),true);GFS.sync();GFS.syncLabels();
// popups and the tutorial can open without a re-render
setInterval(()=>GFS.sync(),500);
/* ================= end game feel (sheet) */
