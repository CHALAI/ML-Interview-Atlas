'use strict'

const AtlasModel = (() => {
  const intervals = [1, 3, 7, 14, 30]
  const pad = n => String(n).padStart(2, '0')
  const today = (d = new Date()) => [d.getFullYear(), pad(d.getMonth()+1), pad(d.getDate())].join('-')
  function shift(day, offset) {
    const d = new Date(day + 'T00:00:00Z')
    d.setUTCDate(d.getUTCDate() + offset)
    return d.toISOString().slice(0, 10)
  }
  function assess(previous, points, day) {
    if (![0, 1, 2, 3].includes(points)) throw new Error('Invalid self-check')
    // A second successful try on the same day cannot inflate the interval.
    const level = points < 3 ? 0 : previous?.last === day
      ? Math.max(1, previous.level) : Math.min(4, (previous?.level || 0) + 1)
    return {last:day, level, points, due:shift(day, intervals[level])}
  }
  function serialize(state) {
    return JSON.stringify({format:'ml-interview-atlas-v1', reviews:state}, null, 2)
  }
  function parse(text, cards) {
    const value = JSON.parse(text)
    const known = new Set(cards.map(c => c.id))
    if (value?.format !== 'ml-interview-atlas-v1' || !value.reviews ||
        typeof value.reviews !== 'object' || Array.isArray(value.reviews)) throw new Error('Invalid backup')
    const result = {}
    for (const [id, r] of Object.entries(value.reviews)) {
      if (!known.has(id) || typeof r?.last !== 'string' || !/^20\d\d-\d\d-\d\d$/.test(r.last) ||
          shift(r.last, 0) !== r.last || !Number.isInteger(r.level) || r.level < 0 || r.level > 4 ||
          ![0,1,2,3].includes(r.points) || (r.level > 0) !== (r.points === 3) ||
          r.due !== shift(r.last, intervals[r.level])) throw new Error('Invalid record')
      result[id] = {last:r.last,level:r.level,points:r.points,due:r.due}
    }
    return result
  }
  const status = (row, day) => !row ? 'new' : row.due <= day ? 'due' : 'later'
  function plan(cards, state, day, count = 3) {
    const intro = ['apple-03', 'google-01', 'amazon-08']
    const priorities = {due:0, new:1, later:2}
    const ordered = cards.map((c,i) => {
      const row = state[c.id]
      return {c, rank:priorities[status(row,day)], due: row?.due ?? '',
              index:intro.includes(c.id) ? intro.indexOf(c.id) : i + intro.length}
    }).sort((a,b) => a.rank - b.rank || a.due.localeCompare(b.due) || a.index - b.index)
    const queue = []
    while (ordered.length && queue.length < count) {
      const first = ordered[0]
      const next = ordered.findIndex(item => item.rank === first.rank && item.due === first.due &&
        !queue.some(q => q.track === item.c.track))
      queue.push(ordered.splice(Math.max(next, 0), 1)[0].c)
    }
    return queue
  }
  function filter(cards, state, day, {company='', track='', phase='', query=''} = {}) {
    const terms = query.toLowerCase().trim().split(/\s+/)
    return cards.filter(c => (!company || c.id.startsWith(company + '-')) && (!track || c.track === track) &&
      (!phase || status(state[c.id],day) === phase) && terms.every(t =>
        [c.id,c.en.title,c.en.question,c.zh.title,c.zh.question].join(' ').toLowerCase().includes(t)))
  }
  return {today, shift, assess, serialize, parse, status, plan, filter}
})()
if (typeof module !== 'undefined') module.exports = AtlasModel
