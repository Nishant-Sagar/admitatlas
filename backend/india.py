jee = ["JEE Main · National Testing Agency", "https://jeemain.nta.nic.in/"]
advanced = ["JEE Advanced · Official portal", "https://jeeadv.ac.in/"]
josaa = ["JoSAA · Seat allocation", "https://josaa.nic.in/"]
certificates = ["JoSAA · Certificate formats", "https://josaa.nic.in/document-category/certificate-formats/"]
rules = ["JoSAA · Seat acceptance and payment rules", "https://josaa.nic.in/information-bulletin/"]
acpc = ["Gujarat · ACPC engineering guidelines", "https://gujacpc.admissions.nic.in/guidelines-be_b-tech/"]
tnea = ["Tamil Nadu · TNEA counselling", "https://www.tneaonline.org/"]
neet = ["NEET UG · National Testing Agency", "https://neet.nta.nic.in/"]
mcc = ["MCC · Undergraduate counselling", "https://mcc.nic.in/ug-medical-counselling/"]
bulletin = ["MCC · 2026 UG counselling bulletin", "https://mcc.nic.in/document/revised-ug-counselling-2026-information-bulletin-dated-20-08-2026/"]
tn_med = ["Tamil Nadu · Medical Selection Committee", "https://tnmedicalselection.net/"]
gj_med = ["Gujarat · Medical UG admissions", "https://www.medadmgujarat.org/ug/home.aspx"]
mah = ["Maharashtra · State CET Cell", "https://cetcell.mahacet.org/"]
cat = ["CAT · Official IIM portal", "https://iimcat.ac.in/"]
cmat = ["CMAT · National Testing Agency", "https://cmat.nta.nic.in/"]
aid = ["IIM Bangalore · PGP financial aid and scholarships", "https://www.iimb.ac.in/programmes/pgp/financial-aid-scholarships"]
guj_mba = ["Gujarat · ACPC MBA admission rules", "https://gujacpc.admissions.nic.in/instructions-guidelines-mba-mca/"]
tancet = ["Tamil Nadu · TANCET at Anna University", "https://tancet.annauniv.edu/"]

eng_states = [mah, tnea, acpc]
med_states = [tn_med, gj_med, mah]
mba_states = [mah, guj_mba, tancet]

guides = [
    ["⚙️", "Engineering", "Engineering · BE / BTech", [
        ["Admission consultancy", "We help you compare branches and campuses against your Class 12 subjects, entrance rank and budget. We separate JoSAA choices from state counselling and private university applications so you know where to register for each college.", [jee, advanced, josaa], eng_states],
        ["Management quota", "Some private engineering colleges offer institution-level seats under state rules. We check the published branch-wise intake, qualifying subjects, accepted exams and merit procedure. JoSAA does not allocate management-quota seats.", eng_states, [jee, advanced, josaa]],
        ["Fees & documents", "Bring Class 10 and 12 marksheets, applicable entrance scorecards and identity proof. Check whether domicile, category or migration documents apply. Compare tuition, lab fees, hostel and transport for the full degree.", [certificates, rules], eng_states]
    ]],
    ["🩺", "Medical", "Medical · MBBS / BDS", [
        ["Admission consultancy", "We use your NEET UG rank, preferred states and budget to shortlist MBBS or BDS colleges. We help you identify which choices require MCC registration, including deemed university seats, and which use a state counselling portal.", [neet, mcc], med_states],
        ["Management quota", "You must qualify NEET UG for MBBS or BDS, including management seats. Where a state offers this category, apply through the designated counselling authority. A college or consultant cannot bypass counselling or guarantee an allotment.", med_states, [neet, mcc]],
        ["Fees & documents", "Keep your NEET UG admit card and scorecard, school certificates and ID ready. Check the official reporting list for additional certificates and originals. Review tuition, hostel charges, security deposits, service bonds and withdrawal rules before locking choices.", [bulletin, mcc], med_states]
    ]],
    ["💼", "MBA", "MBA · Business schools", [
        ["Admission consultancy", "We match your bachelor’s results, entrance scores and career goals to MBA programmes. For the Common Admission Test (CAT), use the IIM portal to check eligibility, register and access your scorecard. We help you check which schools accept CAT, CMAT or state exams and track separate college application deadlines.", [cat, cmat], mba_states],
        ["Management quota", "Some private MBA programmes have institution-level seats. We check whether the specific programme offers them, how candidates are ranked and whether state registration or an entrance score is required. Check the current state and college notices for seat availability. CAT is an entrance exam and does not provide a management-quota seat.", mba_states, [cat, cmat]],
        ["Fees & documents", "Prepare semester marksheets, degree or provisional certificate, applicable test scores and any requested work experience letters. Compare total tuition, accommodation, travel and compulsory programme charges across your shortlisted schools.", [aid, cat, cmat], mba_states]
    ]]
]
