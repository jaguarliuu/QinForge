'use strict'
const byId=id=>document.getElementById(id)
const all=(selector,root=document)=>Array.from(root.querySelectorAll(selector))
const showText=(id,value)=>{byId(id).textContent=value}
const element=(tag,cls,text)=>{
  const el=document.createElement(tag)
  if(cls)el.className=cls
  if(text!=null)el.textContent=text
  return el
}
const pad2=i=>String(i).padStart(2,'0')
const bits=i=>i.toString(2).padStart(8,'0')
const hex=i=>i.toString(16).toUpperCase().padStart(2,'0')
const timeLabel=seconds=>pad2(Math.floor(seconds/60))+'∶'+pad2(Math.floor(seconds%60))
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches
const entry=byId('entry'),pathbox=byId('path')
const playerURL=new URL('Windows/QinArray.exe',document.baseURI)
if(pathbox)pathbox.value=playerURL.protocol==='file:'?decodeURIComponent(playerURL.pathname).replace(/^\/([A-Za-z]:)/,'$1').replace(/\//g,'\\'):'Windows\\QinArray.exe'
all('[data-entry]').forEach(el=>el.onclick=()=>entry.showModal())
all('[data-close]').forEach(el=>el.onclick=()=>el.closest('dialog').close())
all('dialog').forEach(el=>el.addEventListener('click',e=>{
  if(e.target===el && !el.matches('.theater'))el.close()
}))
if(pathbox)pathbox.onclick=()=>pathbox.select()
if(byId('copy'))byId('copy').onclick=async()=>{
  let success=false
  try {await navigator.clipboard.writeText(pathbox.value);success=true}
  catch{
    pathbox.focus();pathbox.select()
    try{success=document.execCommand('copy')}catch{}
  }
  showText('copynote',success?'路径已复制，粘贴到资源管理器的地址栏，按回车运行。':'路径已选中，请按 Ctrl + C 复制。')
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!document.querySelector('dialog[open]'))document.activeElement?.blur()
})
if(document.body.classList.contains('manual')){
  const links=all('.chapters a')
  const sections=all('.article')
  const current=()=>{
    let mark=0
    sections.forEach((s,i)=>{if(s.getBoundingClientRect().top<165)mark=i})
    links.forEach((a,i)=>i===mark?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'))
  }
  addEventListener('scroll',current,{passive:true});current()
}
