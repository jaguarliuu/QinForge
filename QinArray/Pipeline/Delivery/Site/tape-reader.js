/* Independent QTF1 implementation. The 300,000 cohorts use one byte per
   unanimous group. It has no single-person fault injection. All gate outputs,
   data bits and carrier channels are read back from their cohort votes. */
'use strict'
globalThis.TSTape=(function(){
  const count=300000,words=7,bytes=180+4*count*words
  const digit=(n,k)=>k<0||k>7?0:(n>>k)&1
  const core=(bit,node)=>(16+Math.floor(node/7))*60+2+7*(7-bit)+node%7
  function address(a,b){
    const id=a*8+7-b
    return id<960?id:id>=1028?id+952:(16+((id-960)>>2))*60+id%4+(id%4<2?0:56)
  }
  function resolve(t){
    const x=t%60,y=Math.floor(t/60)
    if(x>=2&&x<58&&y>=16&&y<33)return {addr:-1,bit:7-Math.floor((x-2)/7),node:(y-16)*7+(x-2)%7}
    const id=y<16?t:y>=33?t-952:960+4*(y-16)+(x<2?x:x-56)
    return {addr:id>>3,bit:7-id%8,node:-1}
  }
  const bus=['程序计数器','操作码','操作数','读存储','累加器','来源','引脚','引脚','引脚','结果总线','写回锁存','输出端口','状态标志','灰码时钟','地址总线','写存储','回显']
  const nodes=['输入 A','输入 B','输入进位','补码选择','异或 P','与门 G','与门 H','和位 S','输出进位 C','或门','与门','异或门','与非门','非门','移位','选择器','进位锁存','结果位','分相','同步','选位']
  function nodeName(node){return node>=42&&node<=62?nodes[node-42]:bus[Math.floor(node/7)]+' '+(node%7+1)+'/7'}
  const stamp=(t,i)=>(Math.floor(t/60)*10+Math.floor(i/10))*600+(t%60)*10+i%10
  const position=(t,i)=>[t%60*10+i%10,Math.floor(t/60)*10+Math.floor(i/10)]
  const lane=x=>7-((x+6)%8),desk=(x,y)=>x>=26&&x<34&&y>=5&&y<=7
  const blocks=Array.from({length:18000},()=>[])
  const role=new Uint8Array(count)
  for(let t=0;t<3000;t++){
    const x=t%60,y=Math.floor(t/60),u=Math.min(x,59-x),v=Math.min(y,49-y)
    for(let j=0;j<100;j++){
      const p=stamp(t,j)
      let a=j%10,b=Math.floor(j/10),pin=4
      if((x>=30)!==!!(u&1))a=9-a
      if((y>=25)!==!!(v&1))b=9-b
      if((Math.floor(u/2)+Math.floor(v/2)*3)%5===0)[a,b]=[b,a]
      const bend=((u>>1)+(v>>1))%2?3:6,lo=((u>>1)+v*2)%2?3:2
      if(b===(a<bend?lo:7)||(a===bend&&b>=lo&&b<=7))pin=2
      else if((a<2&&b===6)||((a===1||a===2)&&b===5))pin=0
      else if((a>=7&&b===4)||((a===7||a===8)&&b===3))pin=1
      else if((b===0&&a>=3)||(a===3&&b===1))pin=3
      if([299,300].includes(p%600)||[249,250].includes(Math.floor(p/600)))pin=5
      role[p]=pin;blocks[6*t+pin].push(p)
    }
  }
  const opcodes={4:'ADDI',6:'SUBI',8:'ANDI',10:'ORI',12:'XORI',14:'NANDI',16:'NOT',17:'SHL',18:'SHR'}
  function require(c,reason){if(!c)throw new Error(reason)}
  const supported=(op,a,b)=>Object.hasOwn(opcodes,op)&&[op,a,b].every(n=>Number.isInteger(n)&&n>=0&&n<=255)
  function vote(field,tile,pin){
    const locations=blocks[6*tile+pin]
    let ones=0
    for(let k=0;k<locations.length;k++)ones+=field[locations[k]]
    return Number(2*ones>locations.length)
  }
  function receive(field,row){
    const ballots=new Int16Array(8)
    for(let col=0;col<60;col++)if(!desk(col,row))
      ballots[lane(col)]+=vote(field,row*60+col,4)?1:-1
    let value=0
    for(let k=0;k<8;k++)if(ballots[k]>0)value|=1<<k
    return value
  }
  function compute(op,a,b){
    require(supported(op,a,b),'输入须为 0 到 255 的整数')
    const tape=new Uint32Array(bytes/4)
    const rx=new Uint8Array(tape.buffer,48,132)
    const packed=new Uint32Array(tape.buffer,180,count*7)
    const field=new Uint8Array(count)
    const snapshots=[],stages=new Int16Array(50)
    const traffic=[]
    let partial=0,ticks=0,carry=Number(op===6),last=0,delivered=0
    stages.fill(-1)
    function put(t,w,b){
      const loc=blocks[6*t+w]
      for(let j=0;j<loc.length;j++)field[loc[j]]=b
    }
    function wire(t,x,z,y,s){
      put(t,0,x);put(t,1,z);put(t,2,y);put(t,3,s)
    }
    function gate(k,node,x,z,y){
      const tile=core(k,node)
      wire(tile,x,z,y,ticks&1)
      return vote(field,tile,2)
    }
    function route(start,value){
      let out=0
      for(let k=0;k<8;k++){
        let level=digit(value,k)
        for(let s=0;s<7;s++)level=gate(k,start+s,level,1,level)
        out|=level<<k
      }
      return out
    }
    function readWord(addr){
      let out=0
      for(let k=0;k<8;k++)out|=vote(field,address(addr,k),2)<<k
      return out
    }
    const image=new Uint8Array(256)
    image[0]=op;image[1]=b;image[240]=a;image[241]=b
    for(let t=0;t<3000;t++){
      const {addr,bit}=resolve(t)
      const z=addr<0?0:digit(image[addr],bit)
      if(addr===241)wire(t,digit(addr,bit),z,z,0)
      else wire(t,1,1,z,1)
      put(t,4,1)
    }
    route(84,2)
    const left=route(28,readWord(240)),code=route(7,readWord(0))
    route(98,241)
    const right=route(35,route(21,readWord(241)))
    route(14,right)
    const sub=Number(code===6),unary=code>=16
    function pulse(i){
      ticks++
      route(91,ticks^(ticks>>1))
      for(let k=0;k<8;k++){
        const sel=Number(k===i),sync=(ticks+k)&1
        gate(k,60,sync,sel,sync^sel)
        gate(k,61,sel,sync,sync)
        gate(k,62,sel,sync,sel)
      }
      route(112,partial)
      if(i===8){
        partial=route(28,route(63,partial))
        route(0,0);route(84,carry+2*Number(partial===0))
        partial=route(77,route(70,partial))
        return
      }
      const x=gate(i,42,digit(left,i),1,digit(left,i))
      const z=gate(i,43,digit(right,i),1,digit(right,i))
      const input=gate(i,44,carry,1,carry)
      const effective=gate(i,45,z,sub,z^sub)
      const p=gate(i,46,x,effective,x^effective)
      const g=gate(i,47,x,effective,x&effective)
      const h=gate(i,48,p,input,p&input)
      const s=gate(i,49,p,input,p^input)
      const c=gate(i,50,g,h,g|h)
      const or=gate(i,51,x,z,x|z),and=gate(i,52,x,z,x&z),xor=gate(i,53,x,z,x^z)
      const nand=gate(i,54,x,z,1-and),not=gate(i,55,x,1,1-x)
      const adj=digit(left,code===18?i+1:i-1)
      const shift=gate(i,56,x,adj,adj)
      const choice=({4:s,6:s,8:and,10:or,12:xor,14:nand,16:not,17:shift,18:shift})[code]
      const y=gate(i,57,s,choice,choice)
      carry=gate(i,58,input,c,code<=6?c:code===17?digit(left,7):code===18?digit(left,0):0)
      partial|=gate(i,59,x,z,y)<<i
    }
    const lay=(row,payload)=>{
      for(let x=0;x<60;x++)if(!desk(x,row))put(row*60+x,4,digit(payload,lane(x)))
    }
    for(let t=0;t<132;t++){
      if(t>=30&&t<=70&&t%5===0)pulse((t-30)/5)
      const numbers=[left,unary?0:right,partial]
      if(t>=25&&t<=79)for(let j=0;j<3;j++)for(let k=0;k<8;k++)put((7-j)*60+33-k,4,t===79?1:digit(numbers[j],k))
      const fresh=t===10?left:t===22&&!unary?right:t===70?partial:-1
      if(stages[49]>=0){
        last=receive(field,49)
        require(last===stages[49],'末排不一致')
        delivered++
      }
      for(let r=49;r>0;r--){
        if(stages[r-1]>=0)lay(r,receive(field,r-1))
        else if(stages[r]>=0)lay(r,255)
        stages[r]=stages[r-1]
      }
      if(fresh>=0){lay(0,fresh);traffic.push({value:fresh,start:t,name:t===10?'A':t===22?'B':'Y'})}
      else if(stages[0]>=0)lay(0,255)
      stages[0]=fresh
      const offset=Math.floor(t/20)*count,shift=t%20
      let high=0
      for(let j=0;j<count;j++){const x=field[j];high+=x;packed[offset+j]|=x<<shift}
      rx[t]=last
      snapshots.push({partial,carry,last,ticks,high,delivered})
    }
    require(last===partial&&delivered===(unary?2:3),'未收到完整数据')
    tape.set([0x31465451,600,500,132,20,7,op,a,b,last,carry,Number(last===0)])
    const value=(k,p)=>(packed[Math.floor(k/20)*count+p]>>>(k%20))&1
    return {op,a,b,result:last,carry,snapshots,traffic,value,buffer:tape.buffer,rx,packed}
  }
  function decode(bytesIn){
    require(bytesIn instanceof ArrayBuffer&&bytesIn.byteLength===bytes,'QTF1 文件应为 8,400,180 字节')
    const header=new Uint32Array(bytesIn,0,12)
    require([0x31465451,600,500,132,20,7].every((x,i)=>x===header[i]),'不是 600 × 500 的 QTF1 轨迹')
    const check=compute(header[6],header[7],header[8])
    const mine=new Uint32Array(check.buffer),other=new Uint32Array(bytesIn)
    for(let i=0;i<mine.length;i++){
      if(mine[i]!==other[i]){
        if(i<12)throw new Error('寄存器与运算结果不符')
        if(i<45)throw new Error('接收时刻或字节有误')
        const w=i-45,p=w%count
        const bit=31-Math.clz32((mine[i]^other[i])&-(mine[i]^other[i]))
        throw new Error('第 '+(Math.floor(w/count)*20+bit)+' 拍，第 '+(Math.floor(p/600)+1)+' 行、第 '+(1+p%600)+' 列百人组有差异')
      }
    }
    return check
  }
  return {compute,decode,role,stamp,resolve,address,core,nodeName,position,opcodes,count,bytes,vote,receive,lane,desk}
})()
