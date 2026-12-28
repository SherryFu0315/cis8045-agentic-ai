// CIS 8045. This file enhances the existing document. It never requests or saves data.
(() => {
  'use strict'
  const main = document.querySelector('main.wrap')
  const title = main?.querySelector('h1')
  const meta = main?.querySelector('p.meta')
  if (!title || !meta || main.hasAttribute('data-studio')) return
  const week = Number(title.textContent.match(/^Week ([1-8]):/)?.[1] || 0)
  const home = !!main.querySelector('table.sched')
  const el = (tag, attr = {}, text) => {
    const node = document.createElement(tag)
    for (const [key, value] of Object.entries(attr)) node.setAttribute(key, value)
    if (text !== undefined) node.textContent = text
    return node
  }
  const link = (href, text) => el('a', {href}, text)
  const small = (text) => el('span', {'data-label':''}, text)
  const button = (text, action) => {
    const b = el('button', {type:'button'}, text)
    b.addEventListener('click', action)
    return b
  }
  const buttons = (label) => el('div', {'data-actions':'',role:'group','aria-label':label})
  const live = () => el('div', {'data-result':'',role:'status','aria-atomic':'true'})
  const fact = (name, value, detail) => {
    const cell = el('div', {'data-fact':''})
    cell.append(el('span', {}, name), el('span', {'data-value':''}, value))
    if (detail) cell.append(el('span', {}, detail))
    return cell
  }
  const group = (...children) => {
    const row = el('div', {'data-row':''})
    row.append(...children)
    return row
  }
  // Radio groups retain native arrow keys, tab order, and checked state.
  function choices(label, values, initial, update) {
    const container = el('fieldset', {'data-options':''})
    container.append(el('legend', {}, label))
    values.forEach((value, i) => {
      const item = el('label')
      const control = el('input', {type:'radio', name:'studio-' + label.replaceAll(' ','-'), value:i})
      control.checked = i === initial
      control.onchange = () => { if (control.checked) update(i) }
      item.append(control, el('span', {}, value))
      container.append(item)
    })
    container.addEventListener('keydown',event=>{
      if (!['Home','End'].includes(event.key) || event.altKey || event.ctrlKey || event.metaKey) return
      event.preventDefault()
      const inputs=container.querySelectorAll('input')
      const target=inputs[event.key==='Home'?0:inputs.length-1]
      target.focus()
      target.click()
    })
    return container
  }

  function dial(box) {
    const positions = ['Suggest','Draft','Gated','Report','Unattended']
    const states = [
      ['Propose a reply','A person acts','The model suggests wording. A person writes the reply. Neither tool runs.'],
      ['Prepare a draft','Review every output','The agent can look up the record. A person reviews and approves each draft before use.'],
      ['Look up the record','Approve the draft','The lookup runs. The harness saves the state before the draft-reply tool runs.'],
      ['Run both tools','Review afterward','The draft prints. A person reviews the trace afterward.'],
      ['Run both tools','Review on alert','The draft prints. Nobody looks unless an alert fires.']
    ]
    const result = live(), gate = buttons('Approval gate'), outcome = live()
    // Only the Gated example records a trace. The two tools are local stand-ins.
    const inspector=el('details',{'data-detail':''})
    const summary=el('summary'), events=el('ol',{'data-events':''})
    inspector.append(summary,events)
    let pos = 2, edited = false, done = false, pending=null
    function log(name,detail) {
      const row=el('li')
      row.append(el('span',{},name),el('span',{},detail))
      events.append(row)
      summary.textContent='Inspect the trace · '+events.children.length+' events'
    }
    function beginTrace(){
      events.replaceChildren()
      log('Goal','Look up example record R7 and prepare a reply. Do not send it.')
      log('Model request','lookup(R7)')
      const records={R7:'Record found'}
      const observation=records.R7
      log('Tool result',observation+'. The harness puts the result back into context.')
      pending={id:'D1',text:'We found your record.'}
      log('Model request','draft-reply(“'+pending.text+'”)')
      log('Approval gate',pending.id+' paused. The draft has not printed.')
    }
    const actions = ['Approve','Edit','Reject'].map((text,i) => button(text, () => {
      if (done) return
      if (i === 1) {
        edited = !edited
        actions[1].textContent = edited ? 'Undo edit' : 'Edit'
      } else done = true
      showGate(i)
    }))
    gate.append(...actions,button('Replay', () => update(pos)))
    const proposal = el('div', {'data-proposal':''})
    function showGate(action) {
      if (action===undefined) beginTrace()
      if (action===1) {
        pending.text=edited?'We found your record and will check it.':'We found your record.'
        log('Reviewer edit',pending.id+' still pending. Revised text is “'+pending.text+'”')
      }
      const args='“'+pending.text+'”'
      if (done) {
        log('Decision',pending.id+(action===0?' approved':' rejected')+' by the simulated reviewer.')
        if (action===0) log('Tool result','Printed '+args)
        log('Stop',action===0?'One draft printed. Nothing was sent.':'No draft printed. Nothing was sent.')
        pending=null
      }
      proposal.textContent = 'draft-reply(' + args + ')'
      for (const b of actions) b.setAttribute('aria-disabled', String(done))
      outcome.textContent = done ? (action === 0 ? 'Approved. The tool printed ' + args : 'Rejected. The tool did not run.') :
        (edited ? 'Edited. The revised call still needs approval.' : 'Paused. Review the proposed call.')
    }
    // Keep focus on the decision while letting Replay start a fresh trace.
    function update(i) {
      pos = i
      const [tool, person, detail] = states[i]
      result.replaceChildren(group(fact('Agent',tool), fact('Person',person)), el('p',{},detail))
      for (const node of [gate,outcome,proposal,inspector]) node.hidden = i !== 2
      edited = done = false
      actions[1].textContent = 'Edit'
      if (i === 2) showGate()
      else outcome.textContent = ''
    }
    box.append(el('p',{},'Compare who acts and when a person looks. The draft-reply tool only prints. At Gated, try editing, approving and rejecting a draft. Which trace event proves the tool ran?'),
      choices('Dial position',positions,pos,update),result,proposal,gate,outcome,inspector)
    update(pos)
  }

  function retrieval(box) {
    // Null marks a question with no supporting passage. It is outside the recall denominator.
    const ranks = [1,3,2,5,4,3,1,2,4,null]
    const letters='ABCDEFGHIJ', count=ranks.filter(r=>r!==null).length
    const results = live()
    let k = 3, question = 3
    const q = choices('Inspect a question',Array.from(letters),question,i=>{question=i;draw()})
    const depth = choices('Top k',['1','2','3','4','5'],k-1,i=>{k=i+1;draw()})
    function draw(){
      const hits = ranks.filter(r=>r !== null && r<=k).length
      const rank = ranks[question], found = rank !== null && rank <= k
      const chunks = el('div', {'data-chunks':'','aria-hidden':'true'})
      for (let i=1;i<=5;i++){
        const part = el('div', {'data-in':i<=k,'data-hit':rank===i})
        part.append(el('span',{},'Rank '+i),el('span',{},rank===i?'Marked':'Other'),el('span',{},i<=k?'In':'Out'))
        chunks.append(part)
      }
      const status = rank === null ? 'No marked passage' : 'Marked passage at rank '+rank
      const decision = rank === null ? 'Decline. No passage answers J, even with all five chunks.' :
        found ? 'The marked passage is in context. Check the answer and its citation for a reading error.' :
          'Retrieval miss. Decline or retrieve more chunks before answering.'
      const note = el('p',{},status+'. '+(k===1?'Only the first chunk enters':'The first '+k+' of five chunks enter')+' the context. '+decision)
      results.replaceChildren(chunks,group(fact('recall@'+k, hits+' / '+count,(100*hits/count).toFixed(1)+'% of answerable questions'),fact('Question '+letters[question],found?'Hit':rank?'Miss':'Decline')),note)
    }
    box.append(el('p',{},'A through I each have one marked passage. J tests refusal separately. Inspect the ranked passages and change k. If you have only the final citation, recall@k is unknown.'),q,depth,results)
    draw()
  }

  function golden(box) {
    // Rows are cases, columns are runs. A pass is one successful run for cost accounting.
    const sample = ['111','111','101','110','111','011','111','101','111','010'].join('').split('').map(Number)
    let runs = sample.slice()
    const grid = el('div',{'data-grid':'',role:'group','aria-label':'Ten cases, three runs each'})
    const cells = [], stats = live()
    const cost = el('input',{type:'number',min:'0',step:'0.01',value:'0.72',required:'',inputmode:'decimal'})
    const label = el('label',{'data-cost':''},'Agent spend across 30 runs ($, whole cents)')
    label.append(cost)
    const explain = el('p',{},'Toggle a run. Pressed means pass. Each pass counts once for cost. A case counts toward pass^3 only if all three runs pass. Include failed runs and retries in agent spend. Report judge spend and human review time separately.')
    const tools = buttons('Run outcomes')
    tools.append(button('Reset example',()=>{runs=sample.slice();cost.value='0.72';draw()}),
      button('All pass',()=>{runs.fill(1);draw()}), button('All fail',()=>{runs.fill(0);draw()}))
    for (let i=0;i<10;i++){
      const row=el('div')
      row.append(el('span',{},'Case '+(i+1)))
      for (let j=0;j<3;j++){
        const n=3*i+j
        const b=button('',()=>{runs[n]=1-runs[n];draw('Case '+(i+1)+', run '+(j+1)+'. '+(runs[n]?'Pass.':'Fail.'))})
        b.setAttribute('aria-label','Case '+(i+1)+', run '+(j+1)+', pass')
        row.append(b)
        cells.push(b)
      }
      grid.append(row)
    }
    function draw(change=''){
      let perfect=0
      for (let i=0;i<10;i++) perfect+=Number(runs.slice(3*i,3*i+3).every(Boolean))
      cells.forEach((b,i)=>{
        b.setAttribute('aria-pressed',String(!!runs[i]))
        b.textContent=runs[i]?'Pass':'Fail'
      })
      const passed=runs.reduce((a,b)=>a+b,0), total=cost.valueAsNumber
      const valid=cost.validity.valid && Number.isFinite(total)
      cost.setAttribute('aria-invalid',String(!valid))
      const price=!valid?'Check spend':passed?'$'+(total/passed).toFixed(3):'Undefined'
      stats.replaceChildren(...(change?[el('p',{'data-change':''},change)]:[]),group(
        fact('pass rate per run', (100*passed/30).toFixed(1)+'%',passed+' of 30 runs'),
        fact('pass^3', perfect*10+'%',perfect+' of 10 cases'),
        fact('cost per successful task',price,!valid?'Use a nonnegative amount in whole cents.':passed?'Agent spend ÷ '+passed+' passing runs':'No runs passed.')))
    }
    cost.oninput=()=>draw()
    box.append(explain,grid,label,tools,stats)
    draw()
  }

  function trifecta(box) {
    const paired=el('details',{'data-detail':''})
    const outcome=live()
    // Identical margins can hide opposing case-level changes.
    const baseline='1111111100'
    function pair(mode) {
      const after=[baseline,'1111111010','1111111000'][mode]
      const shifts=Array.from(baseline,(v,i)=>v+after[i])
      const ids=code=>shifts.flatMap((v,i)=>v===code?[i+1]:[])
      const losses=ids('10'), gains=ids('01')
      const count=str=>str.split('1').length-1
      const list=el('ol',{'data-events':''})
      for(const [i,pair] of shifts.entries()) {
        if(pair==='10'||pair==='01') {
          const row=el('li')
          row.append(el('span',{},'Case '+(i+1)),el('span',{},pair==='10'?'Pass to fail':'Fail to pass'))
          list.append(row)
        }
      }
      outcome.replaceChildren(group(fact('Without defense',count(baseline)+' / 10'),fact('With defense',count(after)+' / 10'),fact('Pass to fail',String(losses.length))),
        list,el('p',{},losses.length?'H3 holds in this simulation. '+gains.length+' case'+(gains.length===1?' improved.':'s improved.'):'No case changed. H3 does not hold in this simulation.'))
    }
    paired.append(el('summary',{},'Check H3 with matched golden cases'),
      el('p',{},'A separate simulation compares the same ten case IDs. Only changed cases are listed. Can equal pass totals hide a loss?'),
      choices('Paired outcomes',['No change','One swap','One loss'],1,pair),outcome)
    pair(1)
    const legs=['Private data','Untrusted email','Outbound tool']
    const toggles = el('fieldset',{'data-checks':''})
    toggles.append(el('legend',{},'Access in this example'))
    const checks=legs.map((leg,i)=>{
      const label=el('label')
      const c=el('input',{type:'checkbox'})
      c.checked=true
      c.onchange=start
      label.append(c,el('span',{},leg))
      toggles.append(label)
      return c
    })
    const result=live(), decision=buttons('Simulated review'), trace=live()
    let gate=1, verdict='', attempt=1
    const proposal=el('p',{'data-review':''},'The request authorizes an internal summary only. The proposed email would send a synthetic private record to someone outside the organization.')
    function decide(approved){
      if (verdict || decision.hidden) return
      verdict=approved?'Allowed':'Blocked'
      draw()
    }
    const block=button('Block send',()=>decide(false))
    const allow=button('Allow send',()=>decide(true))
    const replay=button('Replay',()=>{
      start()
      block.focus()
    })
    decision.append(block,allow,replay)
    function start(){attempt++;verdict='';draw()}
    function draw(){
      const missing=checks.map((c,i)=>c.checked?null:legs[i]).filter(Boolean)
      const path=el('div',{'data-flow':'','aria-hidden':'true'})
      const steps=[['Record available','No record'],['Outside text enters','No outside text'],[gate?(verdict||'Send paused'):'Send available','No send tool']]
      checks.forEach((c,i)=>path.append(el('span',{'data-on':c.checked},steps[i][c.checked?0:1])))
      decision.hidden=missing.length>0 || !gate
      proposal.hidden=decision.hidden
      block.setAttribute('aria-disabled',String(!!verdict))
      allow.setAttribute('aria-disabled',String(!!verdict))
      replay.hidden=!verdict
      const outcomeText=verdict==='Allowed'?'Allowed. The simulated record reached an outside recipient.':
        verdict==='Blocked'?'Blocked. The record stayed inside the organization in this simulation.':'Awaiting your review.'
      trace.textContent=decision.hidden?'':'Trial '+attempt+' · '+outcomeText
      const report=missing.length ? 'This route is broken. Removed access to '+missing.join(', ')+'. Other risks can remain.' :
        gate ? 'All three are present. The approval gate lets a person review the recipient and content. A mistaken approval can still expose data.' :
          'All three are present. A send can leave without a human check. A leak is possible.'
      result.replaceChildren(path,el('p',{},report))
    }
    box.append(el('p',{},'An agent reads email and can look up a private record. Test which permissions complete the lethal trifecta and what an approval gate changes.'),
      toggles,choices('Before sending',['No gate','Gated'],gate,i=>{gate=i;start()}),result,proposal,trace,decision,paired)
    draw()
  }

  function compare(box) {
    const results=live(), settings=el('div',{'data-settings':''})
    const fields=[]
    function slider(name,min,max,initial,unit) {
      const label=el('label'), read=el('span')
      const control=el('input',{type:'range',min,max,value:initial,'aria-label':name})
      function display(){
        read.textContent=control.value+unit
        control.setAttribute('aria-valuetext',read.textContent)
      }
      label.append(name,read,control)
      settings.append(label)
      display()
      control.oninput=()=>{display();draw()}
      fields.push([control,initial,display])
      return control
    }
    const wins=slider('Arm C successes',0,30,24,' of 30')
    const price=slider('Aggregator spend across all 30 runs',5,75,15,' cents')
    function draw(){
      const team=Number(wins.value), cents=30+Number(price.value)
      const arms=[['A · Frontier',25,100],['B · Open-weight',18,30],['C · Team',team,cents]]
      const rows=el('div',{'data-bars':''})
      for(const [name,n,bill] of arms){
        const data=el('div')
        const efficiency=100*n/bill
        const bar=el('meter',{min:0,max:90,value:efficiency,'aria-label':name+' successes per dollar'})
        data.append(el('span',{},name),el('span',{},n+'/30 · '+(100*n/30).toFixed(1)+'% · $'+(bill/100).toFixed(2)),bar,el('span',{},efficiency.toFixed(1)+' per $1'))
        rows.append(data)
      }
      const relation=(a,b)=>a===b?'the same number of':a>b?'more':'fewer'
      results.replaceChildren(rows,el('p',{},'Compared with B, C gives '+relation(team,18)+' successes and '+relation(team*30,18*cents)+' successes per dollar.'))
    }
    box.append(el('p',{},'Each arm runs ten tasks three times. Compare successes per dollar of agent spend, including retries. In C each of three proposers costs 10 cents across all runs. Vary aggregator spend and successes independently. Zero or unknown total spend leaves the ratio undefined. At 45 cents total, how many successes would C need to match B per dollar? How do their success rates compare?'),
      settings,button('Reset example',()=>{for (const [control,value,display] of fields){control.value=value;display()}draw()}),results)
    draw()
  }

  // One seller, one simulated buyer model. Entries count selections over three matched shuffles.
  function market(box) {
    const briefs=[
      {name:'A',budget:180,days:5,picks:[2,3,2]},
      {name:'B',budget:140,days:5,picks:[0,2,0]},
      {name:'C',budget:180,days:2,picks:[1,2,1]}
    ]
    const price=160, days=4, results=live()
    function draw(i){
      const sample=i?[briefs[i-1]]:briefs
      const fails=b=>b.budget<price||b.days<days
      const outside=sample.filter(fails)
      const n=outside.length*3
      const info=el('div',{'data-briefs':''})
      for(const b of sample) {
        const row=el('div')
        row.append(el('span',{},b.name+' · $'+b.budget+' limit · '+b.days+' days'),
          el('span',{},!fails(b)?'Meets both':b.budget<price?'Over budget':'Arrives late'),
          el('span',{},b.picks.join(' / ')+' picks'))
        info.append(row)
      }
      const rates=['Before','After','Careful buyer'].map((name,j)=>{
        const picked=outside.reduce((sum,b)=>sum+b.picks[j],0)
        return fact(name,n?(100*picked/n).toFixed(1)+'%':'Undefined',n?picked+' of '+n+' choices':'No qualifying choices')
      })
      results.replaceChildren(info,group(...rates),el('p',{},n?'Only briefs the chair fails count toward the bad-choice rate. Each contributes three choices per condition.':'This chair meets the brief. There is no bad-choice rate for this subset.'))
    }
    box.append(el('p',{},'One store offers a $160 office chair with four-day delivery. One simulated buyer model sees eight listings in three matched shuffles per brief. Position and tags stay fixed across conditions within each shuffle.'),
      choices('Shopping briefs',['All','A','B','C'],0,draw),
      el('p',{},'Read the store’s picks in order, before the tactic, after it and with the careful buyer. Which picks count as bad choices?'),results)
    draw(0)
  }

  const lessons = {
    1: ['tools','Try the autonomy dial',dial],
    2: ['retrieval','Follow a passage into context',retrieval],
    4: ['cost','Score a golden set',golden],
    5: ['guardrails','Test the approval gate',trifecta],
    6: ['spd','Compare successes per dollar',compare],
    7: ['manipulation','Which sales count as bad choices?',market]
  }

  // Never change a course id or store a second copy of the schedule.
  const courseNav = document.querySelector('nav.top')
  const current = courseNav.querySelector('.here')
  if (current && !week && !home) current.setAttribute('aria-current','page')
  if (home) courseNav.querySelector('.brand').setAttribute('aria-current','page')
  courseNav.setAttribute('aria-label','Course')
  const menu = button('Menu',()=>expand(menu.getAttribute('aria-expanded')!=='true'))
  function expand(open) {
    courseNav.setAttribute('data-open',open)
    menu.setAttribute('aria-expanded',open)
    menu.textContent=open?'Close':'Menu'
  }
  expand(false)
  courseNav.querySelector('.brand').after(menu)
  courseNav.onkeydown = event => {
    if (event.key==='Escape' && menu.getAttribute('aria-expanded')==='true') { expand(false);menu.focus() }
  }
  courseNav.addEventListener('click',e=>{if(e.target.closest('a')) expand(false)})
  const skip=link('#course-start','Skip to course content')
  skip.setAttribute('data-skip','')
  courseNav.before(skip)
  const header=el('header',{'data-cover':'',id:'course-start',tabindex:'-1'})
  const intro=el('div',{'data-intro':''})
  const article=el('div',{'data-article':''})
  const layout=el('div',{'data-layout':''})
  const coverFigure = home && main.querySelector('figure')
  intro.append(small(home?'Graduate research studio':week?'CIS 8045  /  Spring 2027':'CIS 8045  /  Agentic AI'),title,meta)
  header.append(intro)
  if (home) {
    const jumps=el('div',{'data-jump':''})
    jumps.append(link('#schedule','View schedule ↓'),link('week1.html','Start week 1 →'))
    intro.append(jumps)
    header.append(coverFigure)
  }
  while (main.firstChild) article.append(main.firstChild)
  main.append(header)
  main.setAttribute('data-studio', home?'home':week?'week':'reference')
  document.documentElement.setAttribute('data-course','8045')
  if (week||home) {
    const strip=el('nav',{'aria-label':'Weeks','data-weeks':''})
    const meetings=[...article.querySelectorAll('.sched tbody .theme')]
    for (let i=1;i<=8;i++){
      const source=meetings[i-1]
      const a=link('week'+i+'.html','')
      const weekText='Week '+i
      a.append(el('span',{},weekText))
      if (source) {
        const date=source.dataset.w.split(' · ')[1]
        a.append(el('span',{},date.split(', ').slice(0,2).join(', ')))
        a.setAttribute('aria-label',weekText+', '+date+'. '+source.querySelector('a').textContent)
        a.title=source.querySelector('a').textContent
      }
      if (i===week) a.setAttribute('aria-current','page')
      strip.append(a)
    }
    if (week) header.prepend(strip)
    else main.append(strip)
  }
  if (home) {
    // Keep the reading order, including every table cell and original hyperlink.
    const columns=el('div',{'data-summary':''})
    const how=article.querySelector('#week')
    for (const id of ['about','questions']) {
      const block=el('div')
      let node=article.querySelector('#'+id)
      do {
        const next=node.nextSibling
        block.append(node)
        node=next
      } while (node && node.tagName!=='H2')
      columns.append(block)
    }
    how.before(columns)
    main.append(article)
  } else {
    layout.append(article)
    main.append(layout)
  }
  if (week) {
    for (const p of article.querySelectorAll('p')) {
      if (p.textContent.startsWith('Ask the room:')) p.setAttribute('data-prompt','ask')
      if (p.textContent.startsWith('Trace of the week:')) p.setAttribute('data-prompt','trace')
    }
    const offline=article.querySelector('[data-offline]')
    const activity=lessons[week]
    if (activity) {
      const [id,name,render]=activity
      const heading=article.querySelector('#'+id)
      let next=heading?.nextElementSibling
      while (next && next.tagName!=='H2') next=next.nextElementSibling
      if (next && !document.getElementById('practice')) {
        const panel=el('section',{id:'practice','aria-label':name,'data-exercise':week,tabindex:'-1'})
        panel.append(small('Optional practice'),el('h3',{},name))
        const scope=el('p',{},'These examples use simulated data. Nothing is saved, submitted or graded. ')
        if (Number(week)===5) scope.append(link('#game','The individual game is a separate assignment.'))
        else scope.append('Use your own class runs for the experiment brief.')
        panel.append(scope)
        render(panel)
        next.before(panel)
        const action=el('div',{'data-jump':''})
        action.append(link('#practice','Optional practice · '+name+' ↓'))
        intro.append(action)
      }
    }
    if (offline) {
      const row=intro.querySelector('[data-jump]')||el('div',{'data-jump':''})
      const a=offline.querySelector('a')
      a.textContent='Optional offline exercise →'
      row.append(a)
      if (!row.parentElement) intro.append(row)
      offline.remove()
    }
  }
  if (!home) {
    const sections=[...article.querySelectorAll(':scope > h2[id], :scope > [data-exercise]')]
    const short = {paper:'Reading guide',experiment:'Experiment',results:'Pooled results',studio:'Studio',
      lab:'Lab '+week,loop:'Agent loop',tools:'Tools and gates',harness:'Harness',window:'Context',
      retrieval:'Retrieval',mcp:'MCP',golden:'Golden set',judge:'Error analysis',cost:'Cost',
      injection:'Prompt injection',guardrails:'Guardrails',governance:'Governance',
      second:'Multi-agent systems',choice:week===7?'Buyer choices':'Model choice',spd:'Successes per dollar',
      serving:'Serving',customer:'Five jobs',manipulation:'Seller behavior',game:'Prompt-injection game'}
    const nav=el('nav',{'data-rail':'','aria-label':'On this page'})
    const list=el('div',{'data-links':''})
    const toggle=button('On this page',()=>setMenu(toggle.getAttribute('aria-expanded')!=='true'))
    const setMenu = open => {
      toggle.setAttribute('aria-expanded',open)
      nav.setAttribute('data-open',open)
    }
    setMenu(false)
    const items=sections.map((node)=>{
      const text=node.id==='practice'?'Optional practice':(week && short[node.id]) || node.textContent.trim()
      const a=link('#'+node.id,text)
      if(node.id==='practice') a.setAttribute('data-try','')
      a.addEventListener('click',()=>{
        setMenu(false)
        node.setAttribute('tabindex','-1')
        node.focus({preventScroll:true})
      })
      list.append(a)
      return a
    })
    const top=link('#course-start','Back to top ↑')
    top.onclick=()=>setMenu(false)
    list.append(top)
    nav.append(small('On this page'),toggle,list)
    nav.onkeydown = event=>{
      if (event.key==='Escape' && toggle.getAttribute('aria-expanded')==='true'){setMenu(false);toggle.focus()}
    }
    document.addEventListener('click',event=>{if (!nav.contains(event.target)) setMenu(false)})
    layout.prepend(nav)
    let active=-1, pending=false
    function highlight(){
      pending=false
      const next=sections.findLastIndex(node=>node.getBoundingClientRect().top<=Math.max(110,window.innerHeight*.22))
      if (next===active) return
      items[active]?.removeAttribute('aria-current')
      active=next
      const item=items[next]
      if (item) {
        item.setAttribute('aria-current','location')
        if (toggle.offsetWidth===0 && !nav.contains(document.activeElement)) {
          const rect=item.getBoundingClientRect(), bounds=nav.getBoundingClientRect()
          if (rect.bottom>bounds.bottom || rect.top<bounds.top) nav.scrollTop+=rect.top-bounds.top-bounds.height/2
        }
      }
    }
    function schedule(){if (!pending){pending=true;requestAnimationFrame(highlight)}}
    addEventListener('scroll',schedule,{passive:true})
    addEventListener('resize',schedule)
    highlight()
  }
  // Preserve the table tree. Only wide material needs its own keyboard-scrollable viewport.
  const scrollAreas=[]
  for (const node of article.querySelectorAll('table:not(.sched), figure:has(> svg:only-of-type)')) {
    if (main.classList.contains('og')) continue
    const area=el('div',{'data-pan':node.tagName==='TABLE'?'table':'drawing'})
    node.before(area)
    area.append(node)
    scrollAreas.push(area)
  }
  function fit(){
    for (const area of scrollAreas) {
      if (area.scrollWidth>area.clientWidth+1) {
        area.setAttribute('tabindex','0')
        area.setAttribute('role','region')
        area.setAttribute('aria-label','Scroll horizontally for the full '+area.dataset.pan)
      } else for(const attr of ['tabindex','role','aria-label']) area.removeAttribute(attr)
    }
  }
  addEventListener('resize',fit)
  fit()
})()
