"""Paired convergence check; no changes to the repository implementation.

Source snapshot: Sichan 870e2c1242156668b1eebe21ddfeaafb2dd1bc2e.
Reuses previously evaluated seeds: this is a targeted follow-up, not fresh evaluation.
10 s safety timeout; reports 200 ms exceedance without claiming a hard deadline.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'source'))
from dataclasses import replace, asdict
from collections import defaultdict
from statistics import mean, median
from time import perf_counter
import json, random, platform, hashlib
from picking.graph import build_warehouse
from picking.distances import Task, prepare_distances, check_deadline
from picking.algorithms import solve, improve_route, Limits, _subset_dp
from picking.runner import run_request
from experiments.workloads import generate

EPS = 1e-9
LIMITS = Limits()
METHODS = ('twice', 'original_proposed', 'converged', 'converged_segment')

def validate(table, order):
    d = table.route_distance(order)
    path = table.reconstruct(order)
    table.validate_path(order, path, d)
    return d, path

def certificate(table, order, brute=False):
    """Enumerate every single-location relocation at the FINAL route."""
    order = list(order)
    original = table.route_distance(order)
    best_gain = 0.0
    for i, p in enumerate(order):
        rest = order[:i] + order[i+1:]
        before = table.task.start if i == 0 else order[i-1]
        after = table.task.conveyor if i+1 == len(order) else order[i+1]
        removal = table.d(before,p)+table.d(p,after)-table.d(before,after)
        for j in range(len(rest)+1):
            if brute:
                gain = original-table.route_distance(rest[:j]+[p]+rest[j:])
            else:
                left = table.task.start if j==0 else rest[j-1]
                right = table.task.conveyor if j==len(rest) else rest[j]
                gain = removal-table.d(left,p)-table.d(p,right)+table.d(left,right)
            best_gain = max(best_gain, gain)
    return best_gain

def converge(table, initial, deadline):
    passes, moves, distances = 0, 0, [initial.distance]
    route = initial
    while passes < 1000:
        check_deadline(deadline)
        candidate = improve_route(table, route, 'nn+2opt+reinsert', LIMITS, deadline)
        assert candidate.status == 'completed', candidate
        passes += 1
        moves += candidate.details['accepted_moves']
        assert candidate.distance <= route.distance + EPS
        distances.append(candidate.distance)
        if candidate.distance >= route.distance - EPS:
            assert candidate.details['accepted_moves'] == 0
            return candidate, passes, moves, distances
        route = candidate
    raise RuntimeError('Convergence safety cap hit; not a convergence result')

def segment_only(table, initial, deadline):
    """Same window/stride/tie rules as the snapshot, with NO preceding relocation."""
    order = list(initial.order)
    distance, accepted = initial.distance, 0
    starts = sorted(set(range(0,max(1,len(order)-5),3)) | {max(0,len(order)-6)})
    for start in starts:
        check_deadline(deadline)
        end = min(start+6,len(order))
        left = table.task.start if start==0 else order[start-1]
        right = table.task.conveyor if end==len(order) else order[end]
        local = replace(table,task=replace(table.task,start=left,conveyor=right,required=tuple(order[start:end])))
        exact = _subset_dp(local,LIMITS,deadline)
        assert exact.status == 'completed' and exact.order is not None
        candidate = order[:start]+list(exact.order)+order[end:]
        d = table.route_distance(candidate)
        if d < distance-EPS:
            order, distance, accepted = candidate,d,accepted+1
    return replace(initial,order=tuple(order),distance=distance),accepted

def custom_run(graph, task, use_segment):
    started = perf_counter(); deadline = started+10
    table = prepare_distances(graph,Task.create(graph,task['start'],task['required']),deadline)
    fallback = solve(table,'nn',deadline=deadline)
    initial = solve(table,'nn+2opt',deadline=deadline)
    assert fallback.status == initial.status == 'completed'
    converged, passes, moves, distances = converge(table,initial,deadline)
    conv_end = perf_counter()
    result, accepted = segment_only(table,converged,deadline) if use_segment else (converged,0)
    segment_end = perf_counter()
    distance,path = validate(table,result.order)
    elapsed = perf_counter()-started
    # Certification is OUTSIDE the measured algorithm pipeline.
    possible = certificate(table,converged.order)
    assert possible <= EPS, possible
    assert abs(distance-result.distance)<EPS
    return dict(distance=distance,order=result.order,path=path,total_ms=elapsed*1000,
        over_200ms=elapsed>.2,passes=passes,accepted_relocations=moves,
        converged_distance=converged.distance,segment_saving=converged.distance-distance,
        segment_moves=accepted,segment_ms=(segment_end-conv_end)*1000,
        remaining_relocation_gain=possible,pass_distances=distances)

def microchecks(graph):
    for task in generate(graph,[3,5,7],range(9000,9003),paired=False):
        table=prepare_distances(graph,Task.create(graph,task['start'],task['required']))
        init=solve(table,'nn+2opt')
        conv,*_=converge(table,init,perf_counter()+10)
        assert certificate(table,conv.order,brute=True)<=EPS
        # Cross-check our isolated segment pass against the production combined method.
        one=improve_route(table,init,'nn+2opt+reinsert',LIMITS,None)
        ours,_=segment_only(table,one,None)
        production=improve_route(table,init,'nn+2opt+reinsert+segment-dp',LIMITS,None)
        assert ours.order==production.order
        validate(table,ours.order)
    print('MICROCHECKS PASSED: 81 tasks, brute-force relocation certificate + segment equivalence',flush=True)

def summary(rows):
    stats={}
    for method in METHODS:
        rr=[r[method] for r in rows]
        times=sorted(r['total_ms'] for r in rr)
        stats[method]=dict(attempts=len(rr),mean_distance_m=mean(r['distance'] for r in rr),
            median_total_ms=median(times),p95_total_ms=times[int(.95*len(times))],max_total_ms=max(times),
            over_200ms=sum(r['over_200ms'] for r in rr))
    gains=[r['converged']['distance']-r['converged_segment']['distance'] for r in rows]
    group=defaultdict(list)
    for r,g in zip(rows,gains):group[r['task']['group']].append(g)
    values=[mean(v) for v in group.values()];rng=random.Random(428)
    boot=sorted(mean(rng.choices(values,k=len(values))) for _ in range(10000))
    stats['segment_after_convergence']=dict(improved=sum(g>EPS for g in gains),equal=sum(abs(g)<=EPS for g in gains),
        worse=sum(g < -EPS for g in gains),mean_saving_m=mean(gains),
        ci95_seed_bootstrap_m=[boot[250],boot[9749]],
        by_size={str(n):dict(tasks=sum(r['task']['n']==n for r in rows),
          improved=sum(g>EPS for r,g in zip(rows,gains) if r['task']['n']==n),
          mean_saving_m=mean(g for r,g in zip(rows,gains) if r['task']['n']==n)) for n in [15,20,50]})
    pp=[r['converged']['passes'] for r in rows]
    stats['convergence']=dict(min_passes=min(pp),median_passes=median(pp),max_passes=max(pp),
        histogram=dict(sorted((str(p),pp.count(p)) for p in set(pp))),
        passes_include_final_no_change_sweep=True,
        tasks_with_remaining_improvement_after_two_passes=sum(r['twice']['distance']>r['converged']['distance']+EPS for r in rows))
    stats['comparisons']={key:mean(r[a]['distance']-r[b]['distance'] for r in rows)
        for key,a,b in [('twice_minus_converged_m','twice','converged'),
                       ('original_proposed_minus_converged_m','original_proposed','converged'),
                       ('original_proposed_minus_converged_segment_m','original_proposed','converged_segment')]}
    return stats

def main():
    graph=build_warehouse();microchecks(graph)
    tasks=generate(graph,[15,20,50],range(3000,3030),paired=True)
    rng=random.Random(73);rows=[]
    with (ROOT/'records.jsonl').open('x',encoding='utf-8') as f:
        for k,t in enumerate(tasks,1):
            row={'task':dict(id=t['id'],group=t['group'],n=len(t['required']),start=t['start'],required=t['required'])}
            methods=list(METHODS);rng.shuffle(methods)
            for method in methods:
                if method in ('twice','original_proposed'):
                    name='nn+2opt+reinsert-twice' if method=='twice' else 'nn+2opt+reinsert+segment-dp'
                    res=run_request(graph,t['start'],t['required'],name,budget_seconds=10)
                    assert res.status=='completed' and res.path is not None
                    row[method]=dict(distance=res.distance,order=res.order,path=res.path,
                        total_ms=res.timings['total']*1000,over_200ms=res.timings['total']>.2)
                else:row[method]=custom_run(graph,t,method=='converged_segment')
            assert row['converged']['converged_distance']==row['converged_segment']['converged_distance']
            f.write(json.dumps(row)+'\n');f.flush();rows.append(row)
            if k%100==0:print(f'PROGRESS {k}/{len(tasks)}',flush=True)
    result=summary(rows)
    result['environment']=dict(python=platform.python_version(),platform=platform.platform(),
        source_commit='870e2c1242156668b1eebe21ddfeaafb2dd1bc2e',seeds=[3000,3029],
        tasks=len(tasks),methods=4,randomized_order=True,timing_repetitions=1,
        safety_timeout_s=10,reference_budget_s=.2,shared_preprocessing=False,
        convergence_certificate_outside_timing=True,previously_inspected_seeds=True)
    result['source_hashes']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (ROOT/'source').rglob('*.py')}
    (ROOT/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
