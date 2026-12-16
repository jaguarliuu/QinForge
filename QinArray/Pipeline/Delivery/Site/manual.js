'use strict'
for(const section of all('.article')){
  all('h2',section).forEach((head,index)=>{
    head.id=section.id+'-'+(index+1)
    const jump=element('a','','#')
    jump.title='定位至'+head.textContent
    jump.href='#'+head.id
    jump.setAttribute('aria-label',jump.title)
    head.append(jump)
  })
  for(const pre of all('pre',section)){
    const code=pre.querySelector('code')
    const lang=code.className.replace('language-','').toUpperCase()
    const bar=element('div','codebar',lang||'PROGRAM')
    const copy=element('button','','复制')
    copy.onclick=async()=>{
      try {await navigator.clipboard.writeText(code.textContent);copy.textContent='已复制'}
      catch{
        const r=document.createRange(),s=window.getSelection()
        r.selectNodeContents(code);s.removeAllRanges();s.addRange(r)
        copy.textContent='已选中，请按 Ctrl + C'
      }
      setTimeout(()=>{copy.textContent='复制'},2400)
    }
    bar.append(copy);pre.prepend(bar)
  }
}
const plots=byId('profiles')
const series=window.TS_PROFILE
const bar=element('div','chartbar'),menu=element('div','switch metrics')
menu.role='group';menu.setAttribute('aria-label','统计量')
bar.append(element('h3','','十八个场景的帧时间'),menu)
const legend=element('div');legend.id='legend'
series.forEach((p,i)=>{
  const label=element('span','s'+i,p.label)
  label.prepend(element('i'));legend.append(label)
})
const area=element('div'),note=element('div')
note.id='callout';note.setAttribute('role','status')
plots.append(bar,legend,area,note)
const helpers={p50:'中位数',p95:'第 95 百分位',p99:'第 99 百分位',peak:'单帧峰值'}
const values=['p50','p95','p99','peak']
const switches=values.map(key=>{
  const btn=element('button','',key==='peak'?'峰值':key.toUpperCase())
  btn.title=helpers[key]
  btn.onclick=()=>plot(key)
  menu.append(btn);return btn
})
function plot(key){
  area.replaceChildren()
  const times=series.flatMap(p=>p.groups.map(g=>g[key]))
  const max=Math.ceil(Math.max(...times)/10)*10
  const ruler=element('div','scene ruler'),span=element('span','range')
  span.append(element('span','','0'),element('span','',String(max)))
  ruler.append(element('span','','场景'),span,element('span','',helpers[key]+' / 毫秒'))
  area.append(ruler)
  switches.forEach((b,i)=>b.setAttribute('aria-pressed',values[i]===key))
  note.textContent='虚线为每帧 16.67 毫秒，约合每秒 60 帧。选择任一行，查看该场景的长帧与实例数量。'
  series[0].groups.forEach((item,index)=>{
    const label=item.name
    const row=element('button','scene'),bars=element('span','bar'),vals=element('span','nums')
    const line=element('span')
    line.style.left=(100*1000/60/max)+'%';bars.append(line)
    const runs=series.map(s=>s.groups[index])
    runs.forEach((g,i)=>{
      if(g.id!==item.id)throw Error('Inconsistent benchmark IDs')
      const bar=element('b','s'+i)
      bar.style.setProperty('--w',Math.max(.4,g[key]*100/max)+'%')
      bars.append(bar)
      vals.append(element('span','s'+i,g[key].toFixed(2)))
    })
    row.setAttribute('aria-label',label+'，'+runs.map((g,i)=>series[i].label+' '+g[key].toFixed(2)+' 毫秒').join('，'))
    row.append(element('span','',label),bars,vals)
    row.onclick=()=>{
      const late=runs.map(g=>g.over).join('、')
      const count=Math.max(...runs.map(g=>g.instances)).toLocaleString('en-US')
      note.textContent=label+'　每组 '+item.count+' 帧。按图例顺序，超过 33.33 毫秒的帧数分别为 '+late+'。近中景实例峰值 '+count+'。'
    }
    area.append(row)
  })
}
plot('p95')
if(location.hash.includes('-'))byId(location.hash.slice(1))?.scrollIntoView({behavior:'instant'})

