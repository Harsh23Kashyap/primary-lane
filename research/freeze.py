from pathlib import Path
import datetime,hashlib,itertools,json
P=Path(__file__).resolve().parents[1]
def main():
 assert not(P/'inputs/seal.json').exists(),'Already sealed'
 rows=[]
 for waits,s,initial,tie,mult in itertools.product([[2],[2,4],[2,4,8],[3],[3,6],[3,6,12]],[1,2,4,8,16],['cold','ready'],['low','high'],[1,2]):rows.append(dict(id=len(rows)+1,waits=waits,slice=s,initial=initial,tie=tie,primary_multiplier=mult,budget=65536))
 assert len(rows)==240
 f=P/'inputs/cohort.json';f.write_text(json.dumps(rows,separators=(',',':'))+'\n');seal=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),stage='before_any_cohort_simulation',contexts=240,protocol_sha256=hashlib.sha256((P/'PROTOCOL.md').read_bytes()).hexdigest(),cohort_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),paper_sha256='9a9fcf34ede64be4e1df443b5bde2b8c1f8c1db731c999328a5a9f9f40c43c50',source_implementation='empty official repository; independent discrete-model implementation')
 (P/'inputs/seal.json').write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal,indent=2))
if __name__=='__main__':main()
