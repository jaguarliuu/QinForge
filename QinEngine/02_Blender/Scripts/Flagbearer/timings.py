"""Process wall-clock frame measurements from -QinPerf. Python standard library."""
from pathlib import Path
from collections import defaultdict
import math,statistics,json,csv,sys,re,shutil
root=Path(__file__).resolve().parents[3]
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'_work'/'Bench'
docs=root/'00_Documentation'/'CH_SOL_001'
with (folder/'Saved'/'FrameTimes.csv').open(encoding='utf-8-sig',newline='') as f:
    data=list(csv.DictReader(f))
log=(folder/'Run.log').read_text(encoding='utf-8-sig',errors='ignore')
settings=next(s.split('QIN_PERF ')[-1] for s in log.splitlines() if 'QIN_PERF view' in s)
overrides={}
for key in ('r.VSync','t.MaxFPS','r.ScreenPercentage','r.DynamicRes.OperationMode'):
    values=re.findall(re.escape(key)+r' = "([^"]+)"',log)
    if values:overrides[key]=values[-1]
assert set(overrides)=={'r.VSync','t.MaxFPS','r.ScreenPercentage','r.DynamicRes.OperationMode'}
print(settings,overrides)
conditions=(folder/'condition.txt').read_text(encoding='utf-8-sig').strip()
hardware=next(s.split('Found D3D12 adapter 0: ')[-1].split(' (VendorId:')[0] for s in log.splitlines() if 'Found D3D12 adapter 0: ' in s)
def stats(samples):
    a=sorted(samples)
    def p(q):return round(a[math.ceil(q*len(a))-1],3)
    return dict(frames=len(a),mean_ms=round(statistics.mean(a),3),p50_ms=p(.5),p95_ms=p(.95),p99_ms=p(.99),mean_fps=round(1000/statistics.mean(a),1),over_33ms=sum(x>1000/30 for x in a))
parts=defaultdict(list);group=defaultdict(list)
for row in data:
    t=float(row['wall_ms']);assert 0<t<1000
    parts[int(row['pass'])].append(t)
    group['visible' if row['visible']=='1' else 'hidden'].append(t)
assert len(parts)==6 and min(len(v) for v in parts.values())>100
summary=dict(gpu=hardware,condition=conditions,first_tick_before_commands=settings,sampling_overrides=overrides,version='UE 5.9 Win64 Development',
             protocol='Offscreen game. 4 s pre-roll, 6 x (1 s transition + 8 s timed). Hidden keeps the same actor. Wall time, not GPU timestamps.',
             totals={k:stats(v) for k,v in group.items()},segments={k:stats(v) for k,v in parts.items()})
print(summary)
(docs/'bench.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
shutil.copyfile(folder/'Saved'/'FrameTimes.csv',docs/'bench.csv')

