from pathlib import Path
import hashlib,json,shutil
P=Path(__file__).resolve().parent;out=P/'website';data=out/'data';data.mkdir(parents=True,exist_ok=True);cohort=json.loads((P/'inputs/cohort.json').read_text());rows=json.loads((P/'results/study.json').read_text());summary=json.loads((P/'results/summary.json').read_text());seal=json.loads((P/'inputs/seal.json').read_text());cases=[];chunks={}
for start in range(0,240,10):
 name=f'cases-{start//10+1:02}.json';group=[]
 for c,r in zip(cohort[start:start+10],rows[start:start+10]):
  group.append(dict(context=c,result=r));a=r['methods']['primary-aging']['max_share_error'];b=r['methods']['capped-round-robin']['max_share_error'];cases.append(dict(**c,chunk=name,source_starved=r['methods']['source-fallback']['primary_starved'],aging_better=a[0]*b[1]<b[0]*a[1]))
 f=data/name;f.write_text(json.dumps(group,separators=(',',':'))+'\n');chunks[name]=dict(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
(data/'index.json').write_text(json.dumps(dict(cases=cases,chunks=chunks,summary=summary,seal=seal),separators=(',',':'))+'\n')
for f in (P/'src').iterdir():shutil.copy2(f,out/f.name)
shutil.copy2(P/'PROTOCOL.md',out/'PROTOCOL.md');(out/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Dispatch not found — Primary Lane</title><main><h1>This route has no saved dispatch.</h1><p><a href="/primary-lane/">Return to Primary Lane</a> and select a context from 1 to 240.</p></main></html>');assert len(cases)==240;print('Built240contexts/24shards; no scientific rescoring')
