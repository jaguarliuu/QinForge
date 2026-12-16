'use strict'
const vids=[byId('control'),byId('changed')],A=vids[0],B=vids[1]
const available=window.TS_SAMPLES.map((s,i)=>({...s,run:TSRead.parse(s.csv),index:i}))
const pair=available.slice(0,2).map(s=>s.run)
const count=1212,last=count-1,warm=210,Hz=30
let head=150,playing=false,sync=0,animation=0
const seekTime=frame=>(frame+.15)/Hz
const moves=[
  [0,'输入','按 3 进入八位阵。两列输入相同，都是 13 和 29。'],
  [60,'入列','按 P。五组三人门到位，先处理最右边的最低位。'],
  [72,'反举','乙列在输出兵抬手之前按了一次 I。这个命令只改变最低位的和。'],
  [88,'拆位','两个输入都是 1。第一道异或门读出 0，与门产生进位 1。'],
  [113,'本位和','镜头来到 S 门。两位输入兵都举白旗。注意右边的输出兵。'],
  [140,'本位和','甲列的输出兵举白旗，乙列举黑旗。两边只有这一次门输出不同。'],
  [202,'进位','两边的进位都为 1，送入第二位。反举只影响 S，进位不变。'],
  [254,'逐位计算','五组三人门收旗再举，把上一位测得的进位带到下一位。'],
  [826,'写回','八位的 40 次门输出均已收到，分别写出 00101010 和 00101011。'],
  [885,'传令','每排依照上一排的表决结果举旗。两个字节正在穿越六公里大阵。'],
  [998,'末排','最后一排已收到结果。看最右面的铜盘，它对应最低位。'],
  [1040,'翻阵','从铜盘读数，再将收到的字节写成阵面上的数字。'],
  [1092,'复核','两次运算的末排、铜盘和旗阵各自相符。乙列保留了被反举改变的 43。']
]
function update(frame){
  head=Math.max(0,Math.min(last,frame|0))
  const step=moves.filter(m=>m[0]<=head).at(-1)
  const timeline=byId('timeline')
  timeline.value=head
  timeline.style.setProperty('--pos',head/last*100+'%')
  timeline.setAttribute('aria-valuetext',head+' 帧，'+step[1])
  showText('position',timeLabel(head/Hz))
  showText('number',head+' 帧')
  byId('back').disabled=head===0
  byId('forward').disabled=head===last
  showText('trackmark',step[1])
  showText('narration',step[2])
  all('[data-frame]').forEach((b,i,items)=>b.setAttribute('aria-current',String(head>=+b.dataset.frame&&(!items[i+1]||head<+items[i+1].dataset.frame))))
  pair.forEach((run,i)=>{
    const seen=run.data.filter(r=>r.frame<=warm+head&&r.event!=='reference')
    const latest=seen.at(-1)
    let str=head<60?'13 ＋ 29':head>=72&&i?'最低位已下令反举':'等候旗稳'
    if(latest){
      if(latest.event==='gate'){
        const s=run.sums.filter(x=>x.frame<=warm+head).at(-1)
        str=s?'S'+s.bit+'　'+(s.y?'黑旗':'白旗')+'　'+s.y+'　·　'+Math.max(s.yL_mm,s.yR_mm)+' mm':'P = 0　G = 1'
      }else{
        const label={out:'写出',row:'第 '+latest.row+' 排',north:'末排',dial:'铜盘',display:'旗屏'}[latest.event]
        str=label+'　'+bits(latest.value)+'　'+latest.value
      }
    }
    showText('caption'+i,str)
  })
}
function position(v,f){
  if(v.readyState>=1&&Number.isFinite(v.duration))v.currentTime=seekTime(f)
}
function pauseAt(f){
  playing=false;sync++
  cancelAnimationFrame(animation)
  byId('toggle').classList.remove('running')
  update(f)
  vids.forEach(v=>{v.pause();v.playbackRate=1;position(v,head)})
}
function stepFrame(t){
  if(!playing)return
  if(A.ended||A.currentTime>=(last+.75)/Hz){pauseAt(last);return}
  const delta=B.currentTime-A.currentTime
  if(!B.seeking&&!A.seeking){
    if(Math.abs(delta)>.065)position(B,Math.min(last,Math.floor(A.currentTime*Hz)))
    B.playbackRate=Math.abs(delta)>.012?Math.max(.92,Math.min(1.08,1-1.1*delta)):1
  }
  const index=Math.min(last,Math.floor(A.currentTime*Hz+.0001))
  if(head!==index)update(index)
  animation=requestAnimationFrame(stepFrame)
}
function resume(){
  if(playing)return
  if(head===last)pauseAt(0)
  playing=true
  const start=++sync
  byId('toggle').classList.add('running')
  Promise.all(vids.map(v=>v.play())).then(()=>{
    if(playing&&sync===start)animation=requestAnimationFrame(stepFrame)
  }).catch(()=>{
    if(start===sync){
      pauseAt(head)
      showText('match-hint','浏览器无法同时播放，请用甲、乙原片链接分别播放。下方 CSV 验算仍可使用。')
    }
  })
}
function togglePlay(){playing?pauseAt(head):resume()}
vids.forEach(v=>{
  v.onloadedmetadata=()=>{if(!playing)position(v,head)}
  v.onended=()=>{if(playing)pauseAt(last)}
  v.onclick=togglePlay
  v.onerror=()=>showText('match-hint','浏览器无法加载录像，请用本机播放器打开 Evidence / Witness 里的 MP4。')
})
byId('toggle').onclick=togglePlay
byId('timeline').oninput=e=>pauseAt(+e.target.value)
byId('replay').onclick=()=>{pauseAt(0);resume()}
byId('back').onclick=()=>pauseAt(head-1)
byId('forward').onclick=()=>pauseAt(head+1)
byId('mute').onclick=e=>{
  A.muted=!A.muted
  e.currentTarget.setAttribute('aria-pressed',String(A.muted))
  showText('mute',A.muted?'开声音':'静音')
}
byId('expand').onclick=async()=>{
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await byId('pair').requestFullscreen()
  }catch{showText('match-hint','全屏不可用，可通过原片链接打开录像。')}
}
document.onfullscreenchange=()=>showText('expand',document.fullscreenElement?'退出全屏':'全屏')
byId('expand').hidden=!document.fullscreenEnabled
all('[data-frame]').forEach(b=>b.onclick=()=>pauseAt(+b.dataset.frame))
document.addEventListener('keydown',e=>{
  if(document.querySelector('dialog[open]')||e.target.matches('select,input,textarea')||e.ctrlKey||e.metaKey||e.altKey)return
  if(byId('pair').getBoundingClientRect().bottom<90)return
  if(e.code==='Space'&&!e.target.matches('a,button')){e.preventDefault();togglePlay()}
  if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();pauseAt(head+(e.key==='ArrowLeft'?-1:1))}
})
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pauseAt(head)})
all('[data-entry]').forEach(el=>el.addEventListener('click',()=>{if(playing)pauseAt(head)}))
byId('pair').addEventListener('dblclick',e=>{if(e.target.matches('video'))byId('expand').click()})
update(150)
vids.forEach(v=>position(v,150))

const choice=byId('runs')
let current,bit
function describe(s){
  const r=s.run
  return (s.index<2?(s.index===0?'甲列录像':'乙列录像'):s.index<14?'实机 '+pad2(s.index-1):'本机文件')+'　'+r.eq+'　→　'+r.word+(r.mask?'　反举 0x'+hex(r.mask):'')
}
function addChoice(s){choice.add(new Option(describe(s),s.index))}
available.forEach(addChoice)
function pickRun(i){
  current=available[i];choice.value=i
  const r=current.run
  byId('bad').hidden=true
  byId('source').hidden=!current.path
  if(current.path)byId('source').href=current.path
  showText('origin',current.path?current.path.split('/').at(-1):current.name)
  showText('equation',r.eq+' →')
  showText('answer',r.word)
  showText('pass',r.mask?'反举已核实':'验算相符')
  showText('expected','无干预 '+r.expected+'　·　反举 '+bits(r.mask))
  showText('polarity',(r.white?'白 1　黑 0':'白 0　黑 1')+'　·　C '+r.carry+'　Z '+r.zero)
  byId('bits').replaceChildren(...r.sums.slice().reverse().map(s=>{
    const el=element('button',s.reversed?'flipped':'')
    el.append(element('small','',1<<s.bit),element('span','',s.y))
    el.setAttribute('aria-label','位权 '+(1<<s.bit)+'，值 '+s.y+(s.reversed?'，反举':''))
    el.onclick=()=>pickBit(s.bit)
    return el
  }))
  byId('rows').replaceChildren(...r.path.slice(1,51).map(d=>{
    const b=element('button','',pad2(d.row));b.setAttribute('aria-label','第 '+d.row+' 排，读到 '+d.value)
    b.onclick=()=>pickRow(d.row)
    return b
  }))
  const results=[]
  ;[0,51,52,53,54].forEach((index,i)=>{
    results.push(element('dt','',['写出','末排回令','铜盘读数','阵面读数','无干预参考'][i]))
    const part=element('dd',i===4&&r.mask?'warn':'')
    part.append(element('small','',bits(r.path[index].value)),element('strong','',r.path[index].value))
    results.push(part)
  })
  byId('stamps').replaceChildren(...results)
  pickRow(50)
  pickBit(r.mask?r.sums.find(s=>s.reversed).bit:0)
}
function pickRow(row){
  all('#rows button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i+1===row)))
  const e=current.run.path[row]
  showText('rowname','第 '+row+' 排　·　'+e.ms+' ms')
  showText('rowvalue',bits(e.value)+'　'+e.value)
}
function pickBit(b){
  bit=b
  const r=current.run
  all('#bits button').forEach((cell,i)=>cell.setAttribute('aria-pressed',String(7-i===bit)))
  showText('bitname','第 '+(bit+1)+' 位　·　位权 '+(1<<bit)+'　·　'+r.n+' 道门')
  byId('truth').replaceChildren(...r.gates[bit].map((ev,k)=>{
    const tab=element('button',ev.reversed?'reverse':'')
    const op=ev.gate==='NOT'?'NOT '+ev.x:ev.x+' '+ev.gate+' '+ev.z
    tab.append(element('span','',ev.label+' = '+ev.y),element('small','',op))
    tab.onclick=()=>pickStation(k)
    return tab
  }))
  pickStation(r.sums[bit].station)
}
function pickStation(k){
  const r=current.run,g=r.gates[bit][k]
  all('#truth button').forEach((e,i)=>e.setAttribute('aria-pressed',String(i===k)))
  const labels={P:'传播',G:'生成',H:'附加进位',S:'本位和',C:'进位',Y:'运算输出'}
  showText('reporttitle',g.label+'　'+labels[g.label]+'　/　'+g.gate)
  showText('timeinfo',g.ms+' ms　·　'+(current.index<2?'录像 '+(g.frame-warm):'引擎 '+g.frame)+' 帧')
  const content=[]
  for(const [pin,tag] of [['x','输入甲'],['z','输入乙'],['y','输出']]){
    if(g[pin]===-1)continue
    const col=element('div','flag')
    const white=g[pin]===r.white
    const header=element('div','flagtitle')
    header.append(element('small','',tag),element('span',white?'white':'black',(white?'白':'黑')+' '+g[pin]))
    col.append(header)
    for(const [side,title] of [['L','左'],['R','右']]){
      const mm=g[pin+side+'_mm']
      const label=element('div','height')
      const fill=element('i');fill.style.width=Math.min(100,mm/28)+'%'
      label.append(fill,element('span','',title),element('b','',mm+' mm'))
      col.append(label)
    }
    content.push(col)
  }
  byId('heights').replaceChildren(...content)
  const color=g.y===r.white?'白旗':'黑旗'
  showText('reading',(g.reversed?'此位反举。':'')+'按真值表应得 '+g.logical+'，现场读到'+color+' '+g.y+'。'+(g.reversed?'后续采用实测值。':''))
  byId('jump').hidden=current.index>1
  byId('jump').onclick=()=>{pauseAt(g.frame-warm);byId('pair').scrollIntoView({block:'center'})}
}
choice.onchange=()=>pickRun(+choice.value)
byId('import').onclick=()=>byId('picker').click()
async function localFile(file){
  if(!file)return
  try{
    if(file.size>262143)throw new Error('文件过大，请选择 256 KiB 以内的记录')
    const run=TSRead.parse(await file.text())
    const record={index:14,run,name:file.name}
    if(available.length>14){choice.remove(14);available.pop()}
    available.push(record);addChoice(record);pickRun(14)
  }catch(e){
    showText('bad','未载入，仍显示上一份记录。'+e.message)
    byId('bad').hidden=false
  }
}
byId('picker').onchange=async e=>{await localFile(e.target.files[0]);e.target.value=''}
const drop=byId('drop')
drop.ondragover=e=>{e.preventDefault();drop.classList.add('over')}
drop.ondragleave=()=>drop.classList.remove('over')
drop.ondrop=e=>{e.preventDefault();drop.classList.remove('over');localFile(e.dataTransfer.files[0])}
pickRun(1)
