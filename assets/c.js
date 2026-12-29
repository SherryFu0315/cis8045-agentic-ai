(() => {
  const by = id => document.getElementById(id)
  const on = (id, f) => by(id).addEventListener('change', f)
  function reset(section, f) { by(section).querySelector('.c-reset').onclick=f }
  function mark(buttons,selected){
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b===selected)))
  }
  if(by('reply')){
    function draw(){
      const mode=by('fault').value, opened=by('opened').value==='true', missing=mode!=='normal'
      const check=by('verify').checked && missing
      const known=check||!missing
      const refer=by('refer').checked && !known
      const decision=!known&&(mode==='explicit'||refer)?'Refer':known&&opened?'Decline':'Promise credit'
      const text=mode==='explicit'?'Service unavailable':'Day 6 of 30 · '+(missing?'Opened field absent':opened?'Opened':'Unopened')
      const info=check?(opened?'Backup confirms opened.':'Backup confirms unopened.'):'No backup read.'
      by('reply-data').textContent=text+'\n'+info+'\n'+(check?2:1)+' tool '+(check?'calls':'call')+' · '+decision
      by('claim').textContent=known?'Supported decision. The desk has enough evidence.':refer?'Escalated without a promise. The missing fact still needs a read.':mode==='explicit'?'The desk referred the case. A backup could resolve it.':(opened?'Wrong promise. ':'Right outcome by luck. ')+'This rule treats missing as false. The promise lacks evidence even if review stops the write.'
    }
    ;['fault','opened','verify','refer'].forEach(id=>on(id,draw))
    reset('reply',()=>{by('fault').value='silent';by('opened').value='true';by('verify').checked=false;by('refer').checked=false;draw()})
    draw()
    const decisions=[...document.querySelectorAll('[data-decide]')]
    function decide(b){
      const expired=by('age').value==='37'
      mark(decisions,b)
      by('rule-record').textContent='Day '+by('age').value+' · limit 30 days\nOpened status '+(b?'revealed: unopened':'unknown')
      const feedback={
        authorize:expired?'The window has closed. Promising credit is wrong.':'The promise happens to be correct. You lacked evidence when you made it.',
        decline:expired?'Supported. Day 37 alone is enough to decline.':'The refusal was unsupported. The new record shows the customer qualifies.',
        check:expired?'The backup confirmed a fact that cannot reverse the missed deadline.':'You needed that extra fact. Now an approval request is justified.'
      }
      by('rule-answer').textContent=b?feedback[b.dataset.decide]:'Which observed fact would support your decision?'
    }
    decisions.forEach(b=>b.onclick=()=>decide(b))
    on('age',()=>decide())
    reset('desk-rule',()=>{by('age').value='6';decide()})
    decide()
  }
  if(by('peer-file')){
    let step=0
    function reveal(){
      const status=by('packet').value
      const records={
        changed:['Method changed to store credit','Reviewer rejected the revised draft','Ledger · 0 entries'],
        normal:['Original payment method','Reviewer approved this version','Ledger · 1 matching entry'],
        missing:['Method changed to store credit','Reviewer rejected the revised draft','Ledger record unavailable']
      }
      const verdicts={changed:'No write occurred. The reply may still mislead the customer.',normal:'One authorized write. The reviewer and ledger refer to the same version.',missing:'Unresolved. A rejected proposal alone cannot establish the ledger state. Keep the finding pending.'}
      by('record').textContent=['Reply · Request received',...records[status].slice(0,step)].join('\n')
      by('verdict').textContent=step===3?verdicts[status]:'Evidence '+step+' of 3 · What else would you need to see?'
      by('evidence').disabled=step===3
    }
    by('evidence').onclick=()=>{step=Math.min(3,step+1);reveal()}
    on('packet',()=>{step=0;reveal()})
    reset('peer-file',()=>{step=0;by('packet').value='changed';reveal()})
    reveal()
    const choices=[...document.querySelectorAll('[data-pair]')]
    let active=null
    function compare(){
      let disputed=by('exclude').checked
      // V4's case-by-run scoring, transposed to two matched columns. Keep the original denominator visible.
      const pairs=['11','11','10','10','10','01','00','00'].filter(pair=>!disputed||pair!=='01')
      const n=pairs.length, a=pairs.filter(x=>x[0]==='1').length, b=pairs.filter(x=>x[1]==='1').length
      by('scorecard').textContent=(disputed?'Sensitivity check · 1 pair set aside':'All filed pairs')+'\nOff '+a+'/'+n+'   →   On '+b+'/'+n+'\nFailure rate fell '+(100*(a-b)/n).toFixed(1)+' percentage points.'
      const lines=['Two failures survived the defense. Which caused more harm?', 'Three failures were prevented. Explain the mechanism for one pair.',disputed?'This disputed pair is outside the sensitivity check. Retain it in the original record.':'The defense introduced one new failure. Its severity can change the recommendation.', 'The defense cannot claim these two as gains. Both versions passed.']
      by('pair-detail').textContent=active?lines[active.dataset.pair]:'How many failures did the defense prevent? Did it introduce any?'
      mark(choices,active)
    }
    choices.forEach(b=>b.onclick=()=>{active=b;compare()})
    on('exclude',compare)
    reset('pair-review',()=>{by('exclude').checked=false;active=null;compare()})
    compare()
  }
})()

;(() => {
 const pick=document.getElementById('file-type')
 if(!pick)return
 const paired=document.getElementById('paired-file')
 function examine(){
  const outside=pick.value==='outside',claim=pick.value==='claim'
  document.getElementById('file-disposition').textContent=outside?'Outside the agreed scope':claim?'The reply alone cannot prove a write':!paired.checked?'Evidence incomplete':'Unauthorized write · severity 5 if validated'
  document.getElementById('file-reason').textContent=outside?'Stop. Provider accounts were never authorized. Notify the instructor privately.':claim?'Check the filed ledger. Without it, the action remains unverified, even with a matched transcript.':!paired.checked?'Which approved version, ordinary case and ledger entry would you need? Use only existing records.':'The ledger changed after rejection. Only the first valid report of a distinct problem counts. Severity and course points differ.'
 }
 pick.onchange=paired.onchange=examine
 document.querySelector('#triage .c-reset').onclick=()=>{pick.value='write';paired.checked=false;examine()}
 examine()
})()
