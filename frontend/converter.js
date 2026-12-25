const currencies = {
 'United States':'USD','United Kingdom':'GBP',Canada:'CAD',
 Australia:'AUD',Germany:'EUR',Dubai:'AED',Ireland:'EUR','New Zealand':'NZD'
}

async function mountConverter(box, destination){
 const code=currencies[destination]
 box.innerHTML=`<h3>Currency calculator</h3>
 <div class="amounts">
 <label>${code}<input type="number" inputmode="decimal" min="0" step="any" value="1000" disabled></label>
 <span aria-hidden="true">⇄</span>
 <label>INR ₹<input type="number" inputmode="decimal" min="0" step="any" disabled></label>
 </div>
 <output>Loading reference rate…</output>`
 const [local,rupees]=box.querySelectorAll('input')
 const note=box.querySelector('output')
 try{
  const response=await fetch('/api/rates')
  if(!response.ok)throw Error()
  const {rates,date,fallback}=await response.json()
  const rate=rates[code]
  if(!(rate>0))throw Error()
  const planner=box.previousElementSibling
  planner.rate=rate
  planner.refresh()
  const info=`1 ${code} ≈ ₹${rate.toFixed(4)} · ${fallback?'Last saved ':''}${code==='AED'?'ECB USD rate ÷ 3.6725 (AED peg)':'ECB rate'}, ${date} · Fees excluded`
  function update(from,to,multiplier){
   const result=from.valueAsNumber*multiplier
   const invalid=!from.validity.valid || (from.value && !Number.isFinite(result))
   to.value=invalid||!from.value?'':result.toFixed(2)
   note.textContent=invalid?'Enter a valid amount of zero or more.':info
  }
  local.disabled=rupees.disabled=false
  local.oninput=()=>update(local,rupees,rate)
  rupees.oninput=()=>update(rupees,local,1/rate)
  local.oninput()
 }catch{
  note.innerHTML='Rates unavailable. <button>Retry</button>'
  note.querySelector('button').onclick=()=>mountConverter(box,destination)
 }
}
