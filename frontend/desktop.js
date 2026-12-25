const bar=$('#bar'), restore=$('#restore')
function centre(){
 modal.style.cssText=''
 modal.classList.remove('big')
}
function show(){
 centre()
 restore.hidden=true
 if(!modal.open)modal.show()
 modal.scrollTop=0

}
$('#min').onclick=()=>{modal.close();restore.hidden=false}
restore.onclick=()=>{restore.hidden=true;modal.show()}
$('#max').onclick=()=>{
 const expand=!modal.classList.contains('big')
 centre()
 modal.classList.toggle('big',expand)
}
window.addEventListener('resize',centre)
bar.onpointerdown=e=>{
 if(e.target!==bar||modal.classList.contains('big'))return
 const rect=modal.getBoundingClientRect()
 bar.setPointerCapture(e.pointerId)
 bar.onpointermove=p=>{
   const x=Math.max(0,Math.min(innerWidth-rect.width,rect.left+p.clientX-e.clientX))
   const y=Math.max(0,Math.min(innerHeight-rect.height,rect.top+p.clientY-e.clientY))
   modal.style.cssText='margin:0;right:auto;bottom:auto;left:'+x+'px;top:'+y+'px'
 }
 bar.onlostpointercapture=()=>bar.onpointermove=null
}
function celebrate(){
 if(matchMedia('(prefers-reduced-motion: reduce)').matches)return
 for(let i=0;i<38;i++){
  const bit=document.createElement('div')
  bit.className='spark'
  bit.style.cssText='top:-15px;left:'+Math.random()*100+'%;background:'+['#fa6933','#ffc639','#49b085','#597af1'][i%4]
  document.body.append(bit)
  bit.animate([{transform:'none'},{transform:'translate(55px,105vh) rotate(540deg)'}],900+Math.random()*1200).onfinish=()=>bit.remove()
 }
}
function syncDestination(form){
 form.elements.track.value=key||'India'
 const field=form.elements.interest.parentElement
 const options=Object.keys(data?.countries||{})
 const destination=document.createElement('select')
 destination.name='interest'
 destination.add(new Option('Undecided',''))
 options.forEach(name=>destination.add(new Option(name,name)))
 destination.value=options.includes(country)?country:''
 const course=form.elements.interest
 let abroadLevel=form.elements.level.value
 course.onchange=()=>form.elements.level.value=course.value==='MBA'?'Postgraduate':'Undergraduate'
 function updateField(){
  const abroad=form.elements.track.value==='Abroad'
  if(abroad)form.elements.level.value=abroadLevel
  else{
   abroadLevel=form.elements.level.value
   course.onchange()
  }
  form.previousElementSibling.textContent=abroad?'Free 1-to-1 counselling':'Request counselling'
  field.replaceChildren(abroad?'Study destination (optional)':'Course',abroad?destination:course)
 }
 form.elements.track.onchange=updateField
 updateField()
}
function leadForm(assisted=false,j,k){
 const india=key==='India'
 if(india){
  j??=Array.from(document.querySelectorAll('#cards button')).findIndex(b=>b.ariaPressed==='true')
  k??=Array.from(document.querySelectorAll('#topics button')).findIndex(b=>b.ariaPressed==='true')
 }
 const mode=india?'india-'+j+'-'+k:assisted?'application':'counselling'
 const existing=$('#detail form')
 if(existing?.dataset.mode===mode && existing.dataset.destination===(key==='Abroad'?country:'India'))return show()
 $('#detail').innerHTML=`<h2>${assisted?"Request application help":"Request counselling"}</h2>
 <form>
 <label>Full name<input name="name" autocomplete="name" minlength="2" maxlength="80" required></label>
 <label>Email<input name="email" type="email" autocomplete="email" maxlength="254" required></label>
 <label>Phone number<input name="phone" type="tel" autocomplete="tel" placeholder="+91 98765 43210" required maxlength="24"></label>
 <label>Where would you like to study?<select name="track"><option>India</option><option>Abroad</option></select></label>
 <label>Study level<select name="level"><option>Undergraduate</option><option>Postgraduate</option><option>Doctorate</option><option>Undecided</option></select></label>
 <label>Course<select name="interest"><option>Engineering</option><option>Medical</option><option>MBA</option></select></label>
 <label><input type="checkbox" name="consent" value="yes" required> I agree that AdmitAtlas may store my details and contact me by phone or email about counselling.</label>
 <small><a class="policy" href="/privacy-policy/" target="_blank">Privacy Policy</a> · <a class="policy" href="/terms/" target="_blank">Terms of Service</a></small>
 <output role="status"></output><button class="primary">Send request →</button></form>`
 const form=$('#detail form')
 form.dataset.mode=mode
 form.dataset.destination=key==='Abroad'?country:'India'
 syncDestination(form)
 if(india){
  form.elements.track.parentElement.hidden=true
  form.elements.interest.parentElement.outerHTML=`<label>Course<select name="programme"><option>Engineering</option><option>Medical</option><option>MBA</option></select></label>
  <label>Help needed<select name="service"><option>Admission consultancy</option><option>Management quota</option><option>Fees and documents</option></select></label>
  <label>Preferred state or city (optional)<input name="region" maxlength="45"></label>`
  form.elements.programme.selectedIndex=Math.max(0,j)
  form.elements.service.selectedIndex=Math.max(0,k)
  form.elements.programme.onchange=()=>form.elements.level.value=form.elements.programme.value==='MBA'?'Postgraduate':'Undergraduate'
  form.elements.programme.onchange()
 }
 if(assisted){
  form.previousElementSibling.textContent="Request application help"
  form.elements.track.parentElement.hidden=true
  form.elements.interest.parentElement.outerHTML=`<label>Destination<input name="interest" readonly value="${country}"></label>
  <label>Course or subject<input name="course" minlength="2" maxlength="120" required></label>
  <label>University (optional)<input name="institution" maxlength="120"></label>
  <label>Preferred intake (optional)<input name="intake" placeholder="September 2027" maxlength="50"></label>`
  form.elements.consent.nextSibling.textContent=' I agree that AdmitAtlas may store my details, contact me and prepare my application. I’ll review it before authorising any submission.'
  form.querySelector('button').textContent='Request application help →'
 }
 show()
 form.onsubmit=async e=>{
  e.preventDefault()
  const payload=Object.fromEntries(new FormData(form))
  if(india){
   payload.interest=[payload.programme,payload.service,payload.region].filter(Boolean).join(' · ')
   delete payload.programme
   delete payload.service
   delete payload.region
  }
  payload.phone=payload.phone.replace(/[ ()-]/g,'')
  const status=form.querySelector('output'), btn=form.querySelector('button')
  btn.disabled=true
  status.textContent='Saving…'
  try{
   const response=await fetch(assisted?'/api/application-requests':'/api/leads',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})
   if(response.status===422){status.textContent='Check your name, email and phone number (7–15 digits, optional leading +).';return}
   if(!response.ok)throw Error()
   if(!form.isConnected)return
   $('#detail').innerHTML=assisted?'<h2>✓ Application help requested</h2><p>We saved your request. No application has been submitted to a university.</p><button onclick="modal.close()">Back to guides</button>':'<h2>✓ Request saved</h2><p>'+(payload.track==='Abroad'?'Your free 1-to-1 counselling request is saved.':'Your counselling request is saved.')+' Your appointment time is still to be confirmed.</p><button onclick="modal.close()">Back to exploring</button>'
   centre()
   celebrate()
  }catch{status.textContent='Could not save your request. Please try again.'}
  finally{btn.disabled=false}
 }
}
$('#contact').onclick=()=>leadForm()

const guides=$('main'), desk=$('#desk'), resume=$('#resume'), expand=$('#expandGuide')
let guideScroll=0
function sizeGuides(full){
 guides.classList.toggle('full',full)
 expand.textContent=full?'❐':'□'
 expand.title=full?'Restore size':'Maximise guides'
 expand.setAttribute('aria-label',expand.title)
}
function desktop(minimised){
 guideScroll=window.scrollY
 guides.hidden=true
 resume.hidden=!minimised
 resume.textContent='▣  Resume '+tabs[key==='Abroad'?1:0].textContent.trim()
 if(!minimised)sizeGuides(false)
 window.scrollTo(0,0)
 ;(minimised?resume:desk.querySelector('button')).focus({preventScroll:true})
}
function openGuides(index){
 resume.hidden=true
 guides.hidden=false
 if(index!==undefined && data)render(index)
 window.scrollTo(0,index===undefined?guideScroll:0)
 tabs[key==='Abroad'?1:0].focus({preventScroll:true})
}
$('#hideGuide').onclick=()=>desktop(true)
$('#exitGuide').onclick=()=>desktop(false)
expand.onclick=()=>sizeGuides(!guides.classList.contains('full'))
resume.onclick=()=>openGuides()
desk.querySelectorAll('[data-tab]').forEach(button=>{
 button.onclick=()=>openGuides(Number(button.dataset.tab))
})

$('#request').onclick=()=>leadForm()

const papers=document.querySelectorAll('[data-paper]')
function wallpaper(value){
 document.body.dataset.wall=value
 document.body.classList.toggle("scenic",["lake","twilight","blossom"].includes(value))
 papers.forEach(button=>button.setAttribute('aria-pressed',button.dataset.paper===value))
}
wallpaper(localStorage.getItem('questWallpaper')||'paper')
papers.forEach(button=>button.onclick=()=>{
 wallpaper(button.dataset.paper)
 localStorage.setItem('questWallpaper',button.dataset.paper)
 $('#papers').hidePopover()
})

const toolbar=$('header')
new ResizeObserver(()=>{
 document.body.style.setProperty('--toolbar-height',toolbar.offsetHeight+'px')
}).observe(toolbar)
