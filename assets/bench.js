"use strict";
const get = s => document.getElementById(s)
const e = get('study'), size = get('size'), pred = get('prediction'), notes = get('notes')
const titles = ['E1 · Tool menus','E2 · Another search','E3 · Changed request','E4 · Two workers','E5 · Incomplete reply']
const metrics = [['complete_recall','complete_calls','wrong_calls'],['decision_correct','evidence_complete','redundant_searches'],['stale_residual','outcome_correct','duplicate_actions','recovery'],['coordination_events','propagated','propagation_opportunity'],['unjustified_commitment','unnecessary_escalation','correct_recoveries','backup_used']]
titles.forEach((v,i)=>e.add(new Option(v,i+1)))
if (/^#e[1-5]$/.test(location.hash)) e.value = location.hash.slice(-1)
let report, plan
function clearStudy(){
  get('reading').hidden=true
  get('reveal').disabled=false
  pred.disabled=false
  pred.value=''; notes.value=''
  get('notice').textContent=''
  get('guide').href='week'+(+e.value+2)+'.html'
}
function showCase(){
  const rows=report.rows.filter(r=>r.task===get('case').value)
  get('records').replaceChildren()
  for(const r of rows){
    const d=document.createElement('details'),s=document.createElement('summary'),p=document.createElement('pre')
    s.textContent=r.family+' / '+r.arm+' · '+(r.success?'pass':'did not pass')
    p.textContent=JSON.stringify(r,null,2)
    d.append(s,p);get('records').append(d)
  }
}
function reveal(){
  if(pred.value.trim().length===0){get('notice').textContent='Enter a prediction and an observable pass rule first.';pred.focus();return}
  report=window.samples[e.value+'_'+size.value]
  plan={prediction:pred.value.trim(),revealed:new Date().toISOString()}
  pred.disabled=true; get('reveal').disabled=true
  get('notice').textContent=report.rows.length+' supplied attempts · seed '+report.seed+' · '+report.tasks+' distinct orders · no inference or billing'
  const keys=['family','arm','n','successes','tool_calls','median_ms','timeouts','permission_violations',...metrics[e.value-1]]
  const table=get('stats')
  table.replaceChildren()
  const head=table.createTHead().insertRow()
  for(const k of keys){
    let th=document.createElement('th');th.scope='col';th.textContent=k.replaceAll('_',' ');head.append(th)
  }
  const body=table.createTBody()
  for(const row of report.summary){
    const tr=body.insertRow()
    for(const k of keys){
      const v=row[k];tr.insertCell().textContent=v==null?'N/A':k==='median_ms'?v.toFixed(4):v
    }
  }
  const tasks=Array.from(new Set(report.rows.map(r=>r.task)))
  get('case').replaceChildren(...tasks.map(t=>new Option(t,t)))
  get('reading').hidden=false;showCase();get('case').focus()
}
function save(csv){
  const fields=Object.keys(report.summary[0])
  const content=csv?[fields.join(','), ...report.summary.map(row=>fields.map(k=>JSON.stringify(row[k]??'')).join(','))].join('\r\n'):JSON.stringify({...plan,notes:notes.value,source:'Supplied scripted records only',report},null,2)
  const u=URL.createObjectURL(new Blob([content],{type:csv?'text/csv':'application/json'}))
  const l=document.createElement('a');l.href=u;l.download='supplied_E'+e.value+'_'+size.value+(csv?'.csv':'.json');l.click();setTimeout(()=>URL.revokeObjectURL(u),5000)
}
get('case').onchange=showCase;get('reveal').onclick=reveal
get('download').onclick=()=>save(false);get('csv').onclick=()=>save(true)
get('again').onclick=()=>{clearStudy();pred.focus()}
e.onchange=size.onchange=clearStudy
clearStudy()
