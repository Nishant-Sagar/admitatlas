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

ranks = ["JoSAA · 2026 opening and closing ranks", "https://josaa.nic.in/document/opening-and-closing-ranks-2026/"]
eng_states = [mah, tnea, acpc]
med_states = [tn_med, gj_med, mah]
mba_states = [mah, guj_mba, tancet]

guides = [
    ["⚙️", "Engineering", "Engineering · BE / BTech", [
        ["Admission consultancy", "For IIT choices, start with JEE Advanced. For NITs, use JEE Main and check JoSAA eligibility. List state counselling and private university applications separately. When reading previous JoSAA ranks, match the institute, branch, round, quota, seat category and gender pool. A previous closing rank is a comparison point, never a promised seat.", [jee, advanced, josaa, ranks], eng_states],
        ["Management quota", "Some private engineering colleges offer institution-level seats under state rules. Find the branch and seat category in the state or institute notice. Check who accepts applications, how the merit list is prepared and where vacancies are published. A vacant seat after a counselling round may have different rules from an institutional seat. JoSAA does not allocate management-quota seats.", eng_states, [jee, advanced, josaa]],
        ["Fees & documents", "Bring Class 10 and 12 marksheets, applicable entrance scorecards and identity proof. Check whether domicile, category or migration documents apply. Compare tuition, lab fees, hostel and transport for the full degree.", [certificates, rules], eng_states]
    ]],
    ["🩺", "Medical", "Medical · MBBS / BDS", [
        ["Admission consultancy", "Start with your NEET UG result. For MBBS or BDS, look up All India Quota and deemed university choices on the MCC portal. Use the relevant state portal for state quota seats. For each seat, record the counselling authority, domicile conditions, registration deadline and choice-locking time. Register separately for each process you intend to use.", [neet, mcc], med_states],
        ["Management quota", "You must qualify NEET UG for MBBS or BDS, including management seats. Where a state offers this category, apply through the designated counselling authority. A college or consultant cannot bypass counselling or guarantee an allotment.", med_states, [neet, mcc]],
        ["Fees & documents", "Keep your NEET UG admit card and scorecard, school certificates and ID ready. Check the official reporting list for additional certificates and originals. Review tuition, hostel charges, security deposits, service bonds and withdrawal rules before locking choices.", [bulletin, mcc], med_states]
    ]],
    ["💼", "MBA", "MBA · Business schools", [
        ["Admission consultancy", "Create one row per MBA programme with the accepted test, application deadline and interview stage. For the Common Admission Test (CAT), use the IIM portal to check eligibility, register and access your scorecard. If a school accepts CMAT but closes applications before results, ask whether you can enter a registration number first and update the score later.", [cat, cmat], mba_states],
        ["Management quota", "Some private MBA programmes have institution-level seats. Match the exact MBA programme code to the state seat matrix. Find the institutional application form, eligibility rule, merit list and objection deadline in the college notice. If the programme is absent from the list, ask the admissions office for the governing notification before paying. CAT is an entrance exam and does not provide a management-quota seat.", mba_states, [cat, cmat]],
        ["Fees & documents", "Prepare semester marksheets, degree or provisional certificate, applicable test scores and any requested work experience letters. Check what the published fee includes. For example, IIM Bangalore lists hostel room rent among its PGP fee components. Check mess charges separately and avoid adding the same room rent twice.", [aid, cat, cmat], mba_states]
    ]]
]
