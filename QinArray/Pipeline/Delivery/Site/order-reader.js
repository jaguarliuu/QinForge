/* Independent field preview. An exact copy of the initial XY assignment,
   followed by a local left/right rule, without a stored output image. */
'use strict'
globalThis.TSOrder=(()=>{
  const codes=[4,6,8,10,12,14,16,17,18]
  function start(value){
    if(!Number.isInteger(value)||value<0||value>255)throw Error('不是八位结果')
    const row=new Uint8Array(60)
    row[29]=row[30]=1
    for(let k=0;k<8;k++){
      const bit=value>>k&1
      row[26-3*k]=bit
      row[33+3*k]=bit
    }
    return row
  }
  function pattern(value){
    const rows=[start(value)]
    while(rows.length<50){
      const row=rows.at(-1)
      rows.push(row.map((x,i)=>(row[i-1]||0)^(row[i+1]||0)))
    }
    return rows
  }
  function count(rows,n=50){return rows.slice(0,n).reduce((total,r)=>r.reduce((a,v)=>a+v,total),0)}
  function argumentsFor(roll,invert){
    const index=codes.indexOf(roll.op)
    if(index<0||![roll.a,roll.b].every(x=>Number.isInteger(x)&&x>=0&&x<=255))throw Error('无效的发令参数')
    return ['-QinPlay','-QinRiver','-QinEdict','-QinOp='+index,'-QinA='+roll.a,'-QinB='+(roll.op<16?roll.b:0),...(invert?['-QinReverse']:[])]
  }
  return {codes,start,pattern,count,argumentsFor}
})()

