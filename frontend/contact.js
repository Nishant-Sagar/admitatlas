const form=document.querySelector('#support')
form.onsubmit=async event=>{
 event.preventDefault()
 const button=form.querySelector('button'),status=form.querySelector('output')
 button.disabled=true
 status.textContent='Sending…'
 try{
  const response=await fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(form)))})
  if(response.status===422){status.textContent='Check your name, email and message. Include at least 10 characters in your message.';return}
  if(!response.ok)throw Error()
  form.reset()
  status.textContent='Message received. Your request is saved for the AdmitAtlas team to review.'
 }catch{status.textContent='Could not confirm receipt. Please try again.'}
 finally{button.disabled=false}
}
