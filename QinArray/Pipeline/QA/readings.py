"""Audit Tianshu CSV experiments without Unreal or external Python packages.
Rebuild every byte solely from the measured positions and gate topology, then
compare the fifty row votes, receiver, dial, display and unperturbed control.
Usage: python readings.py path/to/records/  OR  python readings.py file.csv ...
"""
from pathlib import Path
import csv, sys

def require(condition,reason):
    if not condition:raise ValueError(reason)

def check(data):
    keys='operation A B white flipped frame ms event bit station gate x z y xL_mm xR_mm zL_mm zR_mm yL_mm yR_mm row value'.split()
    require(63<=len(data)<=95 and all(list(r)==keys for r in data),'unexpected columns or length')
    header=[data[0][k] for k in keys[:5]]
    op=header[0];a,b,white,flipped=map(int,header[1:])
    require(white in (0,1) and 0<=min(a,b,flipped) and max(a,b,flipped)<256,'parameter range')
    truth={'XOR':lambda x,z:x^z,'AND':lambda x,z:x&z,'OR':lambda x,z:x|z,
           'NAND':lambda x,z:1-(x&z),'NOT':lambda x,z:1-x}
    expected={'ADDI':a+b,'SUBI':a-b,'XORI':a^b,'ORI':a|b,'ANDI':a&b,
              'NANDI':~(a&b),'NOT':~a,'SHL':a<<1,'SHR':a>>1}[op]&255
    nested=op in ('ADDI','SUBI')
    n=5 if nested else 2 if op in ('SHL','SHR') else 1
    require(len(data)==n*8+55,'incomplete or redundant record')
    def read(row,slot):
        l,r=int(row[slot+'L_mm']),int(row[slot+'R_mm'])
        # The CSV rounds to the nearest mm. The engine compares cm before rounding.
        if l>=2400 and 0<=r<=1400:return 1-white
        if r>=2400 and 0<=l<=1400:return white
        raise ValueError(f'no steady arm at frame {row["frame"]} station {row["station"]} pin {slot}')
    lasttime=lastframe=-1
    for e in data:
        require([e[k] for k in keys[:5]]==header,'inconsistent run')
        require(int(e['ms'])>=lasttime and int(e['frame'])>=lastframe,'time order')
        lastframe=int(e['frame']);lasttime=int(e['ms'])
    carry=int(op=='SUBI')
    word=0
    for i in range(8):
        stations=data[n*i:n*(i+1)]
        require(all(r['event']=='gate' and int(r['bit'])==i for r in stations),'bit order')
        require(sorted(int(e['station']) for e in stations)==list(range(n)),'invalid station')
        order=[int(e['station'])//2 for e in stations]
        require(order==sorted(order),'a gate preceded its inputs')
        results={}
        for e in stations:
            g=int(e['station'])
            x=read(e,'x');z=read(e,'z') if e['gate']!='NOT' else -1;y=read(e,'y')
            require((x,z,y)==tuple(int(e[k]) for k in ('x','z','y')),'height disagrees with reported flag')
            left=(a>>i)&1;right=((b>>i)&1)^int(op=='SUBI')
            if nested:
                if g in [0,1]:query=('XOR' if not g else 'AND',left,right)
                elif g in [2,3]:query=('XOR' if g==2 else 'AND',results[0],carry)
                else:query=('OR',results[1],results[3])
            elif n==2:
                position=(i-1 if op=='SHL' else i+1) if g==0 else (7 if op=='SHL' else 0)
                query=('XOR',(a>>position)&1 if 0<=position<=7 else 0,0)
            else:query=(op.rstrip('I'),left,-1 if op=='NOT' else right)
            require(query==(e['gate'],x,z),f'wrong pin at bit {i}, station {g}')
            disturbed=((flipped>>i)&1) if g==(2 if nested else 0) else 0
            require(truth[e['gate']](x,z)^disturbed==y,'gate truth disagreement')
            results[g]=y
        word|=results[2 if nested else 0]<<i
        if nested:carry=results[4]
    require(word==(expected^flipped),'checksum')
    order=['out']+['row']*50+['north','dial','display','reference']
    for index,(e,category) in enumerate(zip(data[8*n:],order)):
        require(e['event']==category,'incomplete path')
        require(int(e['row'])==(index if category=='row' else -1),'missing or bad row')
        require(int(e['value'])==(expected if category=='reference' else word),f'bad {category} value')
    return f'{a} {op} {b}, {n*8} outputs, mask {flipped:02X}, baseline {expected}, measured {word}, 50 rows + 3 witnesses OK'

def audit(file):
    require(file.stat().st_size<262144,'record too large')
    with file.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    print(file.name,check(rows))
    # Verify the verifier. Four damaged copies are tested in memory only.
    for index,field,value in ((0,'yL_mm','-1'),(0,'station','9'),(-7,'value','-1'),(-2,'value','-1')):
        modified=rows.copy()
        modified[index]=dict(modified[index],**{field:value})
        try:check(modified)
        except ValueError:continue
        raise ValueError(f'failed to detect corrupt {field}')
if __name__=='__main__':
    files=[]
    for arg in sys.argv[1:]:
        path=Path(arg)
        files.extend(sorted(path.glob('*.csv')) if path.is_dir() else [path])
    if not files:raise SystemExit('python readings.py file.csv or a directory containing saved measurements')
    for path in files:audit(path)
    print(f'PASS {len(files)} runs / {len(files)*4} deliberate changes rejected')

