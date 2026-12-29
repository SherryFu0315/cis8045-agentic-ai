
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
