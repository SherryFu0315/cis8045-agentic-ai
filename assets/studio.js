(() => {
 const panels=document.querySelector('.panels'), tabs=[...document.querySelectorAll('.phase-tabs a')], by=id=>document.getElementById(id)
 const safeStorage={get(k){try{return localStorage.getItem(k)}catch{return null}},set(k,v){try{localStorage.setItem(k,v);return true}catch{return false}}}
 // Optional local checklists and evidence notes; no server or student tracking.
 const week=panels?.dataset.week||"other", key=k=>'cis8045-studio-'+week+'-'+k
 document.querySelectorAll('[data-save]').forEach(el=>{
   el.checked=safeStorage.get(key(el.dataset.save))==='1'
   el.addEventListener('change',()=>safeStorage.set(key(el.dataset.save),el.checked?'1':'0'))
 })
 const fields=[...document.querySelectorAll('[data-evidence]')]
 fields.forEach(el=>{el.value=safeStorage.get(key('evidence-'+el.dataset.evidence))||'';el.addEventListener('input',()=>{const ok=safeStorage.set(key('evidence-'+el.dataset.evidence),el.value);const state=document.querySelector('.note-state');if(state)state.textContent=ok?'Saved in this browser.':'Not saved; download to keep.'})})
 document.querySelector('[data-export-card]')?.addEventListener('click',()=>{
  const data={meeting:week,note:'Optional student note, not a submission.',...Object.fromEntries(fields.map(e=>[e.dataset.evidence,e.value]))}
  const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a')
  a.href=url;a.download='CIS8045-meeting-'+week+'-evidence-note.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),500)
 })
 if(!panels)return
 let current='before', slide=0, readingAll=false
 const lesson=[...document.querySelectorAll('.lecture-slides>.lesson')], picker=by('slide-picker'), prev=by('slide-prev'), next=by('slide-next'), count=by('slide-count')
 lesson.forEach((el,i)=>{let h=el.querySelector('h2');picker.add(new Option((i+1)+' · '+h.textContent,i))})
 function showSlide(i,focus=false){readingAll=false;by('read-all').textContent='Read all lecture notes';slide=Math.max(0,Math.min(lesson.length-1,i));lesson.forEach((el,j)=>el.hidden=j!==slide);picker.value=String(slide);count.textContent=(slide+1)+' / '+lesson.length;prev.disabled=slide===0;next.disabled=slide===lesson.length-1;if(focus){let h=lesson[slide].querySelector('h2');h.tabIndex=-1;h.focus({preventScroll:true});lesson[slide].scrollIntoView({block:'start'})}}
 function exitDeck(){document.body.classList.remove('deck-mode');by('present').hidden=false;by('exit-present').hidden=true}
 function setPanel(k,write=false,scroll=false){if(!by('panel-'+k))k='before';if(k!=='lecture-notes')exitDeck();current=k;tabs.forEach(t=>{const active=t.hash==='#'+k;t.setAttribute('aria-selected',String(active));t.tabIndex=active?0:-1;by('panel-'+t.hash.slice(1)).hidden=!active});if(write)history.pushState(null,'','#'+k);if(scroll)document.querySelector('.phase-tabs').scrollIntoView({block:'start'})}
 function anchor(){const id=decodeURIComponent(location.hash.slice(1)),target=by(id);if(!id){setPanel('before');return}if(!target){return}const panel=target.closest('.week-panel');if(panel){setPanel(panel.id.replace('panel-',''));const slideTarget=target.closest('.lecture-slides>.lesson');if(slideTarget)showSlide(lesson.indexOf(slideTarget));for(let p=target;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;if(!['before','lecture-notes','in-class','after'].includes(id))requestAnimationFrame(()=>target.scrollIntoView({block:'start'}))}}
 for(const t of tabs){
   t.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;e.preventDefault();setPanel(t.hash.slice(1),true,false)})
   t.addEventListener('keydown',e=>{let i=tabs.indexOf(t);if(e.key==='ArrowRight')i=(i+1)%tabs.length;else if(e.key==='ArrowLeft')i=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')i=0;else if(e.key==='End')i=tabs.length-1;else return;e.preventDefault();setPanel(tabs[i].hash.slice(1),true);tabs[i].focus()})
 }
 by('week-jump').addEventListener('change',e=>location.href=e.target.value)
 picker.addEventListener('change',()=>showSlide(+picker.value,true));prev.onclick=()=>showSlide(slide-1,true);next.onclick=()=>showSlide(slide+1,true)
 by('read-all').onclick=()=>{if(readingAll){showSlide(slide);return}readingAll=true;lesson.forEach(el=>el.hidden=false);by('read-all').textContent='Return to slide view'};
 by('present').onclick=()=>{setPanel('lecture-notes');document.body.classList.add('deck-mode');by('present').hidden=true;by('exit-present').hidden=false;showSlide(slide,true);window.scrollTo(0,0)}
 by('exit-present').onclick=()=>{exitDeck();showSlide(slide,true)}
 document.addEventListener('keydown',e=>{if(!document.body.classList.contains('deck-mode')||e.target.closest('input,textarea,select,button,a,summary,video')||e.ctrlKey||e.altKey||e.metaKey)return;if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();showSlide(slide+(e.key==='ArrowLeft'?-1:1),true)}else if(e.key==='Escape')exitDeck()})
 window.addEventListener('hashchange',anchor)
 document.querySelectorAll('a[href^="#"]').forEach(a=>{if(tabs.includes(a))return;a.addEventListener('click',e=>{if(a.hash===location.hash){e.preventDefault();anchor()}})})
 showSlide(0);setPanel('before');if(location.hash)anchor()
})()

;(()=>{
 for(const box of document.querySelectorAll('[data-comparison]')){
  const key='cis8045-run-prediction-'+box.dataset.comparison
  const picks=[...box.querySelectorAll('[data-pick]')],out=box.querySelector('.paired-trace'),state=box.querySelector('.prediction-note')
  try{let saved=localStorage.getItem(key);picks.forEach(p=>p.checked=p.dataset.pick===saved);if(saved)state.textContent='Your earlier prediction: '+saved}catch{}
  for(const pick of picks)pick.addEventListener('change',()=>{try{localStorage.setItem(key,pick.dataset.pick)}catch{};state.textContent='Prediction recorded in this browser.'})
  box.querySelector('[data-reveal]').onclick=()=>{out.hidden=!out.hidden;box.querySelector('[data-reveal]').textContent=out.hidden?'Reveal both traces':'Hide traces';if(!out.hidden){const selected=picks.find(p=>p.checked);state.textContent=selected?'Your prediction: '+selected.dataset.pick+'. Compare it to the actual trace.':'No prediction selected. Inspect both traces.'}}
 }
})()
