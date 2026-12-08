"""Source table replay, algebraic queue fixtures and coherent corruptions."""
from pathlib import Path
from fractions import Fraction as F
import copy,hashlib,json,shutil,subprocess,sys,tempfile,time
from study import decision,simulate,statekey,validate
P=Path(__file__).resolve().parents[1]
def main():
 start=time.perf_counter();cohort=json.loads((P/'inputs/cohort.json').read_text());base=cohort[0];hands=[]
 c=copy.deepcopy(base);c.update(waits=[2,4,8],slice=1,initial='ready',tie='low');ages=[8]*4;order=[]
 for _ in range(12):
  pick,_,_=decision(c,'source-fallback',ages,1);order.append(pick);ages=[(0 if i==pick-1 else x)+1 for i,x in enumerate(ages)]
 assert order==[2,3,4,2,1,2,3,2,1,2,3,4];hands.append('published Table3 twelve dispatches')
 c=copy.deepcopy(base);c.update(waits=[2],slice=4,initial='ready');r=simulate(c,'source-fallback');assert r['primary_starved']and r['cycle_order']==[2];hands.append('one always-eligible non-primary excludes primary')
 c.update(waits=[2,4],slice=16);r=simulate(c,'capped-round-robin');assert r['cycle_length']==3 and sorted(r['cycle_order'])==[1,2,3]and r['max_primary_gap']==48;hands.append('all-eligible round-robin and wrap gap')
 r=simulate(c,'primary-aging');assert not r['primary_starved']and not r['unserved_queues'];hands.append('aging primary recurrence in all-eligible fixture')
 c=copy.deepcopy(base);assert decision(c,'source-fallback',[0,0],1)[0]==1;hands.append('cold gated primary fallback')
 c.update(waits=[2,4]);c['tie']='low';assert decision(c,'source-fallback',[0,2,4],1)[0]==2;c['tie']='high';assert decision(c,'source-fallback',[0,2,4],1)[0]==3;hands.append('exact rational hungry tie')
 assert statekey('source-fallback',[0,2,4],1)==statekey('source-fallback',[999,2,4],1);assert statekey('primary-aging',[0,2,4],1)!=statekey('primary-aging',[999,2,4],1);hands.append('decision-relevant state projection')
 invalid=[]
 for field,value in [('id',0),('id',True),('waits',[True]),('waits',[4,2]),('waits',[1]),('slice',0),('slice',True),('slice',2.0),('initial','warm'),('tie','random'),('primary_multiplier',False),('primary_multiplier',3),('budget',True),('budget',65535)]:
  c=copy.deepcopy(base);c[field]=value
  try:validate(c)
  except (AssertionError,TypeError,ValueError):invalid.append(dict(field=field,value=value));continue
  raise AssertionError(('accepted invalid',field,value))
 names=['study.json','summary.json'];before={n:hashlib.sha256((P/'results'/n).read_bytes()).hexdigest()for n in names};mutations=[]
 for name in ['dispatch','age','eligibility','score','cycle','share','gap','aggregate']:
  with tempfile.TemporaryDirectory()as tmp:
   out=Path(tmp)
   for f in names:shutil.copy2(P/'results'/f,out/f)
   rows=json.loads((out/'study.json').read_text());summary=json.loads((out/'summary.json').read_text());run=rows[0]['methods']['primary-aging']
   if name=='dispatch':run['trace'][0]['chosen']=2
   elif name=='age':run['trace'][0]['after'][0]+=1
   elif name=='eligibility':run['trace'][0]['eligible']=[2]
   elif name=='score':
    t=next(t for row in rows for m in row['methods'].values()for t in m['trace']if t['scores']);t['scores'][0]['score'][0]+=1
   elif name=='cycle':run['cycle_length']+=1
   elif name=='share':run['cycle_shares'][0][0]+=1
   elif name=='gap':run['max_primary_gap']+=1
   else:summary['methods']['source-fallback']['primary_starved']+=1
   f=out/'study.json';f.write_text(json.dumps(rows,separators=(',',':'))+'\n');summary['study_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');r=subprocess.run([sys.executable,str(P/'research/check.py'),'--results',str(out),'--report',str(out/'report.json')],capture_output=True,text=True);assert r.returncode!=0 and 'AssertionError'in r.stderr,(name,r.stderr);mutations.append(name)
 assert before=={n:hashlib.sha256((P/'results'/n).read_bytes()).hexdigest()for n in names}
 result=dict(passed=True,analytic_groups=hands,table3_choices=order,invalid_contexts=invalid,coherent_mutations_rejected=mutations,mutated_study_hashes_refreshed=True,originals_preserved=True,seconds=time.perf_counter()-start);(P/'analysis').mkdir(exist_ok=True);(P/'analysis/controls.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
