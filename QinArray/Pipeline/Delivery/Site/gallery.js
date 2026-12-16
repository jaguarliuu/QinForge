'use strict'
const book=[
 ['A115','君临','王台','越过垂旒望下去，第一批信号已在阵中。王台与阵北尽头相隔约六公里。'],
 ['B115','朝仪','仪道','沿宫阙的中线望向台沿。朝臣、仪仗和台下的信使共享同一座场景。'],
 ['C368','五十传','铜盘','每一面铜盘负责一位。高位在左，黑为 1，白为 0。此刻读数 00101010，合为 42。'],
 ['D368','九天','全阵','从正上方看三千个方阵。每阵一万人，阵中央的十字留给只读表与参考线。'],
 ['E178','运算中枢','运算区','八条位通道横向排开。每条七列、十七排，由一百一十九个万人阵承担门、连线和寄存器。'],
 ['F113','玑衡','浑仪','同心铜环构成观象仪。进入交互版的推星和天象页，可以看三颗太阳怎样随指令移动。'],
 ['G136','阙','殿前','将视线移到山下，从两翼与阶道辨认王台的高度。举旗的阵列从台前一直延伸到山脚。'],
 ['H117','冕','冠旒','贴近王台的发令者。衣纹、冠旒与袍袖都在三维场景中，人物采用原创秦风造型。'],
 ['I136','异或','三人门','前两名旗手给出两个输入，第三名举起异或结果。独立示范的第 136 帧，输出为黑旗 1。'],
 ['J136','回执','输出兵','靠近输出兵，观察手腕与旗杆。三人门依次在第 40、136、232、328 帧给出 0、1、0、1。']
]
let shot=0,normal=true
const box=byId('lightbox'),pan=byId('pan'),large=byId('large')
const locationFor=code=>'Portfolio/Court_'+code+'.png'
book.forEach(([code,title],i)=>{
  const item=element('button'),img=element('img')
  img.src='Showcase/Strip_'+code+'.png';img.alt='';img.decoding='async'
  item.append(img,element('span','',code[0]+'　'+title))
  item.onclick=()=>choose(i)
  item.setAttribute('aria-label',code[0]+' '+title)
  byId('strip').append(item)
})
function scale(z,x=.5,y=.5){
  normal=!z
  pan.classList.toggle('zoom',z)
  showText('zoom',z?'适应窗口':'原始尺寸')
  if(z){pan.scrollLeft=large.offsetWidth*x-pan.clientWidth/2;pan.scrollTop=large.offsetHeight*y-pan.clientHeight/2}
  else pan.scrollTo(0,0)
}
function enlarge(){
  if(!box.open)box.showModal()
  const [code,name]=book[shot]
  large.src=locationFor(code);large.alt=name
  showText('largecaption',code[0]+'　'+name+'　/　'+code.slice(1)+' F')
  scale(false)
}
function choose(i){
  shot=(i+book.length)%book.length
  const [code,name,cam,txt]=book[shot]
  all('#strip button').forEach((b,k)=>{
    b.setAttribute('aria-pressed',String(shot===k))
    if(shot===k&&!box.open){
      const s=byId('strip')
      s.scrollLeft=b.offsetLeft-s.clientWidth/2+b.offsetWidth/2
    }
  })
  const img=byId('print')
  img.alt=cam+' · '+name
  if(img.getAttribute('src')!==locationFor(code))img.src=locationFor(code)
  byId('original').href=byId('save').href=img.src
  showText('letter',code[0])
  showText('photo-title',name);showText('description',txt)
  showText('camera',cam);showText('moment',code.slice(1)+' / 396')
  showText('pageno',pad2(shot+1)+'　/　10')
  if(box.open)enlarge()
}
byId('prev').onclick=byId('less').onclick=()=>choose(shot-1)
byId('next').onclick=byId('more').onclick=()=>choose(shot+1)
byId('enlarge').onclick=enlarge
byId('zoom').onclick=()=>scale(normal)
large.onclick=e=>{
  const r=large.getBoundingClientRect()
  scale(normal,(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height)
}
document.addEventListener('keydown',e=>{
  if(entry.open||e.altKey||e.ctrlKey||e.metaKey)return
  if(e.code==='Space'&&!e.target.matches('button,a')){
    e.preventDefault();box.open?box.close():enlarge();return
  }
  if(box.open&&!normal)return
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault()
    choose(shot+(e.key==='ArrowRight'?1:-1))
  }
})
let sx=0
byId('enlarge').addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true})
byId('enlarge').addEventListener('touchend',e=>{
  const moved=e.changedTouches[0].clientX-sx
  if(Math.abs(moved)>55)choose(shot+(moved<0?1:-1))
},{passive:true})
box.addEventListener('close',()=>choose(shot))
choose(0)
