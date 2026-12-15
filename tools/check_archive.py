"""Read-only checks of submission provenance, archived metrics and local links.

This does not rerun optimization or certify historical wall-clock timings.
"""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import hashlib,json,re

ROOT=Path(__file__).resolve().parents[1]

def read(p):return json.loads(p.read_text(encoding='utf-8'))

def main():
    fresh=read(ROOT/'results/two-stage-fresh/summary.json')
    groups=defaultdict(dict);count=0
    for line in (ROOT/'results/two-stage-fresh/requests.jsonl').open(encoding='utf-8'):
        row=json.loads(line);groups[row['task']['id']][row['algorithm']]=row['result'];count+=1
    assert count==5400 and len(groups)==1350
    for m in ('nn+2opt','nn+2opt+reinsert','nn+2opt+reinsert-twice','nn+2opt+reinsert+segment-dp'):
        assert abs(mean(g[m]['distance'] for g in groups.values())-fresh[m]['mean_distance_m'])<1e-9
        assert all(g[m]['status']=='completed' and not g[m]['budget_exceeded'] for g in groups.values())
    archived=ROOT/'verification/reinsertion-convergence';summary=read(archived/'summary.json')
    rows=[json.loads(line) for line in (archived/'records.jsonl').open(encoding='utf-8')]
    assert len(rows)==1350
    gains=[r['converged']['distance']-r['converged_segment']['distance'] for r in rows]
    assert sum(g>1e-9 for g in gains)==89
    assert abs(mean(gains)-summary['segment_after_convergence']['mean_saving_m'])<1e-9
    assert all(r['twice']['order']==r['converged']['order'] for r in rows)
    assert all(r['converged']['remaining_relocation_gain']<=1e-9 for r in rows)
    for p,h in summary['source_hashes'].items():
        assert hashlib.sha256((archived/Path(p.replace('\\','/'))).read_bytes()).hexdigest()==h,p
    broken=[]
    for path in [ROOT/'README.md',ROOT/'PROJECT_GUIDE.md',*ROOT.glob('docs/*.md'),archived/'README.md']:
        text=path.read_text(encoding='utf-8')
        for url in re.findall(r'\]\(([^)]+)\)',text):
            if re.match(r'^(?:https?://|mailto:|#)',url):continue
            target=url.split('#')[0].split('?')[0]
            if target and not (path.parent/target).exists():broken.append((str(path.relative_to(ROOT)),url))
    assert not broken,broken
    result=dict(fresh_records=count,fresh_tasks=len(groups),followup_tasks=len(rows),
        followup_improved=sum(g>1e-9 for g in gains),mean_saving_m=mean(gains),
        all_two_pass_orders_match=True,frozen_source_hashes_match=True,broken_relative_links=broken)
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
