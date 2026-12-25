let country=localStorage.getItem('questDestination')
function selectCountry(name){
 country=name
 localStorage.setItem('questDestination',name)
 const first=data.Abroad[0]
 rows=[first,...data.countries[name].map((topics,i)=>[
  ...data.Abroad[i+1].slice(0,2),
  name+' · '+(i?'Applications':'Course selection'),
  topics
 ])]
 done=JSON.parse(localStorage.getItem(progressKey())||'[false,false,false]')
 progress()
}
function progressKey(){
 return key==='Abroad'?'questAbroad:'+country:'questIndiaProgrammes'
}

const resources = {
 Germany: [["DAAD international programme search", "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/"], ["uni-assist application steps", "https://www.uni-assist.de/en/how-to-apply/"]],
 Dubai: [["KHDA university directory", "https://web.khda.gov.ae/en/Education-Directory/Higher-Education"], ["Find your Dubai admissions office through KHDA", "https://web.khda.gov.ae/en/Education-Directory/Higher-Education"]],
 'United States': [
  ['Research US study options','https://educationusa.state.gov/educationusa.state.gov/your-5-steps-us-study/research-your-options.html'],
  ['US application guide','https://educationusa.state.gov/educationusa.state.gov/your-5-steps-us-study/complete-your-application.html']
 ],
 'United Kingdom': [
  ['Choosing a UK course with UCAS','https://www.ucas.com/applying/you-apply/what-and-where-study/choosing-course'],
  ['UK application deadlines','https://www.ucas.com/applying/applying-to-university/dates-and-deadlines-for-uni-applications']
 ],
 Canada: [
  ['Find programmes and costs in Canada','https://www.educanada.ca/programs-programmes/index.aspx?lang=eng'],
  ['Applying to schools in Canada','https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/study-permit/prepare.html']
 ],
 Australia: [
  ['Find courses in Australia','https://www.studyaustralia.gov.au/en/plan-your-studies/find-a-course'],
  ['How to apply in Australia','https://www.studyaustralia.gov.au/en/plan-your-studies/how-to-apply-to-study']
 ],
 Ireland: [
  ['Explore institutions in Ireland','https://www.educationinireland.com/en/where-can-i-study-in-ireland'],
  ['How to apply in Ireland','https://www.educationinireland.com/en/plan-your-study-abroad/the-application-process']
 ],
 'New Zealand': [
  ['Find courses in New Zealand','https://www.nzqa.govt.nz/qualifications/courses/index.do'],
  ['New Zealand university entry requirements','https://www.universitiesnz.ac.nz/international-students/am-i-eligible']
 ]
}
