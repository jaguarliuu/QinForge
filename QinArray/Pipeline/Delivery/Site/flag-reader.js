/* Reconstruct the physical data path. No reference to engine objects or to a movie. */
'use strict'
globalThis.TSRead=(function(){
  const columns='operation A B white flipped frame ms event bit station gate x z y xL_mm xR_mm zL_mm zR_mm yL_mm yR_mm row value'.split(' ')
  function require(ok,message){if(!ok)throw new Error(message)}
  const ops=new Map([
    ['ADDI',['+', (x,y)=>x+y]],['SUBI',['−',(x,y)=>x-y]],['ANDI',['AND',(x,y)=>x&y]],
    ['ORI',['OR',(x,y)=>x|y]],['XORI',['XOR',(x,y)=>x^y]],['NANDI',['NAND',(x,y)=>~(x&y)]],
    ['NOT',['NOT',x=>~x]],['SHL',['SHL',x=>x<<1]],['SHR',['SHR',x=>x>>1]]
  ])
  const truth=(op,x,z)=>({XOR:x^z,AND:x&z,OR:x|z,NAND:1-(x&z),NOT:1-x})[op]
  const integer=(s,num)=>{
    require(/^-?\d{1,10}$/.test(s)&&Number.isSafeInteger(Number(s)),'第 '+num+' 行有非整数')
    return Number(s)
  }
  const digit=(n,k)=>k>=0&&k<=7?(n>>k)&1:0
  function parse(csv){
    require(typeof csv==='string' && csv.length>0 && csv.length<262144,'请输入小于 256 KiB 的旗杆高度 CSV')
    const lines=csv.replace(/^\uFEFF/,'').trimEnd().split(/\r?\n/)
    require(lines.shift()===columns.join(','),'表头不匹配。请导入人列实算结束后按 S 保存的 CSV')
    require([63,71,95].includes(lines.length),'记录不完整，或有重复数据')
    const data=lines.map((s,k)=>{
      const vals=s.split(','),line=k+2
      require(vals.length===columns.length,'第 '+line+' 行列数不对')
      const row={line}
      columns.forEach((col,i)=>row[col]=[0,7,10].includes(i)?vals[i]:integer(vals[i],line))
      return row
    })
    const {operation:op,A:a,B:b,white,flipped:mask}=data[0]
    require(ops.has(op)&&[a,b,mask].every(x=>x>=0&&x<256)&&[0,1].includes(white),'操作、输入、旗色或掩码错误')
    const sum=op==='ADDI'||op==='SUBI',shift=op==='SHL'||op==='SHR',sub=op==='SUBI'
    const n=sum?5:shift?2:1,at=sum?2:0
    const [mark,reference]=ops.get(op)
    require(data.length===n*8+55,'记录数量与当前运算不符')
    let time=0,frame=0
    for(const row of data){
      require(columns.slice(0,5).every(k=>row[k]===data[0][k]),'第 '+row.line+' 行运算参数改变')
      require(row.frame>=frame&&row.ms>=time,'第 '+row.line+' 行时间倒退')
      frame=row.frame;time=row.ms
    }
    function read(r,s){
      const l=r[s+'L_mm'],w=r[s+'R_mm']
      if(l>=2400&&w>=0&&w<=1400)return 1-white
      if(w>=2400&&l>=0&&l<=1400)return white
      throw new Error('第 '+r.line+' 行有未到位的手臂，无法判定 '+s.toUpperCase()+' 旗')
    }
    let word=0,carry=Number(sub)
    const gates=[],sums=[]
    for(let bit=0;bit<8;bit++){
      const group=[],rowset=data.slice(bit*n,bit*n+n)
      let level=-1
      for(const row of rowset){
        const id=row.station,msg='第 '+row.line+' 行，位权 '+(1<<bit)+' 的'
        const rung=Math.floor(id/2)
        require(row.event==='gate'&&row.bit===bit&&id>=0&&id<n&&!group[id]&&rung>=level&&row.row===-1&&row.value===-1,msg+'门顺序错误')
        level=rung
        const a1=digit(a,bit),b1=digit(b,bit)^Number(sub)
        let query
        if(sum){
          if(id<2)query=[id?'AND':'XOR',a1,b1]
          else if(id<4)query=[id===2?'XOR':'AND',group[0]?.y,carry]
          else query=['OR',group[1]?.y,group[3]?.y]
        }else if(shift){
          const from=id===0?bit+(op==='SHL'?-1:1):(op==='SHL'?7:0)
          query=['XOR',digit(a,from),0]
        }else query=[mark,a1,op==='NOT'?-1:b1]
        const x=read(row,'x'),z=row.gate==='NOT'?-1:read(row,'z'),y=read(row,'y')
        require(x===row.x&&z===row.z&&y===row.y,msg+'高度与记录旗值不符')
        if(row.gate==='NOT')require(row.zL_mm===-1&&row.zR_mm===-1,msg+'空脚被占用')
        require(row.gate===query[0]&&x===query[1]&&z===query[2],msg+'门输入与上游输出不符')
        const reversed=id===at&&digit(mask,bit)===1
        const logical=truth(row.gate,x,z)
        require((logical^Number(reversed))===y,msg+'旗色与真值表不符')
        const label=sum?'PGSHC'[id]:shift?['Y','C'][id]:'Y'
        group[id]={...row,label,logical,reversed,x,z,y}
      }
      gates.push(group)
      sums.push(group[at])
      word|=group[at].y<<bit
      carry=sum?group[4].y:shift?group[1].y:0
    }
    const path=data.slice(8*n),expected=reference(a,b)&255
    require((expected^mask)===word,'重建的结果与未干预基准无法对应')
    for(const [i,r] of path.entries()){
      const key=!i?'out':i<=50?'row':['north','dial','display','reference'][i-51]
      require(r.event===key&&r.row===(key==='row'?i:-1),'第 '+r.line+' 行传令顺序中断')
      require(r.value===(i===54?expected:word),'第 '+r.line+' 行'+(key==='row'?'第 '+i+' 排':key)+'的数值与前级不符')
    }
    const eq=shift||op==='NOT'?mark+' '+a:a+' '+mark+' '+b
    return {a,b,op,eq,mark,white,mask,gates,word,carry,zero:Number(word===0),n,expected,sums,frame,time,path,data}
  }
  return {parse}
})()
