"""Discrete queue-rule recurrence audit; no kernel or learned model execution."""
from pathlib import Path
from fractions import Fraction as F
import argparse,datetime,hashlib,json,platform,sys,time
P=Path(__file__).resolve().parents[1];METHODS=['source-fallback','capped-round-robin','primary-aging']
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def q(f):return [f.numerator,f.denominator]
def validate(c):
 assert set(c)=={'id','waits','slice','initial','tie','primary_multiplier','budget'}
 assert type(c['id'])is int and 1<=c['id']<=240
 assert type(c['waits'])is list and all(type(v)is int for v in c['waits'])and c['waits']in [[2],[2,4],[2,4,8],[3],[3,6],[3,6,12]]
 assert type(c['slice'])is int and c['slice']in [1,2,4,8,16]
 assert c['initial']in ['cold','ready']and c['tie']in ['low','high']
 assert type(c['primary_multiplier'])is int and c['primary_multiplier']in [1,2]
 assert type(c['budget'])is int and c['budget']==65536

def decision(c,method,ages,pointer):
 n=len(ages);wait=[max(c['waits'])*c['primary_multiplier']]+c['waits'];eligible=[i+1 for i in range(1,n)if ages[i]>=wait[i]];scores=[]
 if method=='capped-round-robin':
  eligible=[1]+eligible
  chosen=next((pointer-1+j)%n+1 for j in range(n)if (pointer-1+j)%n+1 in eligible)
 else:
  if method=='primary-aging'and ages[0]>=wait[0]:eligible=[1]+eligible
  scores=[dict(queue=i,score=q(F(ages[i-1],wait[i-1])))for i in eligible]
  chosen=max(eligible,key=lambda i:(F(ages[i-1],wait[i-1]),-i if c['tie']=='low'else i))if eligible else 1
 return chosen,eligible,scores

def statekey(method,ages,pointer):return tuple(ages[1:])if method=='source-fallback'else tuple(ages+[pointer])if method=='capped-round-robin'else tuple(ages)
def simulate(c,method):
 n=len(c['waits'])+1;ages=[0 if c['initial']=='cold'else max(c['waits'])]*n;pointer=1;seen={};trace=[]
 for step in range(c['budget']+1):
  key=statekey(method,ages,pointer)
  if key in seen:
   start=seen[key];cycle=trace[start:];order=[x['chosen']for x in cycle];length=len(order);counts=[order.count(i)for i in range(1,n+1)];shares=[F(x,length)for x in counts];weights=[F(1,max(c['waits'])*c['primary_multiplier'])]+[F(1,x)for x in c['waits']];target=[w/sum(weights)for w in weights];pos=[i for i,v in enumerate(order)if v==1];gaps=[(b-a)*c['slice']for a,b in zip(pos,pos[1:]+[pos[0]+length])]if pos else []
   return dict(certified=True,transient=start,cycle_length=length,repeated_key=list(key),repeated_ages=ages,repeated_pointer=pointer,trace=trace,cycle_order=order,cycle_counts=counts,cycle_shares=[q(x)for x in shares],target_shares=[q(x)for x in target],max_share_error=q(max(abs(x-y)for x,y in zip(shares,target))),unserved_queues=[i for i,count in enumerate(counts,1)if count==0],primary_starved=not pos,primary_gaps=gaps,max_primary_gap=max(gaps)if gaps else None)
  if step==c['budget']:break
  seen[key]=step;chosen,eligible,scores=decision(c,method,ages,pointer);after=[(0 if i==chosen-1 else age)+c['slice']for i,age in enumerate(ages)];nextpointer=chosen%n+1 if method=='capped-round-robin'else pointer;trace.append(dict(step=step,key=list(key),before=ages,pointer=pointer,eligible=eligible,scores=scores,chosen=chosen,after=after,next_pointer=nextpointer));ages=after;pointer=nextpointer
 return dict(certified=False,trace=trace,primary_starved=None,cycle_length=None,max_share_error=None,max_primary_gap=None,unserved_queues=None)
def aggregate(items):
 result=dict(contexts=len(items),methods={})
 for method in METHODS:
  runs=[x['methods'][method]for x in items];result['methods'][method]=dict(certified=sum(r['certified']for r in runs),primary_starved=sum(r['primary_starved']is True for r in runs),primary_recurrent=sum(r['primary_starved']is False for r in runs),uncertified=sum(not r['certified']for r in runs))
 diffs=[F(*x['methods']['primary-aging']['max_share_error'])-F(*x['methods']['capped-round-robin']['max_share_error'])for x in items if x['methods']['primary-aging']['certified']and x['methods']['capped-round-robin']['certified']]
 result['aging_vs_RR_share_error']=dict(paired=len(diffs),lower=sum(x<0 for x in diffs),tied=sum(x==0 for x in diffs),higher=sum(x>0 for x in diffs),mean_aging_minus_RR=q(sum(diffs)/len(diffs))if diffs else None)
 return result

def main(output=None):
 start=time.perf_counter();out=Path(output)if output else P/'results';out.mkdir(parents=True,exist_ok=True);seal=json.loads((P/'inputs/seal.json').read_text());assert sha(P/'PROTOCOL.md')==seal['protocol_sha256']and sha(P/'inputs/cohort.json')==seal['cohort_sha256'];cohort=json.loads((P/'inputs/cohort.json').read_text());rows=[]
 for c in cohort:validate(c);rows.append(dict(id=c['id'],methods={m:simulate(c,m)for m in METHODS}))
 summary=aggregate(rows);summary['strata']={field:{str(value):aggregate([r for c,r in zip(cohort,rows)if c[field]==value])for value in values}for field,values in [('waits',[[2],[2,4],[2,4,8],[3],[3,6],[3,6,12]]),('slice',[1,2,4,8,16]),('initial',['cold','ready']),('tie',['low','high']),('primary_multiplier',[1,2])]};summary['source_primary_starved_with_s_above_max_wait']=sum(r['methods']['source-fallback']['primary_starved']is True and c['slice']>max(c['waits'])for c,r in zip(cohort,rows));summary['saved_transitions']=sum(len(m['trace'])for r in rows for m in r['methods'].values());f=out/'study.json';f.write_text(json.dumps(rows,separators=(',',':'))+'\n');summary['study_sha256']=sha(f);(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(out/'execution.json').write_text(json.dumps(dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=sys.version,platform=platform.platform(),seconds=time.perf_counter()-start,command='python research/study.py'+(' --output <isolated-directory>'if output else ''),external_code_data_kernel_or_model_executed=False),indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items()if k!='strata'},indent=2))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output');main(parser.parse_args().output)
