"""Clean bounded replays, independent validation and original preservation."""
from pathlib import Path
import hashlib,json,platform,subprocess,sys,tempfile
P=Path(__file__).resolve().parents[1]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
 names=['study.json','summary.json'];before={n:sha(P/'results'/n)for n in names}
 with tempfile.TemporaryDirectory()as tmp:
  a,b=Path(tmp)/'a',Path(tmp)/'b'
  for out in [a,b]:subprocess.run([sys.executable,str(P/'research/study.py'),'--output',str(out)],check=True,stdout=subprocess.DEVNULL)
  assert all((a/n).read_bytes()==(b/n).read_bytes()for n in names)
  assert all((a/n).read_bytes()==(P/'results'/n).read_bytes()for n in names)
  subprocess.run([sys.executable,str(P/'research/check.py'),'--results',str(a),'--report',str(P/'analysis/fresh-independent-validation.json')],check=True,stdout=subprocess.DEVNULL)
 assert before=={n:sha(P/'results'/n)for n in names}
 r=dict(passed=True,python=sys.version,platform=platform.platform(),two_same_environment_replays_byte_identical=True,all_scientific_files_match_preserved_originals=True,originals_preserved=True,fresh_outputs_independently_checked=True,scope='Standard-library exact integer and fraction queue cycles; no kernel/model/upstream code execution')
 (P/'analysis/fresh-environment.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
