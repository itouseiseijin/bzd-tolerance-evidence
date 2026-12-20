import {readFileSync, existsSync, readdirSync} from 'node:fs'
import {dirname, resolve} from 'node:path'
import assert from 'node:assert/strict'
const read = p => readFileSync(p,'utf8')
const seen = new Set()
for (const part of read('EVIDENCE.md').split(/^## /m).slice(1)) {
  const id = part.split(/\r?\n/)[0]
  if (!id.startsWith('E')) continue
  assert(/^E\d{2,}$/.test(id) && !seen.has(id),id)
  seen.add(id)
  assert(/https:\/\//.test(part) && /[一-龥]{6}/.test(part) && /[A-Za-z ]{45}/.test(part),id)
}
assert(seen.size >= 14 && seen.has('E05') && seen.has('E06') && seen.has('E13') && seen.has('E14'))
for (const folder of ['.', 'analysis', 'mechanisms', 'hypotheses']) {
for (const file of readdirSync(folder).filter(f=>f.endsWith('.md')).map(f=>resolve(folder,f))) {
  for (const [,path,anchor] of read(file).matchAll(/\]\(([^)#]+)(?:#([^)]+))?\)/g)) {
    if (path.startsWith('https://')) continue
    assert(existsSync(resolve(dirname(file),path)),path)
    if (anchor) assert(seen.has(anchor.toUpperCase()),anchor)
  }
}
}
console.log('Checked evidence IDs and local links:', ...seen)

const log = read('SCREENING-2026-12-20.md')
const rows = [...log.matchAll(/^\| (\d\d) \| \[(\d+)\]\(https:\/\/pubmed\.ncbi\.nlm\.nih\.gov\/\2\/\) \| ([CMX]) \| (.+) \|\r?$/gm)]
assert.equal(new Set(rows.map(m=>m[2])).size,41)
rows.forEach((m,i)=>{
  assert.equal(Number(m[1]),i+1)
  assert(/[一-龥].* \/ [A-Za-z]/.test(m[4]),m[2])
})
for (const [code,total] of Object.entries({C:4,M:2,X:35}))
  assert.equal(rows.filter(m=>m[3]===code).length,total)
console.log('Checked 41 screening decisions')
