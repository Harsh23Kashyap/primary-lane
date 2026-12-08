"""Independent exact dispatch and recurrence-certificate verifier."""
from pathlib import Path
from fractions import Fraction as F
import argparse,hashlib,itertools,json,time
P=Path(__file__).resolve().parents[1];METHODS=['source-fallback','capped-round-robin','primary-aging']
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def q(f):return [f.numerator,f.denominator]
def key(method,a,ptr):
 if method=='source-fallback':return a[1:]
 if method=='capped-round-robin':return a+[ptr]
 return a[:]
def pick(c,method,a,ptr):
 n=len(a);wait=[max(c['waits'])*c['primary_multiplier']]+c['waits'];eligible=[i for i in range(2,n+1)if a[i-1]>=wait[i-1]]
 if method=='capped-round-robin':
  eligible=[1]+eligible;candidate=ptr
  while candidate not in eligible:candidate=1 if candidate==n else candidate+1
  return candidate,eligible,[]
 if method=='primary-aging'and a[0]>=wait[0]:eligible.insert(0,1)
 chosen=None;scores=[]
 for i in eligible:
  scores.append(dict(queue=i,score=q(F(a[i-1],wait[i-1]))))
  if chosen is None:chosen=i;continue
  lhs=a[i-1]*wait[chosen-1];rhs=a[chosen-1]*wait[i-1]
  if lhs>rhs or lhs==rhs and ((c['tie']=='low'and i<chosen)or(c['tie']=='high'and i>chosen)):chosen=i
 return chosen if chosen is not None else 1,eligible,scores

def aggregate(items):
 result=dict(contexts=len(items),methods={})
 for m in METHODS:
  runs=[x['methods'][m]for x in items];result['methods'][m]=dict(certified=sum(bool(r['certified'])for r in runs),primary_starved=sum(r['primary_starved']is True for r in runs),primary_recurrent=sum(r['primary_starved']is False for r in runs),uncertified=sum(not r['certified']for r in runs))
 diffs=[F(*x['methods']['primary-aging']['max_share_error'])-F(*x['methods']['capped-round-robin']['max_share_error'])for x in items if x['methods']['primary-aging']['certified']and x['methods']['capped-round-robin']['certified']]
 result['aging_vs_RR_share_error']=dict(paired=len(diffs),lower=sum(v<0 for v in diffs),tied=sum(v==0 for v in diffs),higher=sum(v>0 for v in diffs),mean_aging_minus_RR=q(sum(diffs)/len(diffs))if diffs else None);return result

def check(directory=None,report=None):
 started=time.perf_counter();out=Path(directory)if directory else P/'results';seal=json.loads((P/'inputs/seal.json').read_text());assert sha(P/'PROTOCOL.md')==seal['protocol_sha256']and sha(P/'inputs/cohort.json')==seal['cohort_sha256'];cset=json.loads((P/'inputs/cohort.json').read_text());rows=json.loads((out/'study.json').read_text());summary=json.loads((out/'summary.json').read_text());assert sha(out/'study.json')==summary['study_sha256'];expected=[]
 for w,s,initial,tie,mult in itertools.product([[2],[2,4],[2,4,8],[3],[3,6],[3,6,12]],[1,2,4,8,16],['cold','ready'],['low','high'],[1,2]):expected.append(dict(id=len(expected)+1,waits=w,slice=s,initial=initial,tie=tie,primary_multiplier=mult,budget=65536))
 assert cset==expected and len(rows)==240;transitions=0;certificates=0;scorefields=0
 for c,r in zip(cset,rows):
  assert r['id']==c['id']and list(r['methods'])==METHODS;n=len(c['waits'])+1
  for method,run in r['methods'].items():
   a=[0 if c['initial']=='cold'else max(c['waits'])]*n;ptr=1;seen={}
   for j,t in enumerate(run['trace']):
    k=key(method,a,ptr);assert tuple(k)not in seen,'Trace goes beyond first repeated state';seen[tuple(k)]=j;chosen,eligible,scores=pick(c,method,a,ptr);after=[v+c['slice']for v in a];after[chosen-1]=c['slice'];nextptr=chosen%n+1 if method=='capped-round-robin'else ptr
    wanted=dict(step=j,key=k,before=a,pointer=ptr,eligible=eligible,scores=scores,chosen=chosen,after=after,next_pointer=nextptr);assert t==wanted,(c['id'],method,j)
    if chosen>1:assert a[chosen-1]>=c['waits'][chosen-2]
    if method=='source-fallback':
     # Primary age is omitted only because this method's entire transition is independent of it.
     assert pick(c,method,[0]+a[1:],ptr)==pick(c,method,[1000000]+a[1:],ptr)
    transitions+=1;scorefields+=len(scores);a=after;ptr=nextptr
   finalkey=key(method,a,ptr)
   if not run['certified']:
    assert len(run['trace'])==c['budget']and tuple(finalkey)not in seen and run['primary_starved']is None;continue
   assert tuple(finalkey)in seen;begin=seen[tuple(finalkey)];cycle=run['trace'][begin:];order=[t['chosen']for t in cycle];L=len(order);counts=[sum(t==i for t in order)for i in range(1,n+1)];shares=[F(v,L)for v in counts];denoms=[max(c['waits'])*c['primary_multiplier']]+c['waits'];weights=[F(1,w)for w in denoms];targets=[w/sum(weights)for w in weights];primary=[i for i,v in enumerate(order)if v==1];gaps=[]
   if primary:
    for i,a0 in enumerate(primary):b0=primary[i+1]if i+1<len(primary)else primary[0]+L;gaps.append((b0-a0)*c['slice'])
   wanted=dict(certified=True,transient=begin,cycle_length=L,repeated_key=finalkey,repeated_ages=a,repeated_pointer=ptr,trace=run['trace'],cycle_order=order,cycle_counts=counts,cycle_shares=[q(v)for v in shares],target_shares=[q(v)for v in targets],max_share_error=q(max(abs(x-y)for x,y in zip(shares,targets))),unserved_queues=[i for i,v in enumerate(counts,1)if v==0],primary_starved=not bool(primary),primary_gaps=gaps,max_primary_gap=max(gaps)if gaps else None);assert run==wanted,(c['id'],method,'certificate');certificates+=1
   # Replay the complete stored cycle from its repeated decision state, not just its summary count.
   replay=a[:];pointer=ptr
   for expected_choice in order:
    got,_,_=pick(c,method,replay,pointer);assert got==expected_choice;replay=[v+c['slice']for v in replay];replay[got-1]=c['slice'];pointer=got%n+1 if method=='capped-round-robin'else pointer
   assert key(method,replay,pointer)==finalkey
 assert {k:summary[k]for k in ['contexts','methods','aging_vs_RR_share_error']}==aggregate(rows)
 for field,groups in summary['strata'].items():
  assert set(groups)=={str(c[field])for c in cset}
  for value,group in groups.items():assert group==aggregate([r for c,r in zip(cset,rows)if str(c[field])==value])
 assert summary['saved_transitions']==transitions and summary['source_primary_starved_with_s_above_max_wait']==sum(c['slice']>max(c['waits'])and r['methods']['source-fallback']['primary_starved']is True for c,r in zip(cset,rows))
 result=dict(passed=True,contexts=240,certified_cycles=certificates,transitions=transitions,exact_score_fields=scorefields,complete_cycle_replays=True,all_waiting_gates_summaries_strata_and_omitted_primary_state_checks=True,seconds=time.perf_counter()-started,scope='Independent integer cross-product decisions and deterministic recurrence certificates for fixed backlogged queues; no kernel/learned-policy claim')
 f=Path(report)if report else P/'analysis/independent-validation.json';f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--results');parser.add_argument('--report');a=parser.parse_args();check(a.results,a.report)
