'use strict'
const tapeAPI=globalThis.TSTape
const canvas=byId('array'),ctx=canvas.getContext('2d',{alpha:false})
const lens=byId('magnify'),zoom=lens.getContext('2d',{alpha:false})
const ink=ctx.createImageData(600,500),closeUp=zoom.createImageData(10,10)
const paint=new Uint32Array(ink.data.buffer),swatch=new Uint32Array(closeUp.data.buffer)
const palette=[0xffbbdcec,0xff201b18]
const pp=['输入甲','输入乙','输出','同步','传令','中轴']
const sig={4:'＋',6:'−',8:'AND',10:'OR',12:'XOR',14:'NAND',16:'NOT',17:'SHL',18:'SHR'}
const left=byId('left'),right=byId('right'),op=byId('op'),scrub=byId('scrub')
let roll=null,stage=39,place=tapeAPI.core(0,49),group=Array.from({length:100},(_,i)=>i).find(i=>tapeAPI.role[tapeAPI.stamp(place,i)]===2),playing=false,then=0,nextFrame=0,lock=0,pending=false
const byteText=x=>x.toString(2).padStart(8,'0')
function notice(s,bad=false){byId('loadstate').classList.toggle('warning',bad);showText('loadstate',s)}
function displaySlot(){
  if(!roll)return
  const x=place%60,y=Math.floor(place/60)
  const {bit,node,addr}=tapeAPI.resolve(place)
  showText('slot-id','排 '+pad2(y+1)+'　列 '+pad2(x+1))
  showText('place','距阵南 '+(y*120+60).toLocaleString('en-US')+' 米　/　Blender 第 '+(stage*3+1)+' 帧')
  const select=byId('picked').style
  select.left=x/60*100+'%';select.bottom=y*2+'%'
  showText('slot-name',addr>=0?'存储 @'+hex(addr):tapeAPI.nodeName(node))
  const channel=tapeAPI.desk(x,y)?'面板 '+['Y','B','A'][y-5]:'传令位 '+tapeAPI.lane(x)
  showText('slot-use','位权 '+(1<<bit)+'　/　'+channel)
  const pins=Array.from({length:6},()=>[0,0])
  for(let i=0;i<100;i++){
    const j=tapeAPI.stamp(place,i)
    const high=roll.value(stage,j)
    swatch[90-10*Math.floor(i/10)+i%10]=palette[high]
    pins[tapeAPI.role[j]][high]++
  }
  zoom.putImageData(closeUp,0,0)
  const selector=byId('lens').style
  selector.left=group%10*10+'%';selector.bottom=Math.floor(group/10)*10+'%'
  const k=tapeAPI.stamp(place,group),v=roll.value(stage,k)
  showText('cohort','组 '+pad2(group+1)+'　'+pp[tapeAPI.role[k]])
  showText('cell',v?'黑旗　1':'白旗　0')
  const legend=[]
  pins.forEach(([white,black],i)=>{
    if(white+black===0)return
    legend.push(element('dt','',pp[i]),element('dd','',white+black+' 组'))
    const fills=element('dd','mini')
    if(black>0)fills.append(element('b','black','黑 '+black))
    if(white>0)fills.append(element('b','white','白 '+white))
    legend.push(fills)
  })
  byId('pins').replaceChildren(...legend)
}
function strip(name,word,n){
  const nums=[]
  for(let k=7;k>=0;k--){
    const v=k>=n?null:(word>>k)&1
    nums.push(element('span',v===null?'hold':v?'dark':'light',v===null?'·':v))
  }
  byId(name).replaceChildren(...nums)
}
function draw(t){
  if(!roll)return
  stage=Math.min(131,Math.max(0,Math.round(t)))
  scrub.value=stage
  scrub.style.setProperty('--pos',stage/131*100+'%')
  scrub.setAttribute('aria-valuetext','第 '+stage+' 拍')
  const snap=roll.snapshots[stage],offset=Math.floor(stage/20)*300000,shift=stage%20
  const w=roll.packed
  for(let y=0;y<500;y++){
    let p=(499-y)*600
    const a=offset+y*600
    for(let x=0;x<600;x++)paint[p++]=palette[(w[a+x]>>shift)&1]
  }
  ctx.putImageData(ink,0,0)
  const labels=[]
  for(const pulse of roll.traffic){
    const r=stage-pulse.start
    if(r<0||r>=50)continue
    const trace=element('div','trace')
    trace.style.bottom=r*2+'%'
    trace.append(element('span','',pulse.name+' · '+pulse.value))
    if(r>=48)trace.classList.add('lower')
    labels.push(trace)
  }
  byId('traces').replaceChildren(...labels)
  const filled=Math.min(snap.ticks,8)
  showText('counter','黑旗 '+snap.high.toLocaleString('en-US')+' 组')
  showText('progress',filled+' / 8')
  strip('partial',snap.partial,filled)
  showText('partialnum',filled?'当前 '+snap.partial:'尚未取位')
  showText('carry','C '+snap.carry+'　Z '+(snap.ticks===9?Number(!snap.partial):'·'))
  showText('arrived',snap.delivered+' / '+roll.traffic.length)
  const pulse=roll.traffic[snap.delivered-1]
  showText('receipt',pulse?snap.last:'—')
  showText('packet',pulse?pulse.name==='Y'?'运算结果':'输入 '+pulse.name:'尚未收到')
  strip('port',snap.last,pulse?8:0)
  showText('tick','拍 '+String(stage).padStart(3,'0'))
  all('[data-tick]').forEach((b,i,items)=>b.setAttribute('aria-current',String(stage>=+b.dataset.tick&&(!items[i+1]||stage<+items[i+1].dataset.tick))))
  displaySlot()
}
function stop(){
  playing=false;cancelAnimationFrame(nextFrame)
  showText('play-tape',stage===131?'重播':'播放')
  byId('play-tape').setAttribute('aria-label',stage===131?'重播阵图':'播放阵图')
}
function seek(t){draw(t);stop()}
function tick(now){
  if(!playing)return
  const step=125/Number(byId('rate').value)
  const count=Math.floor((now-then)/step)
  if(count>0){draw(stage+count);then+=count*step}
  if(stage===131)stop()
  else nextFrame=requestAnimationFrame(tick)
}
function toggle(){
  if(!roll)return
  if(playing){stop();return}
  if(stage===131)draw(0)
  playing=true;then=performance.now()
  showText('play-tape','暂停')
  byId('play-tape').setAttribute('aria-label','暂停阵图')
  nextFrame=requestAnimationFrame(tick)
}
function settings(){
  right.disabled=Number(op.value)>=16
  right.parentElement.classList.toggle('inactive',right.disabled)
}
function install(value,at){
  roll=value;pending=false
  left.value=roll.a;right.value=roll.b;op.value=roll.op;settings()
  showText('formula',roll.op>=16?sig[roll.op]+' '+roll.a:roll.a+' '+sig[roll.op]+' '+roll.b)
  const events=[[0,'起阵'],[10,'发 A'],...(roll.op>=16?[]:[[22,'发 B']]),[30,'取位'],[60,'收 A'],[70,'发 Y'],...(roll.op>=16?[]:[[72,'收 B']]),[120,'收 Y']]
  byId('jumps').replaceChildren(...events.map(([k,name])=>{
    const b=element('button','',name)
    b.dataset.tick=k;b.title='第 '+k+' 拍 · Blender 第 '+(3*k+1)+' 帧'
    b.onclick=()=>seek(k)
    return b
  }))
  seek(at)
}
function update(){
  ++lock;stop()
  try{
    if(!left.checkValidity()||!right.checkValidity()||left.value===''||(!right.disabled&&right.value===''))
      throw new Error('请输入 0 到 255 的整数，阵图仍为上次结果。')
    const c=Number(op.value)
    install(tapeAPI.compute(c,left.valueAsNumber,c>=16?0:right.valueAsNumber),0)
    notice('本机新算式　 /　'+roll.traffic.length+' 个字节　·　132 拍　·　导出后可在 Blender 第 368 帧查看最终铜盘。')
    if(byId('scrub').getBoundingClientRect().bottom>innerHeight)document.querySelector('.desk').scrollIntoView({block:'start'})
    toggle()
  }catch(e){notice(e.message,true)}
}
function dirty(){
  ++lock;settings();pending=true;notice('已改动输入。请先发令，阵图与导出将随新算式更新。')
}
op.onchange=left.oninput=right.oninput=dirty
for(const input of [left,right])input.onkeydown=e=>{if(e.key==='Enter')update()}
byId('go').onclick=update
all('[data-preset]').forEach(b=>b.onclick=()=>{
  const [cmd,x,y]=b.dataset.preset.split(',')
  op.value=cmd;left.value=x;right.value=y;settings();update()
})
scrub.oninput=()=>seek(+scrub.value)
byId('play-tape').onclick=toggle
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
function point(c,sizeX,sizeY,read,write){
  c.onclick=e=>{
    const r=c.getBoundingClientRect()
    const x=Math.min(sizeX-1,Math.max(0,Math.floor((e.clientX-r.x)*sizeX/r.width)))
    const y=sizeY-1-Math.min(sizeY-1,Math.max(0,Math.floor((e.clientY-r.y)*sizeY/r.height)))
    write(y*sizeX+x)
    displaySlot()
  }
  c.onkeydown=e=>{
    if(e.code==='Space'){e.preventDefault();toggle();return}
    if(!['ArrowDown','ArrowUp','ArrowLeft','ArrowRight'].includes(e.key))return
    e.preventDefault()
    let x=read()%sizeX,y=Math.floor(read()/sizeX)
    if(e.key==='ArrowLeft')x--
    if(e.key==='ArrowRight')x++
    if(e.key==='ArrowDown')y--
    if(e.key==='ArrowUp')y++
    write(Math.max(0,Math.min(sizeY-1,y))*sizeX+Math.max(0,Math.min(sizeX-1,x)))
    displaySlot()
  }
}
point(canvas,60,50,()=>place,v=>{place=v})
point(lens,10,10,()=>group,v=>{group=v})
all('[data-track]').forEach(button=>button.onclick=()=>{
  place={A:tapeAPI.address(240,0),S:tapeAPI.core(0,49),C:tapeAPI.core(0,50),Y:tapeAPI.core(0,83)}[button.dataset.track]
  group=Array.from({length:100},(_,i)=>i).find(i=>tapeAPI.role[tapeAPI.stamp(place,i)]===2)
  displaySlot()
})
function save(program){
  if(pending){notice('输入已改动。请先发令，再导出本次结果。',true);return}
  if(!roll)return
  const mnemonic=tapeAPI.opcodes[roll.op]
  const src='LDI '+roll.a+'\r\n'+mnemonic+(roll.op>=16?'':' '+roll.b)+'\r\nOUT\r\nHLT\r\n'
  const blob=new Blob([program?src:roll.buffer],{type:program?'text/plain':'application/octet-stream'})
  const link=element('a')
  link.download='TS_'+roll.a+'_'+mnemonic+(roll.op>=16?'':'_'+roll.b)+(program?'.qin':'.qtf')
  link.href=URL.createObjectURL(blob);document.body.append(link);link.click();link.remove()
  setTimeout(()=>URL.revokeObjectURL(link.href),60000)
}
byId('saveq').onclick=()=>save(false)
byId('savep').onclick=()=>save(true)
byId('loadq').onclick=()=>byId('fileq').click()
async function accept(file){
  if(!file)return
  const token=++lock;stop()
  try{
    if(file.size!==tapeAPI.bytes)throw new Error('QTF1 文件应为 8,400,180 字节')
    const b=await file.arrayBuffer()
    if(token!==lock)return
    install(tapeAPI.decode(b),39)
    notice('已复算　/　'+file.name+'　·　与本地重建的 8,400,180 字节逐一相符。')
  }catch(e){notice('未载入，保留上份轨迹。'+e.message,true)}
}
byId('fileq').onchange=async e=>{await accept(e.target.files[0]);e.target.value=''}
byId('land').ondragover=e=>e.preventDefault()
byId('land').ondrop=e=>{e.preventDefault();accept(e.dataTransfer.files[0])}
async function init(){
  const token=++lock
  try{
    const binary=Uint8Array.from(atob(window.TS_REEL),c=>c.charCodeAt(0))
    const unzip=new Blob([binary]).stream().pipeThrough(new DecompressionStream('gzip'))
    const buffer=await new Response(unzip).arrayBuffer()
    if(token!==lock)return
    install(tapeAPI.decode(buffer),39)
    notice('母版已复算　/　132 拍，每拍 30 万组旗色全部相符。')
  }catch(e){
    if(token===lock){
      install(tapeAPI.compute(4,13,29),39)
      notice('未能核验母版压缩卷，当前使用本地新算式。可直接打开 TS_Court.qtf 复核。',true)
    }
  }
}
init()

// Compare the same intervention as the Y view, independent of the QTF file.
const orderDialog=byId('edict'),orderButtons=[byId('normal'),byId('invert')]
const orders=globalThis.TSOrder
let outcomes=[],choiceIndex=0
const typeOf=({op,a,b})=>op>=16?sig[op]+' '+a:a+' '+sig[op]+' '+b
function compareRows(){
  const turns=Number(byId('turns').value)
  byId('turns').style.setProperty('--pos',(turns-1)/49*100+'%')
  showText('turns-out',pad2(turns)+' / 50')
  let equal=0
  outcomes[0].rows[turns-1].forEach((v,x)=>{if(outcomes[1].rows[turns-1][x]===v)equal++})
  for(let i=0;i<2;i++){
    const b=orderButtons[i],rows=outcomes[i].rows
    const ctx=b.querySelector('canvas').getContext('2d',{alpha:false})
    ctx.fillStyle='#262b2c'
    ctx.fillRect(0,0,600,500)
    for(let y=0;y<50;y++){
      for(let x=0;x<60;x++){
        ctx.fillStyle=y>=turns?'#171d21':rows[y][x]?'#131519':'#e6cfa3'
        ctx.fillRect(x*10,490-y*10,9,9)
      }
    }
    if(turns<50){ctx.fillStyle='#f07f4c';ctx.fillRect(0,499-turns*10,600,2)}
    b.querySelector('.pop').textContent='已举黑旗　'+orders.count(rows,turns).toLocaleString('en-US')+' 阵'
  }
  showText('compare','第 '+turns+' 排，'+equal+' 列相同，'+(60-equal)+' 列不同。'+
    (outcomes[0].result===outcomes[1].result?'这次换旗没有改变结果字节。':''))
}
function chooseOrder(i){
  choiceIndex=i
  orderButtons.forEach((b,k)=>b.setAttribute('aria-pressed',String(k===i)))
  const back=String.fromCharCode(92)
  const program=pathbox?.value||''
  const dir=program.slice(0,-('Windows'+back+'QinArray.exe').length)
  const args=orders.argumentsFor(roll,i===1)
  const place=dir+'User'
  const local=location.protocol==='file:'&&/^[A-Za-z]:/.test(program)&&!/["%\n\r]/.test(program)
  byId('local-order').hidden=!local
  byId('order-cmd').value='"'+program+'" '+args.join(' ')+' -QinCap=60 -UserDir="'+place+'" -QinStorage="'+place+back+'Qin"'
  showText('order-note','')
  const hand=roll.op===4&&roll.a===1&&roll.b===0?'在王台直接按 Y。':
    '在 Windows 版按 3，选 '+sig[roll.op]+'，设 A 为 '+roll.a+(roll.op<16?'、B 为 '+roll.b:'')+'，再按 Y。'
  showText('byhand',hand+(i?'在片头进度条消失前按一次 I 改令。':'开场保持原令。')+'按 H 可收起文字。')
}
byId('order-open').onclick=()=>{
  if(pending||!roll){notice('先按发令，等新轨迹装入后再到王台。',true);return}
  stop()
  const other=tapeAPI.compute(roll.op,roll.a^1,roll.b)
  outcomes=[roll,other].map((r,i)=>{
    orderButtons[i].querySelector('.equality').textContent=typeOf(r)+' → '+r.result
    return {rows:orders.pattern(r.result),result:r.result}
  })
  byId('turns').value=50
  chooseOrder(0);compareRows()
  orderDialog.showModal()
  orderDialog.scrollTop=0
}
orderButtons.forEach((b,i)=>b.onclick=()=>chooseOrder(i))
byId('turns').oninput=compareRows
byId('order-cmd').onclick=e=>e.target.select()
byId('order-copy').onclick=async()=>{
  const input=byId('order-cmd')
  try{await navigator.clipboard.writeText(input.value);showText('order-note','已复制'+(choiceIndex?'改令':'本令')+'的启动命令。')}
  catch{input.focus();input.select();showText('order-note','已选中，按 Ctrl + C 复制。')}
}

