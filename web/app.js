'use strict'

const $ = id => document.getElementById(id)
const view = $('view')
const M = AtlasModel
const {cards, curve} = JSON.parse($('data').textContent)
const byId = new Map(cards.map(card => [card.id, card]))
const base = 'https://github.com/CHALAI/ML-Interview-Atlas/'
const key = 'ml-interview-atlas:reviews:v1'
const companies = {apple:'Apple', amazon:'Amazon', google:'Google', tiktok:'TikTok'}
const trackNames = {coding:['Coding','算法编程'], ml:['ML fundamentals','机器学习基础'],
  systems:['ML systems','系统设计'], research:['Research','研究讨论'], behavior:['Communication','沟通与协作']}
const routes = {practice:['Practice','练习'], bank:['Question bank','题库'], lab:['Ranking lab','排序实验'], progress:['Progress','进度']}
const hash = () => location.hash.slice(1).split('/')
let lang = hash()[0] === 'zh' || (!location.hash && navigator.language.startsWith('zh')) ? 'zh' : 'en'
const t = (en, zh) => lang === 'zh' ? zh : en
const company = c => companies[c.id.split('-')[0]]
const track = c => t(...trackNames[c.track])
const minutes = n => t(`${n} min`,`${n} 分钟`)
const two = n => String(n).padStart(2,'0')
const html = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
  .replaceAll('"','&quot;').replaceAll("'",'&#39;')
const icon = icon => `<svg class="ico" aria-hidden="true"><use href="#${icon}"/></svg>`
const external = (url, label) => `<a href="${html(url)}" target="_blank" rel="noopener">${label} ${icon('ext')}</a>`
const note = c => external(base+'blob/main/interview/'+t('en/','')+c.path, icon('book')+t('Study note','配套笔记'))
const phases = {new:['New','未练习'],due:['Due','待复习'],later:['Reviewed','已练习']}
const route = () => hash()[0] === 'zh' ? hash()[1] : hash()[0]
const url = path => '#' + t('','zh/') + path
const stats = () => Object.values(saved)
const due = () => cards.filter(c => M.status(saved[c.id],M.today()) === 'due')
let storage = true, saved = {}
try {
  const previous = localStorage.getItem(key)
  if (previous) saved = M.parse(previous,cards)
} catch { storage = false }
let plan = M.plan(cards,saved,M.today())
let current = plan[0], draft = {}, reviewed = {}, budget = 8
let filters = {company:'',track:'',phase:'',query:''}
let messageTimer
function message(text) {
  clearTimeout(messageTimer)
  $('notice').textContent = text
  $('notice').hidden = false
  messageTimer = setTimeout(() => { $('notice').hidden = true }, 4300)
}
function persist() {
  try {
    if (!storage) throw new Error()
    localStorage.setItem(key, M.serialize(saved))
  } catch {
    storage = false
    message(t('Temporary session. Export your progress before you leave.','当前为临时会话，请在离开前导出进度。'))
  }
}
function confirmChange(question, label, action) {
  const d = $('confirm')
  d.querySelector('p').textContent = question
  $('cancel').textContent = t('Cancel','取消')
  $('accept').textContent = label
  $('cancel').onclick = () => d.close()
  $('accept').onclick = () => { d.close(); action() }
  d.showModal()
}
function download(name, text, type='text/plain') {
  const a = document.createElement('a')
  const address = URL.createObjectURL(new Blob([text], {type}))
  a.href = address
  a.download = name
  a.click()
  setTimeout(() => URL.revokeObjectURL(address), 30000)
}
function paint() {
  const tab = Object.hasOwn(routes,route()) ? route() : 'practice'
  document.documentElement.lang = t('en','zh-CN')
  document.title = t(...routes[tab])+' · ML Interview Atlas'
  $('lang').innerHTML = icon('language') + t('中文','English')
  $('brand').href = url('practice')
  $('nav').innerHTML = Object.entries(routes).map(([r,n]) =>
    `<a href="${url(r)}" ${r===tab?'aria-current="page"':''}>${t(...n)}</a>`).join('')
  $('footer').innerHTML = `<span>${storage?t('Ratings stay in this browser. Drafts clear on reload.','自评分保存在当前浏览器。刷新后草稿会消失。'):
    t('Storage unavailable. Export ratings before leaving.','本地存储不可用，请及时导出进度。')}</span>
    <span>${external(base+t('tree/main/practice/coding','blob/main/practice/coding/README.zh-CN.md'), t('Python exercises','Python 编程练习'))}
    ${external(base+'blob/main/'+t('README.md','README.zh-CN.md'),t('Study guide','学习指南'))}</span>`
  ;({practice:renderPractice, bank:renderBank, progress:renderProgress, lab:renderLab})[tab]()
}
function routeChange() {
  lang = hash()[0] === 'zh' ? 'zh' : 'en'
  pause(work(current))
  const requested = byId.get(hash().at(-1))
  if (route() === 'practice' && requested) {
    current = requested
    if (!plan.includes(current)) plan = [current]
  }
  paint()
  window.scrollTo(0,0)
}
function navigate(path) {
  if (location.hash === url(path)) routeChange()
  else location.hash = url(path)
}
$('lang').onclick = () => {
  const parts = hash()
  if (parts[0] === 'zh') parts.shift()
  lang = t('zh','en')
  history.replaceState(null,'',url(parts.join('/') || 'practice'))
  paint()
}
function work(card) {
  return draft[card.id] ??= {note:'', revealed:false,hint:false, checks:new Set(), seconds:60*card.minutes, end:0}
}
function remaining(w) {
  return w.end ? Math.max(0,Math.ceil((w.end-Date.now())/1000)) : w.seconds
}
function timerDisplay(w) {
  const left = remaining(w)
  if (left === 0) { w.seconds=0; w.end=0 }
  $('timer').textContent = two(Math.floor(left/60)) + ':' + two(left%60)
  $('start').textContent = left === 0 ? t('Restart','重来') : w.end ? t('Pause','暂停') :
    left === current.minutes*60 ? t('Start','计时') : t('Resume','继续')
}
setInterval(() => { if ($('timer')) timerDisplay(work(current)) },500)
function pause(w) { w.seconds = remaining(w); w.end = 0 }
function session(next) {
  if (!next.length) return
  for (const c of next) {
    const old = work(c)
    draft[c.id] = {note:old.note,revealed:false,hint:false,checks:new Set(),seconds:60*c.minutes,end:0}
  }
  reviewed = {}
  plan = next
  navigate('practice/'+next[0].id)
}
function cover() {
  return `<svg class="mountain" viewBox="0 0 324 96" preserveAspectRatio="none" aria-hidden="true">
    <circle cx="249" cy="29" r="15" fill="#ffcd7a"/>
    <path d="M0 93 55 35 83 55 130 18 179 68 227 50 275 70 324 40V96H0" fill="#4259b1"/>
    <path d="m86 75 43-56 55 64-22-11-31-31-18 25z" fill="#8eb5f4"/>
    <path d="M0 79 58 53 116 85 202 21 264 71 301 52 324 56V96H0" fill="#283c92"/>
    <path d="m165 52 37-31 42 34-23-8-21-12-18 14-3-4z" fill="#cfdeff"/>
    <path d="M0 91C71 61 102 95 161 70S255 85 333 62V96H0" fill="#172965"/>
    <path d="M224 96Q237 86 202 83T175 72L200 59 202 38" stroke="#ffcc73" stroke-width="2" fill="none" stroke-dasharray="4 3"/>
    <path d="M202 22V4l15 5-15 5" fill="#ffcc73" stroke="#ffcc73" stroke-width="1.6"/>
  </svg>`
}
function sidebar() {
  const total = plan.reduce((a,c)=>a+c.minutes,0)
  const done = plan.filter(c => reviewed[c.id] !== undefined).length
  return `<aside class="panel route">
    <div class="summit"><div class="line"><strong>${t('Practice set','本轮练习')}</strong><span>${minutes(total)}</span></div>
    <div class="step">${done} / ${plan.length} ${t('reviewed','已自评')}</div>${cover()}</div>
    <div class="steps">${plan.map((c,i) => `<a href="${url('practice/'+c.id)}" ${c===current?'aria-current="step"':''}>
      <span class="num ${reviewed[c.id]!==undefined?'success':''}">${reviewed[c.id]!==undefined?icon('check'):two(i+1)}</span>
      <span><b>${html(c[lang].title)}</b><small>${track(c)} · ${minutes(c.minutes)}</small></span></a>`).join('')}</div>
    <a class="browse" href="${url('bank')}">${t('Build another set','自选练习')} ${icon('next')}</a>
  </aside>`
}
function renderPractice() {
  const c=current, item=c[lang], w=work(c)
  const done = reviewed[c.id] !== undefined
  const next = plan.find(row => row!==c && reviewed[row.id]===undefined)
  view.innerHTML = `<div class="line intro"><div><h1>${t('Practice room','模拟练习')}</h1>
    <p>${t('Think out loud. Check your reasoning, then try a follow-up.','先讲出思路，再核对推理，最后试试追问。')}</p></div>
    <a class="due" href="${url('progress')}">${stats().length} / ${cards.length} ${t('practiced','已练习')} ${icon('next')}</a></div>
    <div class="layout"><section class="panel task">
    <div class="line details"><span><b class="tag">${track(c)}</b>${company(c)} · ${c.id.slice(-2)}</span>
    <span class="timer">${icon('clock')}<b id="timer"></b><button class="subtle" id="start"></button></span></div>
    <h2>${html(item.title)}</h2>
    <p class="prompt">${html(item.question)}</p>
    <div class="line"><button id="hint" aria-expanded="${w.hint}">${icon('light')}${w.hint?t('Hide hint','收起提示'):t('Get a hint','查看提示')}</button>${note(c)}</div>
    <p id="tip" ${w.hint?'':'hidden'}>${html(item.hint)}</p>
    <div class="line pad"><label for="draft">${t('Your reasoning','你的解题思路')}</label>
    <button class="subtle" id="saveNote">${t('Download notes','下载笔记')}</button></div>
    <textarea id="draft" rows="4" maxlength="30000" placeholder="${t('State an assumption, work a tiny example, check the boundary…','写下假设，手推一个小例子，再考虑边界条件……')}"></textarea>
    <div class="line reveal"><small>${t('Private draft · cleared on reload','仅当前页面可见 · 刷新后清空')}</small>
    <button class="primary" id="reveal" aria-expanded="${w.revealed}">${w.revealed?t('Hide solution','收起解法'):t('Check my reasoning','对照解法')} ${icon('next')}</button></div>
    <div id="solution" ${w.revealed?'':'hidden'}>
      <h3 tabindex="-1">${t('Worked answer','参考解法')}</h3><p>${html(item.answer)}</p>
      <div class="follow"><strong>${t('Follow-up','追问')}</strong><p>${html(item.follow)}</p></div>
      <fieldset><legend>${t('Which points did you cover on your own?','独立作答时，你做到了哪几项？')}</legend>
      ${item.checks.map((text,i)=>`<label><input type="checkbox" value="${i}" ${w.checks.has(i)?'checked':''} ${done?'disabled':''}>${html(text)}</label>`).join('')}</fieldset>
      <div class="line save"><strong id="score"></strong>
      <button class="primary" id="rate">${done?(next?t('Next question','下一题'):t('See progress','查看进度')):t('Save self-check','保存自评')} ${icon('next')}</button></div>
    </div></section>${sidebar()}</div>`
  $('draft').value=w.note
  $('draft').oninput=()=>{w.note=$('draft').value}
  $('saveNote').onclick=()=>download(c.id+'.txt',[item.title,item.question,w.note].join('\n\n'))
  $('hint').onclick=()=>{w.hint=!w.hint;renderPractice();$('hint').focus({preventScroll:true})}
  $('start').onclick=()=>{
    if (w.end) pause(w)
    else { if(!w.seconds) w.seconds=c.minutes*60; w.end=Date.now()+1000*w.seconds }
    timerDisplay(w)
  }
  timerDisplay(w)
  $('reveal').onclick=()=>{
    w.revealed=!w.revealed
    if(w.revealed) pause(w)
    renderPractice()
    if (w.revealed) {
      const heading = $('solution').querySelector('h3')
      heading.focus({preventScroll:true});heading.scrollIntoView({block:'start'})
    } else $('reveal').focus()
  }
  const score=()=>{
    const when = done ? saved[c.id].due : M.assess(saved[c.id],w.checks.size,M.today()).due
    $('score').textContent=`${w.checks.size}/3 · ${t('Next review','下次复习')} ${when}`
  }
  score()
  for(const input of view.querySelectorAll('input[type=checkbox]')) input.onchange=()=>{
    if(input.checked) w.checks.add(+input.value)
    else w.checks.delete(+input.value)
    score()
  }
  $('rate').onclick=()=>{
    if (done) return navigate(next?'practice/'+next.id:'progress')
    pause(w)
    saved[c.id]=M.assess(saved[c.id],w.checks.size,M.today())
    reviewed[c.id]=w.checks.size
    persist()
    renderPractice()
    $('rate').focus()
  }
}

function title(heading, intro) {
  return `<div class="intro"><h1>${heading}</h1><p>${intro}</p></div>`
}
function menu(key, placeholder, options) {
  return `<select id="${key}" aria-label="${placeholder}"><option value="">${placeholder}</option>
    ${Object.entries(options).map(([id, label])=>`<option value="${id}" ${filters[key]===id?'selected':''}>${Array.isArray(label)?t(...label):label}</option>`).join('')}</select>`
}
function list(rows) {
  return rows.map(c => {
    const state = M.status(saved[c.id],M.today())
    return `<a class="entry" href="${url('practice/'+c.id)}"><span class="id">${company(c)} · ${c.id.slice(-2)}</span>
      <span><strong>${html(c[lang].title)}</strong><small>${track(c)} · ${minutes(c.minutes)}</small></span>
      <span class="chip ${state}">${t(...phases[state])}</span>${icon('next')}</a>`
  }).join('')
}
function renderBank() {
  view.innerHTML = title(t('Question bank','练习题库'),t('Original exercises paired with study notes. Company labels organize topics, not hiring claims.',
    '每道原创题都配有学习笔记。公司标签用于组织主题，不代表真实考题。')) +
    `<section class="panel"><div class="filters"><input type="search" id="query" aria-label="${t('Search','搜索')}" placeholder="${t('Search both languages…','搜索中英文题目……')}">
    ${menu('company',t('All companies','全部公司'),companies)}
    ${menu('track',t('All topics','全部方向'),trackNames)}
    ${menu('phase',t('All statuses','全部状态'),phases)}</div>
    <div class="line count"><b id="matches" aria-live="polite"></b><button id="mix" class="primary"></button></div>
    <div id="results"></div></section>`
  function show() {
    const rows = M.filter(cards,saved,M.today(),filters)
    $('matches').textContent=t(`${rows.length} questions`,`${rows.length} 道题`)
    $('results').innerHTML=list(rows)||`<p class="count">${t('No matches. Try removing a filter.','没有匹配项，试试减少筛选条件。')}</p>`
    $('mix').hidden=!rows.length
    const n=Math.min(3,rows.length)
    $('mix').textContent=t(`Practice ${n}${n===1?' question':' questions'}`,`练习 ${n} 题`)
    $('mix').onclick=()=>session(M.plan(rows,saved,M.today()))
  }
  $('query').value=filters.query
  for (const id of Object.keys(filters)) $(id).oninput=()=>{filters[id]=$(id).value;show()}
  show()
}
function renderProgress() {
  const pending = due(), seen = stats().length
  const future = stats().filter(r=>r.due>M.today()).map(r=>r.due).sort()[0]
  view.innerHTML = title(t('Your progress','复习进度'),t('A partial answer returns tomorrow. Full self-checks move to 3, 7, 14 and then 30 days.',
    '未满分的题明天再练。连续自评满分后，复习间隔依次变为 3、7、14 和 30 天。')) + `<div class="layout">
    <section class="panel task"><div class="line"><h2>${t('By topic','各方向进度')}</h2><b class="tag">${seen} / ${cards.length}</b></div>
    ${Object.entries(trackNames).map(([key,name])=>{
      const group=cards.filter(c=>c.track===key), n=group.filter(c=>saved[c.id]).length
      return `<div class="topic"><span>${t(...name)}</span><progress value="${n}" max="${group.length}" aria-label="${t(...name)}"></progress><b>${n} / ${group.length}</b></div>`
    }).join('')}
    <h3>${t('Review queue','待复习')}</h3>
    ${pending.length?list(pending):`<p>${future?t('Next review on ','下次复习日期为 ')+future:t('Save a self-check to schedule your first review.','完成第一次自评后，这里会显示复习安排。')}</p>`}
    <button class="primary" id="again">${pending.length?t('Practice due questions','开始复习'):t('Start another set','开始下一轮')} ${icon('next')}</button>
    </section>
    <aside class="panel settings"><h3>${t('Local backup','本地备份')}</h3>
    <p>${t('Exports include question IDs, scores and dates. Your written answers stay out of the backup.','备份只保存题号、分数和日期。作答草稿需在题目页单独下载。')}</p>
    <button id="backup">${t('Export progress','导出进度')}</button>
    <button id="restore">${t('Restore backup','导入进度')}</button>
    <input hidden type="file" id="upload" accept=".json,application/json">
    <button class="subtle" id="clear">${t('Clear ratings','清空自评')}</button></aside></div>`
  $('again').onclick=()=>session(M.plan(pending.length?pending:cards,saved,M.today()))
  $('backup').onclick=()=>download('atlas-progress.json',M.serialize(saved),'application/json')
  $('restore').onclick=()=>$('upload').click()
  function replace(next) {
    saved=next
    reviewed={}
    for(const draftRow of Object.values(draft)){draftRow.checks.clear();draftRow.revealed=false}
    plan=M.plan(cards,saved,M.today())
    current=plan[0]
    persist()
    paint()
  }
  $('upload').onchange=async e=>{
    const file=e.target.files[0]
    if(!file)return
    e.target.value=''
    try {
      if(file.size>100000)throw new Error()
      const next=M.parse(await file.text(),cards), n=Object.keys(next).length
      confirmChange(t(`Replace all ratings with ${n} saved records?`,`用备份中的 ${n} 条记录覆盖当前进度？`),
        t('Restore','确认导入'),()=>replace(next))
    } catch { message(t('Invalid backup. Existing progress kept.','备份无效，已保留原有进度。')) }
  }
  $('clear').onclick=()=>confirmChange(t('Clear all saved ratings on this device?','清空此设备上的全部自评记录？'),t('Clear ratings','确认清空'),()=>replace({}))
}
function renderLab() {
  view.innerHTML = title(t('How deep should retrieval go?','召回多少候选才值得？'),
    t('Set a mean scoring budget. Compare the full ranker’s two best items with what survives a smaller pool.',
      '给精排设置平均预算，比较两种策略能保留多少全量精排的前两名。')) +
    `<div class="layout"><section class="panel task">
    <div class="line"><label for="budget">${t('Mean budget per request','每次请求的平均预算')}</label><output for="budget" id="amount"></output></div>
    <input id="budget" type="range" min="2" max="16" step="1" value="${budget}">
    <div class="line"><small>2</small><small>16</small></div>
    <div id="metrics" aria-live="polite"></div>
    <div class="follow"><strong>${t('Interview follow-up','面试追问')}</strong>
    <p>${t('If P95 must stay at or below 10 candidates, which policy would you ship? What does this experiment leave unmeasured?',
      '如果第 95 百分位的打分量不能超过 10 个候选，你会选哪种策略？实验还缺哪些指标？')}</p></div>
    <details><summary>${t('Reason through the default budget','查看默认预算的推理过程')}</summary>
    <p>${t('At K = 8 the fixed policy scores eight items for every request. Its coverage is higher and its P95 is 8 versus 15. This is a proxy for cost. Measure actual tail latency, relevance and performance for rare queries before rollout.',
      '预算为 8 时，固定策略的覆盖率更高，P95 也更低（8 对 15）。打分量只能粗略代表成本，上线前还要测实际尾延迟、相关性和长尾查询表现。')}</p></details>
    </section><aside class="panel settings">
    <h3>${t('Inside the experiment','实验设计')}</h3>
    <p>${t('Each synthetic request retrieves 24 items. A fixed policy forwards K items. The adaptive policy forwards 2 to 16 items within a score margin of the leader.',
      '每个模拟请求召回 24 个候选。固定策略只转交前 K 个，自适应策略按与第一名的分差截断，最少 2 个、最多 16 个。')}</p>
    <p>${t('Select the best feasible margin on 300 calibration requests. Evaluate on 500 separate requests. Moving the slider explores the same held-out set.',
      '在 300 个校准请求上选择满足平均预算、覆盖率最高的阈值，再用另外 500 个请求评估。滑块反复使用同一份留出集。')}</p>
    ${external(base+'blob/main/interview/labs/retrieval-budget.ipynb',t('Reproduce in Python','用 Python 复现'))}</aside></div>`
  function update() {
    budget=+$('budget').value
    const row=curve.find(item=>item.k===budget)
    $('amount').textContent='K = '+budget
    function bar(label,result) {
      if(!result)return `<p>${t('No tested margin met this budget on calibration data.','校准集中没有满足当前预算的候选阈值。')}</p>`
      return `<div class="metric"><div class="line"><strong>${label}</strong><b>${(100*result.hits/result.total).toFixed(1)}%</b></div>
        <progress aria-label="${label}" max="${result.total}" value="${result.hits}"></progress>
        <small>${result.hits} / ${result.total} ${t('retained','保留')} · ${t('Mean','平均')} K ${+result.mean.toFixed(2)} · P95 K ${result.tail}</small></div>`
    }
    $('metrics').innerHTML=bar(t('Fixed pool','固定数量'),row.fixed)+
      bar(t('Adaptive pool','自适应数量')+' · '+t('margin ','分差阈值 ')+row.margin,row.adaptive)+
      (row.adaptive?.mean>budget?`<p class="alert">${t('The held-out average exceeds this budget.','留出集的平均打分量超过了预算。')}</p>`:'')
  }
  $('budget').oninput=update
  update()
}
window.addEventListener('hashchange',routeChange)
if (location.hash) routeChange()
else paint()
