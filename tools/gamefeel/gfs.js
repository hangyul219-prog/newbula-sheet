/* ================= game feel (sheet): the open character reads like a game status screen */
// view mode (default): dropdowns, number steppers, empty inputs, unticked conditions and upload buttons are hidden so the page reads as
// a status screen; E (or the EDIT chip) switches to edit mode and back. Esc slides the old top bar down as a menu. fu.gfv='0' keeps edit mode.
const GFS={edit:localStorage.getItem('fu.gfv')==='0',
  sync(){const open=!!cur&&!document.querySelector('#app .wiz,#app .wizard');const h=document.documentElement;
    h.classList.toggle('gfc',open);h.classList.toggle('gfv',open&&!this.edit);if(!open)h.classList.remove('gf-top');
    let b=document.getElementById('gfs-edit');if(!open){b?.remove();return}
    if(!b){b=document.createElement('button');b.id='gfs-edit';b.onclick=()=>this.toggle();document.body.append(b)}
    b.innerHTML=this.edit?'<b>DONE</b><small>E · 편집 끝내기</small>':'<b>EDIT</b><small>E · 편집</small>'},
  toggle(){this.edit=!this.edit;localStorage.setItem('fu.gfv',this.edit?'0':'1');this.sync()},
  key(e){if(document.getElementById('title'))return;const t=e.target;if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)))return;
    if(!document.documentElement.classList.contains('gfc')||document.querySelector('.modal,#modal>*'))return;
    if(e.key==='e'||e.key==='E'||e.key==='ㄷ'){e.preventDefault();this.toggle()}
    else if(e.key==='Escape'){e.preventDefault();document.documentElement.classList.toggle('gf-top')}}};
{const r0=render;render=function(){const v=r0.apply(this,arguments);GFS.sync();return v}}
addEventListener('keydown',e=>GFS.key(e));GFS.sync();
/* ================= end game feel (sheet) */
