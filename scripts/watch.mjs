import {appendFileSync} from 'node:fs'
const term = '("Benzodiazepines"[Mesh] OR benzodiazepin*[tiab] OR diazepam[tiab] OR lorazepam[tiab] OR alprazolam[tiab] OR clonazepam[tiab] OR chlordiazepoxide[tiab] OR midazolam[tiab]) AND (tolerance[tiab] OR resensiti*[tiab] OR flumazenil[tiab] OR tapering[tiab] OR CaMKII*[tiab] OR CaMK2*[tiab] OR "CaM kinase II"[tiab] OR "calcium-calmodulin-dependent protein kinase type 2"[Mesh] OR ((dextromethorphan[tiab] OR dextrorphan[tiab] OR DXM[tiab] OR NMDA[tiab] OR NMDAR*[tiab] OR "Excitatory Amino Acid Antagonists"[Mesh] OR "N-Methylaspartate/antagonists and inhibitors"[Mesh] OR ketamine[tiab] OR esketamine[tiab] OR memantine[tiab] OR amantadine[tiab] OR dizocilpine[tiab] OR MK-801[tiab] OR "nitrous oxide"[tiab]) AND (adaptation[tiab] OR sensitization[tiab] OR withdrawal[tiab] OR plasticity[tiab] OR desensitization[tiab])))'
const params = new URLSearchParams({db:'pubmed',term,datetype:'edat',reldate:'62',retmode:'json',retmax:'100'})
const res = await fetch('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+params,{signal:AbortSignal.timeout(30000)})
if (!res.ok) throw Error(String(res.status))
const {esearchresult:r} = await res.json()
if (r.error || r.errorlist || !Array.isArray(r.idlist) || !/^\d+$/.test(r.count)) throw Error(JSON.stringify(r))
const link = 'https://pubmed.ncbi.nlm.nih.gov/?term='+encodeURIComponent(term+' AND "last 62 days"[edat]')
const out = ['## 待审核 / Awaiting review ('+r.count+')','[全部结果 / All results]('+link+')','',...r.idlist.map(id=>'- [PMID '+id+'](https://pubmed.ncbi.nlm.nih.gov/'+id+'/)')].join('\n')
if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY,out+'\n')
else console.log(out)
