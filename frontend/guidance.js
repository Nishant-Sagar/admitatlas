const indiaActions = [
 ['Send your entrance exam, rank, preferred branches and annual fee limit. Tell us whether you would prioritise your branch or your campus if you had to choose.',
  'Ask for the current notice for your exact branch. Confirm the application portal, deadline and official fee in writing before paying.',
  'Request an itemised fee schedule. Check whether a seat acceptance payment counts towards tuition and record the last date to withdraw.'],
 ['Share your NEET UG rank, domicile, course preference and maximum annual tuition. Make separate registration reminders for MCC and your chosen states.',
  'Open your target state’s current prospectus and seat matrix. Check the seat category, eligibility and fee for each college. Pay only through authorised channels against a receipt.',
  'List the amount due at allotment and the balance due at reporting separately. Confirm the reporting venue and which originals you must bring.'],
 ['Share your graduation percentage, exam scores, preferred specialisation and city. Note interview dates alongside application deadlines.',
  'Ask for the current intake notice, required test and merit list publication date. Confirm whether the institute needs a separate form after state registration.',
  'Check whether the quoted fee covers every semester. Ask which costs are refundable if you take another offer.']
]
const destinationActions = [
  'Find a thesis adviser whose research matches your question, or list the advanced courses you want to take in the professional degree.',
  'Check the exact course code for the placement option. Ask what happens to your degree length and fee if you cannot secure a placement.',
  'Ask whether co-op is included in admission or requires a separate application. Compare the same course with and without work terms.',
  'Find the campus address for your chosen intake. Check a weekday commute from a rental you could afford to the lab or placement site.',
  'Read two recent dissertation titles from the department. Ask who could supervise a similar project and when a supervisor is assigned.',
  'Map each required subject to the semester it runs. Check whether starting midyear would delay a prerequisite or your graduation.',
  'Check the teaching language of each compulsory module and save the admissions route for your intake.',
  'Use the Dubai campus address to compare commute times from two housing options.'
]
function nextAction(abroad,j,k,action){
 const text=abroad?(j===0?destinationActions[k]:action):indiaActions[j][k]
 return `<div class="next-action"><strong>What to do next</strong><p>${text}</p></div>`
}

const budgetNotes={
 AED:'Use the Dubai campus fee schedule. If your deposit counts towards tuition, include it only once.',
 NZD:'If your university lists a fee per credit, multiply it by your first-year credits. For weekly rent, multiply by the weeks on the lease and divide by 12 to get a monthly average.',
 USD:'Use the international tuition figure for both semesters. If you use a campus meal plan, include only food outside the plan in your monthly spending.',
 GBP:'Check how many weeks your accommodation contract covers. Include summer rent separately if you plan to stay after the contract ends.',
 CAD:'Add the fees for each term you will attend. Include co-op fees where applicable and leave unconfirmed placement earnings out of your funding.',
 AUD:'Check whether tuition is quoted per unit or per year. Include health cover and placement travel once, even if they appear on multiple estimates.',
 EUR:'Use the international fee for your programme. Include utilities if your rent excludes them. Keep a refundable housing deposit separate from annual expenses.'
}
const drafts = {}
function budget(box,code){
 const destination=country
 const labels=['First-year tuition','Rent per month','Food, bills & travel per month','Annual extras & one-off costs','Confirmed scholarships']
 box.innerHTML=`<h3>First-year budget · ${code}</h3>
 <p>${budgetNotes[code]}</p>
 <p>Use your offer and housing quote. Divide total rent for the year by 12, even for a shorter lease. Include flights, insurance and supplies in extras. Enter 0 for any cost already covered.</p>
 <div class="expenses">${labels.map((text,i)=>`<label>${text}<input type="number" inputmode="decimal" min="0" step="any" value="${i===4?0:''}"></label>`).join('')}</div>
 <output aria-live="polite"></output>
 <details><summary>How the total works</summary><p>Tuition + 12 × (rent + other monthly spending) + extras − confirmed scholarships. Enter zero for any item already included elsewhere. Keep refundable deposits aside for move-in day.</p></details>`
 const inputs=[...box.querySelectorAll('input')]
 if(drafts[destination])inputs.forEach((el,i)=>el.value=drafts[destination][i])
 const total=box.querySelector('output')
 const money=(n,c)=>n.toLocaleString(c==='INR'?'en-IN':'en-GB',{style:'currency',currency:c,currencyDisplay:'code'})
 function calculate(){
  if(inputs.some(el=>!el.validity.valid||el.value==='')){
   total.textContent='Enter zero or a positive amount in each field.'
   return
  }
  const [fees,rent,food,extras,aid]=inputs.map(el=>el.valueAsNumber)
  const cost=fees+12*(rent+food)+extras-aid
  total.textContent=cost<0?'Funding exceeds expenses. Check the scholarship amount.':
   'Estimated first-year cost after scholarships · '+money(cost,code)+(box.rate?' ≈ '+money(cost*box.rate,'INR'):'')
 }
 box.oninput=()=>{drafts[destination]=inputs.map(el=>el.value);calculate()}
 box.refresh=calculate
 calculate()
}
