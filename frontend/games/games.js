const quizzes=[
 ['Warm-up','Easy',[
 ['Which planet is called the Red Planet?','Mars','Venus','Mercury','Jupiter'],
 ['How many sides does a hexagon have?','6','5','7','8'],
 ['Which organ pumps blood?','Heart','Lung','Liver','Kidney'],
 ['What is half of 90?','45','40','50','35'],
 ['Which ocean is the largest?','Pacific','Atlantic','Indian','Arctic']]],
 ['World tour','Easy +',[
 ['Which city is the capital of Australia?','Canberra','Sydney','Perth','Melbourne'],
 ['Which country uses the yen?','Japan','China','Thailand','Vietnam'],
 ['Which river flows through Paris?','Seine','Danube','Thames','Rhine'],
 ['Which continent contains the Andes?','South America','Asia','Africa','Europe'],
 ['Which Indian state is home to Hampi?','Karnataka','Kerala','Odisha','Goa']]],
 ['Science lab','Medium',[
 ['Which element has the symbol K?','Potassium','Krypton','Calcium','Cobalt'],
 ['What is the SI unit of force?','Newton','Watt','Pascal','Joule'],
 ['Which cells carry oxygen in human blood?','Red blood cells','Platelets','Neurons','White blood cells'],
 ['Which planet has the shortest year?','Mercury','Venus','Mars','Earth'],
 ['What is the approximate pH of pure water at 25°C?','7','5','9','12']]],
 ['Number crunch','Tricky',[
 ['What is 15% of 360?','54','45','48','60'],
 ['A train covers 150 km in 2.5 hours. Average speed in km/h?','60','75','50','65'],
 ['Which number is prime?','97','91','87','99'],
 ['If 3x + 7 = 34, what is x²?','81','9','64','100'],
 ['How many diagonals does a hexagon have?','9','6','12','15']]],
 ['Logic summit','Hard',[
 ['Two fair dice are rolled. Chance of a sum of 8?','5/36','1/6','7/36','1/9'],
 ['How many distinct arrangements of LEVEL are there?','30','60','120','20'],
 ['A price rises 20% then falls 20%. Net change?','4% decrease','No change','4% increase','8% decrease'],
 ['What is the smaller angle between clock hands at 3:15?','7.5°','0°','15°','22.5°'],
 ['In a group of 12, every pair shakes hands once. Total handshakes?','66','72','132','60']]]
]
const view=document.querySelector('#view'),path=document.querySelector('#path')
const save=(key,v)=>localStorage.setItem('games:'+key,v)
const get=key=>localStorage.getItem('games:'+key)
const button=(text,fn)=>{const b=document.createElement('button');b.textContent=text;b.onclick=fn;return b}
function shuffle(a){
 for(let i=a.length-1;i>0;i--){
 const j=Math.floor(Math.random()*(i+1))
 ;[a[i],a[j]]=[a[j],a[i]]
 }
 return a
}
function screen(title,html){
 path.textContent=title
 view.innerHTML=html
 window.scrollTo(0,0)
}
const levels=['Easy','Medium','Hard']
function menu(){
 screen('10 games','<h1>Take a study break.</h1><p>Pick a quick challenge. Scores and Sudoku boards stay on this device.</p>')
 function group(title,items,play){
 const h=document.createElement('h2');h.textContent=title
 const grid=document.createElement('div');grid.className=items.length===5?'tiles':'tiles short'
 items.forEach(([icon,name,info],i)=>{
 const b=button('',()=>play(i))
 b.innerHTML=`<b>${icon}</b>${name}<small>${info}</small>`
 grid.append(b)
 })
 view.append(h,grid)
 }
 group('Quizzes · 5 questions each',quizzes.map(([name,d],i)=>[['🌱','🌏','🔬','🧮','🏔️'][i],name,d+(get('q'+i)!==null?' · '+get('q'+i)+'/5':'')]),i=>go('quiz/'+slug(quizzes[i][0])))
 group('Sudoku · 9 × 9',levels.map((name,i)=>['▦',name,get('s'+i)===puzzles[i][1]?'Solved ✓':get('s'+i)?'Resume':'Start puzzle']),i=>go('sudoku/'+slug(levels[i])))
 group('Quick games',[['🍓','Pair finder','Match eight pairs'],['⚡','Number rush','Tap 1 to 16 in order']],i=>go(quickGames[i]))
}
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-')
const quickGames=['pair-finder','number-rush']
function go(route){
 const url=location.pathname+(route?'#'+route:'')
 if(url!==location.pathname+location.hash)history.pushState(null,'',url)
 openRoute()
}
function openRoute(){
 const [game,name]=location.hash.slice(1).split('/')
 const q=quizzes.findIndex(quiz=>slug(quiz[0])===name),s=levels.findIndex(level=>slug(level)===name)
 if(game==='quiz'&&q>=0)quiz(q)
 else if(game==='sudoku'&&s>=0)sudoku(s)
 else if(quickGames.includes(game))quick(quickGames.indexOf(game))
 else menu()
}
window.addEventListener('popstate',openRoute)
document.querySelector('#home').onclick=()=>go('')
function quiz(i){
 const [name,d,questions]=quizzes[i]
 let n=0,score=0
 function ask(){
 const [q,...options]=questions[n],answer=options[0]
 screen(name,`<small>${d} · Question ${n+1} of 5</small><h2>${q}</h2><div class="choices"></div><p role="status"></p>`)
 const choices=view.querySelector('.choices')
 for(const option of shuffle(options)){
 const b=button(option,()=>{
 for(const c of choices.children){c.disabled=true;if(c.textContent===answer)c.className='good'}
 if(option===answer)score++
 else b.className='bad'
 view.querySelector('p').textContent=option===answer?'Correct!':'Correct answer · '+answer
 const next=button(n===4?'See score':'Next question →',()=>{
 if(++n<5)return ask()
 const best=Math.max(score,Number(get('q'+i)))
 save('q'+i,best)
 screen(name,`<h1>${score} / 5</h1><p>Personal best · ${best} / 5</p>`)
 view.append(button('Try again',()=>quiz(i)),button('All games',()=>go('')))
 })
 view.append(next);next.focus()
 })
 choices.append(b)
 }
 }
 ask()
}
function sudoku(i){
 const [start,solution]=puzzles[i],key='s'+i
 screen('Sudoku · '+levels[i],'<h1>Sudoku</h1><p>Use 1–9 once in each row, column and 3 × 3 box. Fill the white squares.</p><div id="grid"></div><div class="row"></div><p id="status" role="status"></p>')
 const grid=view.querySelector('#grid'),status=view.querySelector('#status')
 const cells=[...(get(key)||start)].map((v,j)=>{
 const el=document.createElement('input')
 el.inputMode='numeric';el.maxLength=1;el.disabled=start[j]!=='0'
 el.setAttribute('aria-label',`Row ${Math.floor(j/9)+1}, column ${j%9+1}`)
 el.value=v==='0'?'':v
 el.onfocus=()=>el.select()
 el.oninput=()=>{el.value=el.value.replace(/[^1-9]/g,'');el.className='';update()}
 grid.append(el);return el
 })
 function update(){
 const value=cells.map(c=>c.value||'0').join('')
 save(key,value)
 status.textContent=value===solution?'Solved! Every square is correct.':value.includes('0')?value.split('0').length-1+' squares left':'Check your entries.'
 }
 view.querySelector('.row').append(button('Check',()=>{
 let errors=0
 cells.forEach((c,j)=>{const bad=!!c.value&&c.value!==solution[j];c.classList.toggle('bad',bad);if(bad)errors++})
 update()
 if(errors)status.textContent=errors+' incorrect · highlighted in peach'
 else if(get(key)!==solution)status.textContent='Correct so far!'
 }),button('Hint',()=>{
 const j=cells.findIndex((c,j)=>c.value!==solution[j])
 if(j>=0){cells[j].value=solution[j];cells[j].className='';cells[j].focus();update()}
 }),button('Reset',()=>{if(confirm('Clear this puzzle?')){save(key,start);sudoku(i)}}))
 update()
}
function quick(speed){
 screen('Quick games',`<h1>${speed?'Number rush':'Pair finder'}</h1><p id="status" role="status">${speed?'Tap 1 to start, then tap in order to 16.':'Find matching fruit in as few turns as possible.'}</p><div class="board"></div>`)
 const board=view.querySelector('.board'),status=view.querySelector('#status')
 let first,locked=false,turns=0,count=0,start
 const fruit=['🍎','🍇','🍋','🍑','🥝','🍒','🍉','🍓']
 function finish(result){
 const key=speed?'time':'turns',best=Math.min(result,Number(get(key))||Infinity)
 save(key,best)
 status.textContent='Finished! '+result+' · Best '+best+(speed?' seconds':' turns')
 }
 for(const v of shuffle(speed?Array.from({length:16},(_,i)=>i+1):fruit.concat(fruit))){
 const b=button(speed?v:'?',()=>{
 if(speed){
 if(v!==count+1){status.textContent='Find '+(count+1);return}
 if(!count)start=performance.now()
 b.disabled=true
 if(++count===16)finish(Number(((performance.now()-start)/1000).toFixed(2)))
 else status.textContent='Next · '+(count+1)
 return
 }
 if(locked||first===b)return
 b.textContent=v
 if(!first){first=b;return}
 turns++;status.textContent='Turns · '+turns
 const previous=first;first=null
 if(previous.textContent===v){
 previous.disabled=b.disabled=true
 if(++count===8)finish(turns)
 }else{
 locked=true;setTimeout(()=>{previous.textContent=b.textContent='?';locked=false},700)
 }
 })
 board.append(b)
 }
 view.append(button('Shuffle & restart',()=>quick(speed)))
}
openRoute()
