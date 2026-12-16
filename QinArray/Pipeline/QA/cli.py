"""End-to-end test of the independent console build. Only writes to a new directory."""
import csv,io,re,subprocess,sys,os,random
from pathlib import Path
from datetime import datetime
project=Path(__file__).resolve().parents[2]
bulk=Path(os.environ.get("QIN_BULK","D:/QinForge"))
exe=(Path(sys.argv[1]) if len(sys.argv)>1 else bulk/'Work/Tools/TianShuCLI.exe').resolve(strict=True)
tests=Path(sys.argv[2]) if len(sys.argv)>2 else bulk/'Work/Measurements'
out=tests/('CLI_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+' 旗阵')
out.mkdir(parents=True)
log=[]
def require(condition,message):
    if not condition:raise RuntimeError(message)
def report(s):
    print(s,flush=True)
    log.append(s)
def run(*args,code=0):
    cmd=[str(exe),*map(str,args)]
    proc=subprocess.run(cmd,cwd=out,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=90)
    require(proc.returncode==code,f'{cmd} expected {code}, got {proc.returncode}\n{proc.stdout[-500:]}\n{proc.stderr}')
    return proc.stdout if proc.returncode!=2 else proc.stderr
def table(s):return list(csv.DictReader(io.StringIO(s)))
rand=random.Random(3019)
pairs=[(0,0),(0,1),(1,0),(1,1),(13,29),(127,1),(0,255),(255,0),(255,1),(255,255),(128,128),(169,101)]
pairs+=[(rand.randrange(256),rand.randrange(256)) for i in range(8)]
ops=['add','sub','and','or','xor','nand','not','shl','shr']
for op in ops:
    for a,b in pairs:
        expected=[a+b,a-b,a&b,a|b,a^b,~(a&b),~a,a<<1,a>>1][ops.index(op)]&255
        c=int({'sub':a>=b,'add':a+b>255,'shl':a>>7,'shr':a&1}.get(op,0))
        sample=run('calc',op,a,b).strip().splitlines()
        require(sample[-1]==f'OUT={expected}  {expected:08b}  C={c}  Z={int(not expected)}  received={expected}  faults=0',sample[-1])
        steps=table('\n'.join(sample[:-1]))
        require(len(steps)==8 and sum(int(t['Y'])<<int(t['bit']) for t in steps)==expected,'bit result')
        for i,t in enumerate(steps):
            left=(a>>i)&1;right=(b>>i)&1
            require((int(t['bit']),int(t['A']),int(t['B']))==(i,left,right),'input bits')
            if op in ('add','sub'):
                right^=int(op=='sub')
                require(int(t['cin'])==(int(steps[i-1]['cout']) if i else int(op=='sub')),'carry pipeline')
                require((int(t['P']),int(t['G']))==(left^right,left&right),'propagate and generate')
                require(2*int(t['cout'])+int(t['Y'])==left+right+int(t['cin']),'full adder')
report(f'PASS {len(pairs)*len(ops)} CLI calculations, every sum bit, status and relay')
programs=project/'Content/Programs'
examples=project/'Manual/Examples'
cases={'user':63,'one':2,'borrow':0,'fibonacci':233,'euclid':12,'sum':55,'drawing':254,'lookup':42,'product':143}
for name,answer in cases.items():
    source=(programs if name=='user' else examples)/(name+'.qin')
    trace=out/(name+' 结果.csv')
    text=run('exec',source,5000,trace)
    lines=table(trace.read_text(encoding='utf8'))
    require('HLT retired=' in text and f'OUT={answer} received={answer} faults=0' in text,name)
    require(lines[-1]['opcode']=='HLT' and int(lines[-1]['received'])==answer and all(int(r['instruction'])==i+1 for i,r in enumerate(lines)),'instruction log')
    words=[int(r['out']) for r in lines if r['opcode']=='OUT']
    if name=='drawing':require(len(words)==32 and len(lines)==259,'drawing')
    if name=='user':require(words==list(range(7,64,7)),'product program')
    if name=='borrow':require(words==[255,0],'carry')
    if name=='fibonacci':require(words==[1,1,2,3,5,8,13,21,34,55,89,144,233],'Fibonacci')
    before=trace.read_bytes()
    require('already exists' in run('exec',source,5000,trace,code=2) and before==trace.read_bytes(),'overwrite')
    report(f'PASS {name}.qin  instructions {len(lines)}  packets {len(words)}  result {words[-1]}')
require('BUDGET retired=137' in run('exec',examples/'rotate.qin',137,code=3),'loop bound')
for i,(src,ret,expected) in enumerate([('A: HLT\na: HLT',2,'duplicate label'),('LDA xxx',2,'unknown label'),('TABLE 3 1\nTABLE 3 2\nHLT',2,'duplicate TABLE'),('LDI 256',2,'invalid byte'),('ORG 255\nHLT',2,'exceeds RAM'),('JMP 6\nORG 6\nBYTE 255',4,'FAULT'),('LDI 0B00101010\nOUT\nHLT',0,'received=42')]):
    file=out/f'异常 {i}.qin'
    file.write_text('; 文本\n'+src,encoding='utf-8-sig')
    require(expected in run('exec',file,code=ret),expected)
for cmd in [('calc','add','-1',0),('calc','mul',1,1),('sky',0),('sky',4),('sky',3,'false'),('exec',examples/'one.qin',0),('exec',out/'absent.qin'),('calc','xor',0,256)]:
    run(*cmd,code=2)
report('PASS budget, UTF-8 BOM and paths, existing files protected, invalid input, assembly errors and CPU fault')
for i,counts in enumerate([(129,28),(62,73),(88,88)],1):
    for flip,n in enumerate(counts):
        text=run('sky',i,*(['flip'] if flip else []))
        data=table(text)
        require(len(data)==n and int(data[-1]['limit'])==flip,f'star {i} flip {flip}')
        require(all(int(t['epoch'])==j+1 and t['received']==t['ax'] for j,t in enumerate(data)),'epoch and payload')
        if not flip:require(all(r['difference']=='0' for r in data),'control')
        if flip and i==1:require(int(data[6]['cx'])==164 and int(data[6]['reference_cx'])==160,'epoch 7')
        (out/f'sky{i}_{flip}.csv').write_text(text,encoding='ascii')
    report(f'PASS sky {i}  base {counts[0]} epochs  changed {counts[1]} epochs')
sys.path.insert(0,str(project/'Pipeline/Art'))
from retape import validate
for op in ops:
    file=out/(op+' 记录.qtf')
    run('blender',file,op,169,101)
    validate(file)
    require('already exists' in run('blender',file,op,169,101,code=2),'tape overwrite')
report('PASS 9 QTF1 reels, all packet rows decoded independently, preexisting outputs rejected')
(tests/'console.txt').write_text('\n'.join(log)+'\n',encoding='utf8')
print(out)
