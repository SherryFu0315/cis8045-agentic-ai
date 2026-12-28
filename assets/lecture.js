(() => {
 const page=document.querySelector('.lecture-body')
 if(!page)return
 const chapters=[...page.querySelectorAll(':scope > .lesson')], by=id=>document.getElementById(id)
 const nav=by('chapters'), picker=by('section-picker'), current=by('count')
 const active=()=>document.body.classList.contains('lecture-mode')
 let pos=0
 chapters.forEach((s,i)=>{
   let title=s.querySelector('h2')
   title.tabIndex=-1
   picker.add(new Option((i+1)+' · '+title.textContent,String(i)))
 })
 function sync(){
   nav.querySelector('.rail i').style.width=100*(pos+1)/chapters.length+'%'
   picker.value=String(pos)
   current.textContent=(pos+1)+' / '+chapters.length
   by('prev').disabled=pos===0
   by('next').disabled=pos===chapters.length-1
   by('close-lecture').hidden=!active()
   by('full').hidden=!active()||!document.fullscreenEnabled
   by('begin').hidden=active()||by('talk').getBoundingClientRect().bottom>2
 }
 function focus(n){
   pos=Math.min(Math.max(n,0),chapters.length-1)
   chapters.forEach((s,i)=>s.classList.toggle('chosen',pos===i))
   sync()
   chapters[pos].querySelector('h2').focus({preventScroll:true})
   if(active())window.scrollTo(0,0)
   else chapters[pos].scrollIntoView({block:'start'})
 }
 function enter(n){document.body.classList.add('lecture-mode');focus(n)}
 function leave(){
   if(document.fullscreenElement)document.exitFullscreen().catch(()=>{})
   document.body.classList.remove('lecture-mode')
   focus(pos)
 }
 by('talk').onclick=()=>enter(0)
 by('begin').onclick=()=>enter(pos)
 by('prev').onclick=()=>focus(pos-1)
 by('next').onclick=()=>focus(pos+1)
 by('close-lecture').onclick=leave
 by('full').onclick=async()=>{try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
 }catch{by('full').hidden=true}}
 document.addEventListener('fullscreenchange',()=>by('full').textContent=document.fullscreenElement?'Exit full screen':'Full screen')
 picker.onchange=()=>focus(+picker.value)
 document.addEventListener('keydown',e=>{
   if(by('study-sheet').open||!active()||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||e.defaultPrevented)return
   if(e.key==='Escape'){if(!document.fullscreenElement)leave();return}
   if(e.target.closest('select,textarea,input,button,[contenteditable],summary,video,a'))return
   if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();focus(pos+(e.key==='ArrowRight'?1:-1))}
 })
 function follow(){
   if(active())return
   let top=nav.getBoundingClientRect().height+35
   let i=chapters.findLastIndex?chapters.findLastIndex(s=>s.getBoundingClientRect().top<=top):chapters.reduce((j,s,k)=>s.getBoundingClientRect().top<=top?k:j,0)
   i=Math.max(0,i)
   if(pos!==i){pos=i;sync()}
   by('begin').hidden=by('talk').getBoundingClientRect().bottom>2
 }
 function anchor(){
   const target=by(location.hash.slice(1))
   if(!target)return
   if(active()&&!target.closest('.lesson'))leave()
   for(let p=target;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true
   target.scrollIntoView()
 }
 const sheet=by('study-sheet')
 if(typeof sheet.showModal==='function'){
   let moved,holder,wasOpen
   function openSheet(a){
     moved=by(a.hash.slice(1))
     holder=document.createComment('class materials')
     moved.before(holder)
     wasOpen=moved.open
     if(moved.tagName==='DETAILS')moved.open=true
     by('sheet-title').textContent=a.hash==='#before'?'Before class':'After class'
     by('sheet-body').append(moved)
     sheet.showModal()
     sheet.scrollTop=0
     by('sheet-close').focus()
   }
   sheet.addEventListener('close',()=>{
     if(!holder)return
     holder.replaceWith(moved)
     if(moved.tagName==='DETAILS')moved.open=wasOpen
     holder=null
   })
   sheet.addEventListener('click',e=>{if(e.target===sheet&&e.clientX<sheet.getBoundingClientRect().left)sheet.close()})
   by('sheet-close').onclick=()=>sheet.close()
   for(const a of document.querySelectorAll('a[href="#before"],a[href="#after"]')){
     a.addEventListener('click',e=>{
       if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return
       e.preventDefault()
       e.stopImmediatePropagation()
       openSheet(a)
     },true)
   }
 }
 window.addEventListener('scroll',follow,{passive:true})
 window.addEventListener('hashchange',anchor)
 for(const a of document.querySelectorAll('a[href^="#"]')){
   a.addEventListener('click',()=>{if(active()&&a.hash&&!by(a.hash.slice(1))?.closest('.lesson'))leave();if(location.hash===a.hash)setTimeout(anchor,5)})
 }
 by('talk').hidden=nav.hidden=false
 sync()
 if(location.hash)anchor()
})()

;(() => {
 const by=id=>document.getElementById(id)
 function experiment(id,run){
  const picker=by(id)
  if(!picker)return
  const update=()=>run(picker.value)
  picker.onchange=update
  picker.closest('.lesson').querySelector('.c-reset').onclick=()=>{picker.selectedIndex=0;update()}
  update()
 }
 experiment('split-policy',size=>{
  const kept=size==='long'
  by('passage-view').textContent='Standard merchandise has a 30-day window.'+(kept?' Clearance items are final sale.':'')
  by('passage-limit').textContent=kept?'The exception settles it. This shelf is final sale.':'The passage says nothing about clearance. Request the missing rule before deciding.'
 })
 experiment('location-words',words=>{
  const score=s=>s.toLowerCase().split(' ').filter(w=>['collection','point'].includes(w)).length
  const a=score('Collection hours'),b=score(words)
  by('word-score').textContent='1. Collection hours · '+a+'\n2. '+words+' · '+b
  by('word-result').textContent=(b>a?'Location wins.':a===b?'Tie. Hours comes first.':'Hours wins.')+' The score counts matching words. Can the selected tool return a place?'
 })
 experiment('revise-route',rule=>{
  const [state,implication]={
    append:['2 drafts · Pickup and store','The first draft is stale. An extra review may prevent a duplicate write.'],
    update:['1 draft · Store with paper receipt','Cancel pickup. Keep the receipt. The revised draft still needs its own approval.'],
    pause:['0 active drafts · Waiting for confirmation','Pause both drafts. Ask the customer to confirm which route they want.']
  }[rule]
  by('amend-view').textContent=state
  by('amend-note').textContent=implication
 })
})()
