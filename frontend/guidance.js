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
const abroadActions = [
 ['Compare two colleges offering the same major. Ask whether you enter the major immediately or must apply again after first year.',
  'Check the exact course code for the placement option. Ask what happens to your degree length and fee if you cannot secure a placement.',
  'Ask whether co-op is included in admission or requires a separate application. Compare the same course with and without work terms.',
  'Find the campus address for your chosen intake. Check a weekday commute from a rental you could afford to the lab or placement site.',
  'Read two recent dissertation titles from the department. Ask who could supervise a similar project and when a supervisor is assigned.',
  'Map each required subject to the semester it runs. Check whether starting midyear would delay a prerequisite or your graduation.'],
 ['Make a side-by-side list of required modules, optional modules and assessments. If you want a software role, for example, compare how much code you would write in a team project versus a theory exam.',
  'Record the minimum overall mark, required subjects and language scores in separate rows. Check each language skill individually. A strong overall result can still leave one skill below the published minimum.'],
 ['Save the programme code, intake, application portal and deadline with its time zone. Set a reminder a week earlier for documents that depend on someone else.',
  'Label each file with your name and document type. Check file limits and whether your referee or previous institution must send anything directly. Save the submission receipt.',
  'List each outstanding condition beside its evidence and due date. Check the deposit refund deadline before paying. Ask for written clarification if two dates conflict.']
]
function nextAction(abroad,j,k){
 const text=(abroad?abroadActions:indiaActions)[j][k]
 return `<div class="next-action"><strong>What to do next</strong><p>${text}</p></div>`
}

const budgetNotes={
 NZD:'If your university lists a fee per credit, multiply it by your first-year credits. For weekly rent, multiply by the weeks on the lease and divide by 12 to get a monthly average.',
 USD:'Use the international tuition figure for both semesters. If you use a campus meal plan, include only food outside the plan in your monthly spending.',
 GBP:'Check how many weeks your accommodation contract covers. Include summer rent separately if you plan to stay after the contract ends.',
 CAD:'Add the fees for each term you will attend. Include co-op fees where applicable and leave unconfirmed placement earnings out of your funding.',
 AUD:'Check whether tuition is quoted per unit or per year. Include health cover and placement travel once, even if they appear on multiple estimates.',
 EUR:'Use the international fee for your programme. Include utilities if your rent excludes them. Keep a refundable housing deposit separate from annual expenses.'
}
const examples={
 NZD:[30000,1200,600,2000,3000], USD:[28000,1100,550,2500,4000],
 CAD:[25000,1000,500,2000,2500], GBP:[18000,800,400,1500,2000],
 AUD:[32000,1300,650,2500,3000], EUR:[16000,900,450,1500,2000]
}
const drafts = {}
function budget(box,code){
 const labels=['First-year tuition','Rent per month','Food, bills & travel per month','Annual extras & one-off costs','Confirmed scholarships']
 box.innerHTML=`<h3>First-year budget · ${code}</h3>
 <p>${budgetNotes[code]}</p>
 <p>These are fictional examples. Replace them with your university fees and housing quotes. Include insurance, flights and supplies in extras.</p>
 <div class="expenses">${labels.map((text,i)=>`<label>${text}<input type="number" inputmode="decimal" min="0" step="any" value="${examples[code][i]}"></label>`).join('')}</div>
 <output aria-live="polite"></output>
 <details><summary>How the total works</summary><p>Tuition + 12 × (rent + other monthly spending) + extras − confirmed scholarships. Enter zero for any item already included elsewhere. Keep refundable deposits aside for move-in day.</p></details>`
 const inputs=[...box.querySelectorAll('input')]
 if(drafts[code])inputs.forEach((el,i)=>el.value=drafts[code][i])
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
   'You need '+money(cost,code)+(box.rate?' ≈ '+money(cost*box.rate,'INR'):'')
 }
 box.oninput=()=>{drafts[code]=inputs.map(el=>el.value);calculate()}
 box.refresh=calculate
 calculate()
}
