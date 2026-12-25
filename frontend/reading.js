const panel=document.querySelector('main')
const maximise=document.querySelector('#max')
function sizeGuide(full){
 panel.classList.toggle('full',full)
 maximise.textContent=full?'❐':'□'
 maximise.title=full?'Restore size':'Maximise'
 maximise.setAttribute('aria-label',maximise.title)
 maximise.setAttribute('aria-pressed',full)
}
maximise.onclick=()=>sizeGuide(!panel.classList.contains('full'))
document.querySelector('#min').onclick=()=>{
 sessionStorage.setItem('readingWindow',JSON.stringify({
  path:location.pathname,title:document.querySelector('h1').textContent,
  scroll:scrollY,full:panel.classList.contains('full')
 }))
 location.assign('/#minimised')
}
document.querySelector('#close').onclick=()=>sessionStorage.removeItem('readingWindow')
if(location.hash==='#resume'){
 const saved=JSON.parse(sessionStorage.getItem('readingWindow')||'null')
 if(saved?.path===location.pathname){
  sizeGuide(saved.full)
  history.replaceState(null,'',location.pathname)
  window.addEventListener('load',()=>scrollTo(0,saved.scroll))
 }
}
new ResizeObserver(([entry])=>{
 document.querySelector('.windowbar').style.top=entry.target.offsetHeight+'px'
}).observe(document.querySelector('header'))
