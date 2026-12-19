import {appendFileSync} from 'node:fs'
const term = '(benzodiazepin*[tiab] OR diazepam[tiab] OR lorazepam[tiab] OR alprazolam[tiab] OR clonazepam[tiab]) AND (tolerance[tiab] OR resensiti*[tiab] OR flumazenil[tiab] OR tapering[tiab])'
const params = new URLSearchParams({db:'pubmed',term,datetype:'edat',reldate:'62',retmode:'json',retmax:'100'})
const res = await fetch('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+params,{signal:AbortSignal.timeout(30000)})
if (!res.ok) throw Error(String(res.status))
const {esearchresult:r} = await res.json()
if (r.error || r.errorlist || !Array.isArray(r.idlist) || !/^\d+$/.test(r.count)) throw Error(JSON.stringify(r))
const link = 'https://pubmed.ncbi.nlm.nih.gov/?term='+encodeURIComponent(term+' AND "last 62 days"[edat]')
const out = ['## 待审核 / Awaiting review ('+r.count+')','[全部结果 / All results]('+link+')','',...r.idlist.map(id=>'- [PMID '+id+'](https://pubmed.ncbi.nlm.nih.gov/'+id+'/)')].join('\n')
if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY,out+'\n')
else console.log(out)
