"""Summarize a real -QinVerify run. Requires no editor API."""
from pathlib import Path
import sys,csv,json,shutil
root=Path(__file__).resolve().parents[3]
log=Path(sys.argv[1]) if len(sys.argv)>1 else root/'_work'/'FinalQA'/'QA.log'
docs=root/'00_Documentation'/'CH_SOL_001'
out=root/'05_Cinematics'/'CH_SOL_001'
lines=log.read_text(encoding='utf-8-sig',errors='replace').splitlines()
rows=[s.split('QIN_SAMPLE ')[1].split() for s in lines if 'QIN_SAMPLE ' in s]
assert len(rows)==907, len(rows)
samples={int(row[0]):tuple(map(float,row[1:])) for row in rows}
assert list(samples.keys())==list(range(1,908))
inputs={int(row[0]):row[1] for row in (l.split('QIN_INPUT ')[1].split() for l in lines if 'QIN_INPUT ' in l)}
assert list(inputs.values())==['READY','BLACK','IVORY','READY','IVORY','BLACK','IVORY','BLACK']
count=[0,0,0]
for n,(axis,L,R,tip,bit,yaw,paused,demo) in samples.items():
    assert not (L>185 and R>185)
    assert bit in (-1,0,1)
    if bit==0:assert axis== -1 and L>240 and R<140
    if bit==1:assert axis==1 and R>240 and L<140
    if -1<axis<1:assert bit==-1
    if n>1:assert abs(axis-samples[n-1][0])<.074
    count[int(bit)]+=1
# Verify the transition order, direct command, interrupted move, pause and turntable.
expect={48:-1,137:0,255:1,349:1,405:-1,465:1,528:1,640:0,707:0,896:1}
for f,target in expect.items():assert samples[f][4]==target,(f,target,samples[f])
assert all(samples[f][1]<140 for f in range(421,531))
assert max(samples[f][3] for f in range(208,330))-min(samples[f][3] for f in range(208,330))>5
assert len(set(samples[f][:5] for f in range(665,690)))==1
assert samples[688][6]==1 and samples[701][6]==0
assert samples[640][5]>176 and abs(samples[659][5])<.1 and samples[732][5]>15
assert samples[800][7]==1
tagged={'black':0,'ivory':1}
result={'samples':len(rows),'test_fps':30,'inputs':inputs,'frames_by_valid_output':{'0':count[0],'1':count[1],'invalid_or_ready':count[-1]},
        'display_latency_frames':{},'checks':['no simultaneous raised poles','no bit during arm travel','finished poses match input','ready to ivory without first raising black','motion in hold','interrupt and reverse twice','pause and resume','turn, home and spin','return to demo']}
for n,label in [(60,'black'),(150,'ivory'),(420,'ivory'),(572,'black')]:
    result['display_latency_frames'][str(n)]=next(f-n for f in range(n+1,n+100) if samples[f][4]==tagged[label])
print(result)
with (docs/'ue_play.csv').open('w',newline='') as fp:
    w=csv.writer(fp);w.writerow(['sample','axis','black_z_cm','ivory_z_cm','ivory_fly_z_cm','read_or_minus_1','yaw_deg','paused','auto']);w.writerows(rows)
(docs/'ue_play.json').write_text(json.dumps(result,indent=2),encoding='utf8')
for i,key in enumerate(['Black','Ivory','Detail','Ready','High','Back','HUD_Black','HUD_Ivory']):
    p=log.parent/'Saved'/('Qin_'+str(i)+'.png')
    assert p.stat().st_size>50000
    shutil.copyfile(p,out/('UE_'+key+'.png'))
