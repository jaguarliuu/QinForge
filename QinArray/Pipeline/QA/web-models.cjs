// Compare the actual bundled, offline readers with an independent C++ execution.
// node Pipeline/QA/web-models.cjs [delivery root] [empty output directory]
'use strict'
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const crypto=require('node:crypto'),cp=require('node:child_process')
const bulk=process.env.QIN_BULK||'D:/QinForge'
const root=path.resolve(process.argv[2]||path.join(bulk,'Release/TianShu'))
const out=path.resolve(process.argv[3]||path.join(bulk,'QA','models_'+Date.now()))
fs.mkdirSync(path.dirname(out),{recursive:true})
fs.mkdirSync(out)
const pkg=filename=>path.join(root,filename)
const read=filename=>fs.readFileSync(pkg(filename))
const buffer=b=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
const digest=b=>crypto.createHash('sha256').update(b).digest('hex')
globalThis.window=globalThis
for (const game of ['flag-reader','readings','tape-reader','reel','order-reader']) require(pkg('Showcase/'+game+'.js'))
const tape=globalThis.TSTape, parse=globalThis.TSRead.parse
const measures={cases:[],records:[],tamperedReadings:0,tamperedTapes:0}
const answer=[42,43,42,43,240,0,4,43,204,251,82,66,80,199]
assert.equal(TS_SAMPLES.length,answer.length)
for (const [i,item] of TS_SAMPLES.entries()){
  const original=read(item.path).toString('utf8').replace(/^\uFEFF/,'').replaceAll('\r','')
  assert.equal(item.csv,original)
  const r=parse(original)
  assert.equal(r.word,answer[i])
  assert.equal(r.word^r.expected,r.mask)
  assert.equal(r.gates.flat().length,r.n*8)
  assert.equal(r.path.length,55)
  const fields=original.trimEnd().split('\n')
  for(const [line,col,op] of [[1,14,()=>1777],[1,13,v=>1-v],[1,1,v=>v^1],[2,5,()=>-1],[2+r.n*8,20,()=>50],[3+r.n*8,21,v=>v^1],[fields.length-1,21,v=>v^1]]){
    const edited=fields.slice(),entry=edited[line].split(',')
    entry[col]=String(op(Number(entry[col])))
    edited[line]=entry.join(',')
    assert.throws(()=>parse(edited.join('\n')))
    measures.tamperedReadings++
  }
  measures.records.push({file:item.path,op:r.op,a:r.a,b:r.b,word:r.word,mask:r.mask,baseline:r.expected,events:r.data.length})
}
console.log('PASS',measures.records.length,'height traces,',measures.tamperedReadings,'mutations rejected')
let memory=0,core=0,cohorts=0
const places=new Set()
for(let t=0;t<3000;t++){
  const {addr,bit,node}=tape.resolve(t)
  if(addr<0){assert.equal(tape.core(bit,node),t);core++}
  else {assert.equal(tape.address(addr,bit),t);memory++}
  assert.ok(bit>=0&&bit<8)
  for(let j=0;j<100;j++){
    const [x,y]=tape.position(t,j),p=tape.stamp(t,j)
    assert.equal(600*y+x,p)
    assert.ok(x>=0&&x<600&&y>=0&&y<500)
    assert.ok(tape.role[p]<=5);places.add(p);cohorts++
  }
}
assert.deepEqual([memory,core,cohorts,places.size],[2048,952,300000,300000])
measures.addresses={memory,core,cohorts}
const base=read('Blender/TS_Court.qtf')
const unpacked=require('node:zlib').gunzipSync(Buffer.from(TS_REEL,'base64'))
assert.ok(unpacked.equals(base))
const master=tape.decode(buffer(unpacked))
assert.deepEqual([master.op,master.a,master.b,master.result],[4,13,29,42])
measures.master=digest(base)
for (const idx of [0,4,24,28,32,36,40,44,48,179,180,30003,tape.bytes-4,tape.bytes-1]) {
  const edit=buffer(base)
  new Uint8Array(edit)[idx]^=1
  assert.throws(()=>tape.decode(edit))
  measures.tamperedTapes++
}
assert.throws(()=>tape.decode(new ArrayBuffer(10)))
for(const args of [[9,1,0],[4,-1,0],[16,2.5,2],[4,2,256]])assert.throws(()=>tape.compute(...args))
console.log('PASS master and 300,000 group addresses,',measures.tamperedTapes,'one-bit mutations rejected')
const cases=[[4,'add',(a,b)=>a+b],[6,'sub',(a,b)=>a-b],[8,'and',(a,b)=>a&b],
  [10,'or',(a,b)=>a|b],[12,'xor',(a,b)=>a^b],[14,'nand',(a,b)=>~(a&b)],
  [16,'not',a=>~a],[17,'shl',a=>2*a],[18,'shr',a=>a>>1]]
for(const [op,name,reference] of cases){
  for(const [a,b] of [[0,0],[255,1],[(op*43+1)%256,(op*27+11)%256]]){
    const filename=name+'_'+a+'_'+b+'.qtf'
    const f=path.join(out,filename)
    const summary=cp.execFileSync(pkg('Tools/TianShuCLI.exe'),['blender',f,name,String(a),String(b)],{windowsHide:true,encoding:'utf8'})
    assert.match(summary,/Faults=0/)
    const binary=fs.readFileSync(f)
    const model=tape.compute(op,a,b)
    assert.equal(model.result,reference(a,b)&255)
    assert.equal(model.snapshots.length,132)
    assert.equal(model.rx[60],a)
    if(op<16)assert.equal(model.rx[72],b)
    assert.equal(model.rx[120],model.result)
    assert.ok(binary.equals(Buffer.from(model.buffer)),filename+' mismatch')
    assert.equal(tape.decode(buffer(binary)).result,model.result)
    measures.cases.push({name,a,b,result:model.result,carry:model.carry,bytes:binary.length,sha256:digest(binary)})
  }
  console.log('PASS native and JavaScript',name)
}
for(const [file,word] of [['TS_1_ADDI_0',1],['TS_226_SUBI_173',53]]){
  const b=read('Blender/Tapes/'+file+'.qtf')
  assert.equal(tape.decode(buffer(b)).result,word)
}
const {pattern,count,argumentsFor}=globalThis.TSOrder
const patterns=new Set(),pop=[]
for (let value=0;value<256;value++){
  const grid=pattern(value)
  assert.equal(grid.length,50)
  const first=grid[0].join('')
  patterns.add(first)
  assert.equal(first,first.split('').reverse().join(''))
  let prime=BigInt('0b'+first)
  for (let row=0;row<50;row++) {
    assert.equal(grid[row].join(''),prime.toString(2).padStart(60,'0'))
    prime=((prime<<1n)^(prime>>1n))&((1n<<60n)-1n)
  }
  const word=Array.from({length:8},(_,k)=>grid[0][26-3*k]<<k).reduce((a,b)=>a+b)
  assert.equal(word,value)
  pop.push(count(grid))
}
assert.deepEqual([patterns.size,Math.min(...pop),Math.max(...pop),pop[0],pop[1],pop[53]],[256,616,1522,664,616,1374])
for(const [index,[op]] of cases.entries()){
  const cmd=argumentsFor({op,a:229,b:58},true)
  assert.equal(cmd.join(' '),'-QinPlay -QinRiver -QinEdict -QinOp='+index+' -QinA=229 -QinB='+(op<16?58:0)+' -QinReverse')
}
measures.formation={uniqueSeeds:patterns.size,checkedCells:patterns.size*50*60,population:pop}
console.log('PASS all 256 live order fields and nine renderer argument mappings')
measures.status='PASS'
fs.writeFileSync(path.join(out,'web-models.json'),JSON.stringify(measures,null,2)+'\n',{flag:'wx'})
console.log('PASS',measures.cases.length,'cross-checked tapes',out)

