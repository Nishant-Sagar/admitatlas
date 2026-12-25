const searchBox=document.querySelector('#search')
const groups=document.querySelectorAll('aside details')
function filterPosts(){
 const query=searchBox.value.trim().toLowerCase()
 let count=0
 for(const group of groups){
  let matches=0
  for(const link of group.querySelectorAll('a')){
   const text=group.querySelector('summary').textContent+' '+link.textContent
   link.hidden=!text.toLowerCase().includes(query)
   if(!link.hidden)matches++
  }
  group.hidden=!matches
  group.open=!!query||innerWidth>760||!!group.querySelector('[aria-current]')
  count+=matches
 }
 document.querySelector('aside p').hidden=!!count
}
searchBox.oninput=filterPosts
filterPosts()
