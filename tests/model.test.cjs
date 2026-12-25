const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const model = require('../web/model.js')
const dir = path.resolve(__dirname, '../practice/cards')
const all = fs.readdirSync(dir).filter(f => f.endsWith('.json')).flatMap(f => JSON.parse(fs.readFileSync(path.join(dir,f),'utf8')))
const day = '2026-12-30'
const id = 'amazon-03'
const row = {last:day,due:'2027-01-02',level:1,points:3}

test('the opening set takes 20 minutes across three topics',()=>{
  const set = model.plan(all,{},day)
  assert.deepEqual(set.map(c=>c.id),['apple-03','google-01','amazon-08'])
  assert.equal(set.reduce((n,c)=>n+c.minutes,0),20)
})
test('overdue, then new, then soonest scheduled',()=>{
  const subset = all.filter(c=>c.id.startsWith('google-')).slice(0,3)
  const saved={[subset[0].id]:row,[subset[2].id]:model.assess(null,1,'2026-12-29')}
  assert.deepEqual(model.plan(subset,saved,day),[subset[2],subset[1],subset[0]])
  assert.deepEqual(model.plan([],{},day),[])
})
test('calendar spacing, leap day and same-day repeat protection',()=>{
  assert.equal(model.shift('2028-02-28',1),'2028-02-29')
  const first=model.assess(null,3,day)
  assert.deepEqual(first,row)
  assert.deepEqual(model.assess(first,3,day),row)
  let next=first
  for (const interval of [7,14,30,30]){
    next=model.assess(next,3,next.due)
    assert.equal(next.due,model.shift(next.last,interval))
  }
  assert.equal(model.assess(next,2,next.due).level,0)
})
test('ratings round trip without drafts or unexpected fields',()=>{
  const backup = model.serialize({[id]:{...row, note:'discard'}})
  assert.deepEqual(model.parse(backup,all),{[id]:row})
})
test('reject a corrupt backup as a whole',()=>{
  for(const entry of [{...row,due:'2042-01-01'},{...row,last:'2025-02-31'},{...row,level:8},{...row,points:2}]){
    assert.throws(()=>model.parse(model.serialize({[id]:row,'google-03':entry}),all))
  }
  assert.throws(()=>model.parse(model.serialize({invalid:row}),all))
  assert.throws(()=>model.parse('{}',all))
})
test('filter by topic and company, query either language, keep identical IDs',()=>{
  const q=model.filter(all,{},day,{company:'apple',track:'ml',query:'cosine'})
  assert.ok(q.some(c=>c.id==='apple-03'))
  assert.ok(model.filter(all,{},day,{query:q[0].zh.title}).includes(q[0]))
  assert.equal(model.filter(all,{[id]:row},day,{phase:'new'}).length,72)
})
