'use strict'
const films=[
  {id:'River',name:'万旗',line:'一面旗起，三千万人应。',cuts:'一镜到底',points:[[0,'开篇'],[6.7,'异或'],[27.5,'王台'],[48.3,'阵纹'],[66.7,'回令']]},
  {id:'TianShu',name:'天枢',line:'从一次异或，到五十排回令。',cuts:'十四镜',points:[[0,'开篇'],[23,'王台'],[28,'三人门'],[41,'八位阵'],[60.5,'回令']]},
  {id:'Epoch',name:'一位之差',line:'只改一位，三日的轨迹便分开了。',cuts:'十一镜',points:[[0,'开篇'],[10.5,'初值'],[21.5,'推演'],[35.75,'天象'],[45.75,'边界']]}
]
const trailer={id:'TianShu_Trailer',name:'天枢 · 万旗',cuts:'宣传片',points:[[0,'穿阵'],[8.75,'朝仪'],[15.75,'旗语'],[31,'发令'],[41.5,'八位加法'],[56,'回读'],[67.5,'三日']]}
const orderSample={id:'Order/River',name:'万旗发令 · 1 ＋ 0',cuts:'交互版演示',points:[[0,'听令'],[7.7,'读旗'],[28.1,'逐位'],[43,'起阵'],[61.2,'传令'],[70.3,'回令']]}
let activeFilm=films[0]
const theater=byId('theater'),feature=byId('feature')
let selected=0,definition='1080p',serial=0,pendingSecond=0
const selectFilm=(i,focus=false)=>{
  selected=i
  all('.choice').forEach((b,k)=>{b.setAttribute('aria-pressed',String(k===i));if(focus&&k===i)b.focus()})
  all('.plate').forEach((p,k)=>{p.classList.toggle('shown',i===k);p.setAttribute('aria-hidden',String(i!==k))})
  document.querySelector('.prologue').dataset.show=String(i)
  showText('tagline',films[i].line)
  showText('watch-title','播放《'+films[i].name+'》')
}
all('.choice').forEach((b,i)=>{
  b.onclick=()=>{if(i===selected)playMovie();else selectFilm(i)}
  b.ondblclick=()=>{if(!theater.open)playMovie()}
  b.onkeydown=e=>{
    if(['ArrowLeft','ArrowRight'].includes(e.key)){
      e.preventDefault()
      selectFilm((i+(e.key==='ArrowLeft'?2:1))%3,true)
    }
  }
})
function openSource(resume,second=0){
  const m=activeFilm,url='Film/'+m.id+'_'+definition+'.mp4',session=++serial
  byId('fullhd').setAttribute('aria-pressed',String(definition==='1080p'))
  byId('ultra').setAttribute('aria-pressed',String(definition==='UHD'))
  byId('open-film').href=url
  showText('play-state','')
  pendingSecond=second
  // Paused playback must still load metadata and decode the frame at the saved cue.
  feature.preload='auto'
  feature.onloadedmetadata=()=>{
    if(session!==serial)return
    if(pendingSecond)feature.currentTime=Math.min(pendingSecond,feature.duration-.05)
    pendingSecond=0
  }
  feature.onerror=()=>{if(session===serial)showText('play-state','此浏览器未能播放视频。可在 Film 目录用本机播放器打开 '+url.slice(5)+'。')}
  feature.src=url
  if(resume)feature.play().catch(()=>{if(session===serial&&!feature.error)showText('play-state','请按画面中的播放键。')})
}
function playMovie(m=films[selected]){
  if(theater.open)return
  activeFilm=m
  theater.showModal()
  showText('movie-title','《'+m.name+'》')
  showText('movie-cuts',m.cuts+'　·　24 FPS')
  feature.setAttribute('aria-label',m.name)
  byId('cue').replaceChildren(...m.points.map(([pos,label])=>{
    const b=element('button','',timeLabel(pos)+'　'+label)
    b.dataset.at=pos
    b.onclick=()=>{feature.currentTime=pos}
    return b
  }))
  openSource(true)
}
byId('watch').onclick=()=>playMovie()
byId('trailer').onclick=()=>playMovie(trailer)
byId('example').onclick=()=>playMovie(orderSample)
feature.ontimeupdate=()=>{
  const buttons=all('[data-at]')
  buttons.forEach((b,i)=>b.classList.toggle('lit',feature.currentTime>=+b.dataset.at&&(!buttons[i+1]||feature.currentTime<+buttons[i+1].dataset.at)))
}
feature.onplay=()=>showText('play-state','')
byId('fullhd').onclick=byId('ultra').onclick=e=>{
  const target=e.target===byId('ultra')?'UHD':'1080p'
  if(target===definition)return
  definition=target
  openSource(!feature.paused,feature.readyState?feature.currentTime:pendingSecond)
}
theater.onclose=()=>{serial++;pendingSecond=0;feature.pause();feature.preload='none';feature.removeAttribute('src');feature.load()}
selectFilm(0)
