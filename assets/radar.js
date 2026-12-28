"use strict"
const el=id=>document.getElementById(id)
const slideStyle='body{margin:auto;color:#122841;background:white;font:clamp(18px,2.1vw,29px)/1.3 system-ui;max-width:48em;padding:3vw;overflow-wrap:anywhere}article{border-top:6px solid #0039a6;padding:1em}h2{font-size:1.55em;margin:0 0 .5em}p{margin:.6em 0}a,b{color:#0039a6}a{font-size:.78em}small{letter-spacing:.06em;color:#365475}@media print{@page{size:landscape;margin:10mm}body{font-size:16pt;padding:0}article{border:none;padding:0}}'
function draw(event){
  event.preventDefault()
  let f=el('radarform')
  if(!f.reportValidity())return
  const box=el('radarslide')
  box.replaceChildren()
  const part=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;box.append(n);return n}
  part('small','CIS 8045   /   AGENT RADAR')
  part('h2',el('claim').value)
  for(const [id,name] of [['evidence','Evidence'],['need','Technical requirement'],['act','Implication'],['ask','Question']]){
    const line=part('p','')
    const b=document.createElement('b')
    b.textContent=name+'   ·   '
    line.append(b,document.createTextNode(el(id).value))
  }
  const src=part('a',el('publisher').value)
  src.href=el('source').value
  el('preview').hidden=false
  el('keep').focus()
}
el('radarform').onsubmit=draw
el('radarform').oninput=()=>el('preview').hidden=true
el('keep').onclick=()=>{
  const source='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Agent Radar</title><style>'+slideStyle+'</style><body><article contenteditable="plaintext-only" aria-label="Editable Agent Radar slide">'+el('radarslide').innerHTML+'</article></body></html>'
  const a=document.createElement('a')
  a.download='Agent_Radar.html'
  a.href=URL.createObjectURL(new Blob([source],{type:'text/html'}))
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),3000)
  el('saved').textContent='Download requested. Use Save Page As after further edits.'
}
el('print').onclick=()=>{document.body.classList.add('projecting');window.print()}
window.addEventListener('afterprint',()=>document.body.classList.remove('projecting'))
