# Department-wise clusters of crawled OMs

Input: data/om_text/_records.jsonl (4519 PDFs). Types kept: circular, notice, notification, office_memorandum, office_order. k chosen per department in 2..10: smallest k with cosine silhouette >= 0.95 x the best, smallest cluster >= 5.

| Department | PDFs | issuance type | Hindi-only | near-dup | clustered | k | silhouette |
|---|---|---|---|---|---|---|---|
| aicte | 120 | 116 | 0 | 2 | 114 | 7 | 0.032 |
| cbse | 267 | 259 | 79 | 6 | 174 | 10 | 0.201 |
| csir | 113 | 98 | 5 | 13 | 80 | 5 | 0.085 |
| dgft | 538 | 536 | 0 | 50 | 486 | 8 | 0.132 |
| doe | 868 | 855 | 7 | 137 | 711 | 8 | 0.146 |
| iacs | 797 | 64 | 0 | 2 | 62 | 2 | 0.08 |
| icar | 216 | 203 | 2 | 18 | 183 | 9 | 0.128 |
| icmr | 863 | 803 | 279 | 28 | 496 | 8 | 0.153 |
| irdai | 618 | 610 | 24 | 20 | 566 | 10 | 0.107 |
| kvs | 33 | 22 | 11 | 0 | 11 | 2 | 0.172 |
| ugc | 86 | 70 | 11 | 4 | 55 | 3 | 0.129 |

## AICTE

Silhouette by k (smallest cluster): k=2: 0.023 (51), k=3: 0.021 (19), k=4: 0.023 (12), k=5: 0.024 (4), k=6: 0.025 (8), k=7: 0.032 (8), k=8: 0.044 (4), k=9: 0.044 (4), k=10: 0.046 (2)

Chosen k = 7 on 114 documents.

**Cluster 0** (10 docs): skill, read, green, jan bhagidari, bhagidari, jan, framework, intelligence read
- Final Green Energy Skill Capacity Building Framework Read more about Final Green Energy Skill Capacity Building Framework
- Year of AI A Kumbh of Amrit Intelligence! Read more about Year of AI
- Participation of Students in KALANTAR-2026 Annual Art Festival-reg.

**Cluster 1** (22 docs): engineering, professional, technology, scholarship, doctoral, young, conference, research
- Extension of last date for submission of online applications under AICTE Post-Doctoral Fellowship (APDF) Scheme. |
- Admission of 10th Pass Working Professionals to the First Year of Diploma Programmes under the Working Professional Category – reg.
- Participation of Students in the Seva First Innovation Challenge (SFIC) under the Seva Sankalp Abhiyan- reg.

**Cluster 2** (14 docs): persons, disabilities, persons disabilities, guidelines, court, supreme court, supreme, ble supreme
- [file] Revised Academic Calendar 2026 27
- Compliance of Order dated 11.03.2026 of the Hon'ble Supreme Court in Suo Moto Writ Petition (Civil) No. 1/2026-reg.
- Adoption of CVC Guidelines by AICTE regarding Procurement of Goods, Services, Works and Consultancy Manual etc.

**Cluster 3** (18 docs): prime, internship, prime minister, minister, education institutions, panch, pran, panch pran
- Special Campaign 6.0 – Pendency Identification/
- Safeguarding the admission prospects of CBSE Class XII students seeking admission to Higher Education for the Academic Session 2026-27-reg.
- Submission of Government Building Details under PM-Surya Ghar Scheme-reg.

**Cluster 4** (10 docs): process handbook, handbook, process, aph, handbook aph, nomenclature, course, course nomenclature
- Ensuring Compliance with Norms of AICTE & The Emblems and Names (Prevention of Improper Use) Act, 1950—Removal of the words "India", "Indian
- Submission of proposals regarding new Course (s) Nomenclature for inclusion in the Approval Process Handbook (APH) 2027-28 – reg.
- Clarification regarding Children of Indian Workers in Gulf Countries (CIWG) under Clause 2.9 of APH 2024–27

**Cluster 5** (32 docs): activities, celebration, health, staff, campaign, media, awareness, social media
- AICTE inputs on Artificial Intelligence Read more about AICTE inputs on Artificial Intelligence
- Swachhata Hi Seva (SHS) Campaign 2026 - Participation by Higher Education Institutions-reg.
- Celebration of National Sports Day (NSD) 2026 from 28th to 30th August, 2026 – reg.

**Cluster 6** (8 docs): statutory body, education statutory, body education, body, statutory, promotion, unapproved, degree
- [file] Public Notice Ed Tech Eng. Hindi 23 10 2026
- Verification of AICTE Approval status of an Institution-reg.
- [file] Public Notice for Dr. M.G.R. Educational and Research Institute

## CBSE

Silhouette by k (smallest cluster): k=2: 0.097 (31), k=3: 0.102 (13), k=4: 0.113 (16), k=5: 0.125 (6), k=6: 0.135 (14), k=7: 0.159 (6), k=8: 0.173 (6), k=9: 0.186 (5), k=10: 0.201 (5)

Chosen k = 10 on 174 documents.

**Cluster 0** (24 docs): challenge, online, webinar, students classes, students, level, cyber, yicc
- CBSE Science Challenge 2026-27
- Self Nominations for the National Awards to Teachers 2025-26 under CBSE Quota.
- National Cyber Awareness Grand Challenge – 2026 – reg.

**Cluster 1** (10 docs): sports, games, applying, applying participate, registration applying, participate games, sports portal, late fee
- List of Venues for CBSE National Level Selection-Trials for Participation in SGFI Nationals (2026-27) in Karate and Wrestling – reg.
- CBSE National Level Selection-Trials for Participation in SGFI Nationals (2026-27) in Karate and Wrestling – reg.
- Information Regarding CBSE Games (2026-27) – reg.

**Cluster 2** (52 docs): intelligence, artificial, artificial intelligence, session, curriculum, language, languages, class
- Scheme of Studies for Class IX 2026-27 – reg.
- CBSE Science Exhibition 2026-27-reg.
- Guidelines for Implementation of Three-Language Scheme from academic Session 2026-27 onwards

**Cluster 3** (20 docs): teachers mandatory, skill classes, viii face, implementation skill, mandatory implementation, face, classes viii, viii
- Capacity Building Programmes for teachers regarding mandatory implementation of Skill Education in Classes VI-VIII in face-to-face/offline m
- Capacity Building Programmes on the Kaushal Bodh and Kaushal Vikas textbooks for teachers in Chattisgarh at Durg, Ambikapur, Raigarh, Bilasp
- Capacity Building Programme for teachers regarding mandatory implementation of Skill Education in classes VI-VIII in face-to-face/offline mo

**Cluster 4** (6 docs): exposure visit, exposure, visit, organizations institutions, principals organizations, eminence, institutions eminence, organizations
- Exposure Visit of CBSE School Principals to Organizations/ Institutions of Eminence in India
- Exposure Visit of CBSE School Principals to Organizations/ Institutions of Eminence in India.
- Exposure Visit of CBSE School Principals to Organizations/ Institutions of Eminence in India

**Cluster 5** (13 docs): textbook, kaushal vikas, vikas textbook, vikas, programmes kaushal, kaushal, capacity programmes, textbook teachers
- Capacity Building Programmes on the âKaushal Vikasâ textbook for teachers in face-to-face/offline mode at Haryana and Uttar Pradesh
- [file] 125 Notification 2026 corrigendum
- Capacity Building Programmes on the âKaushal Vikasâ textbook for teachers in face-to-face/offline mode in Punjab

**Cluster 6** (12 docs): expo, skill expo, regional, regional events, guidance festival, expo guidance, festival, events
- CBSE Skill Expo and Guidance Festival – 2026-27
- CBSE Skill Expo and Guidance Festival â 2026â27: Intimation of Venues for the Regional Events under the Jurisdictions of Prayagraj, Luck
- Results of Skill Expo 2026-27: Regional Events held at Amritsar, Gurugram, Ambala and Shimla

**Cluster 7** (27 docs): activities, bharat, viksit, viksit bharat, awareness, celebration, pariksha, pariksha charcha
- Celebration of Janjatiya Gaurav Divas (JJGD) from 1st November to 15th November, 2026- reg.
- Observance of Vigilance Awareness Week (VAW) 2026 in Schools – reg.
- Fit India Freedom Run (2026) Campaign – reg.

**Cluster 8** (5 docs): training capacity, sub code, teaching technology, training, sub, technology sub, capacity programs, programs teachers
- Training/Capacity building programs for the teachers teaching 'Information Technology' (Sub. Code – 402/802) as a Skill Subject in the CBSE-
- Training/Capacity building programs for the teachers teaching 'Information Technology' (Sub. Code – 402/802) as a Skill Subject in the CBSE-
- Training/Capacity building programs for the teachers teaching 'Information Technology' (Sub. Code – 402/802) as a Skill Subject in the CBSE-

**Cluster 9** (5 docs): contributors, entries, sapnon, sapnon udaan, udaan, entries submitted, published, work
- Themes: • Balanced Diet: The Basis of Healthy Life
- Themes: - Meaning and Definition of Entrepreneurship
- Themes: - Time Management as a Life Skill

## CSIR

Silhouette by k (smallest cluster): k=2: 0.047 (27), k=3: 0.066 (8), k=4: 0.065 (9), k=5: 0.085 (7), k=6: 0.078 (8), k=7: 0.107 (4), k=8: 0.099 (4), k=9: 0.102 (3), k=10: 0.115 (3)

Chosen k = 5 on 80 documents.

**Cluster 0** (7 docs): senior research, senior, research associates, allowance, dearness allowance, dearness, sras, associates
- Revision of Rates of Dearness Allowance in r/o- CSIR -Senior Research Associates
- Intimation about exercising of option under section 115BAC for deduction of Income Tax from Salary Income u/s 192 for the FY 2021-22 (or AY 
- आयकर की पुरानी व्यवस्था के तहत वित्तीय वर्ष 2024-25 (निर्धारण वर्ष 2025-26) के लिए बचत घोषणा-संदर्भ। Savings declaration for Financial Year 

**Cluster 1** (18 docs): group, development group, resource, resource development, human resource, human, development, avenue
- Submission of prescribed proforma for fresh registration of University, Institute, College on the portals of CSIR HRDG
- Submission of Undertaking during joining CSIR fellowship associateship in the prescribed format
- Grant of relaxations to Research Fellows Associates: date of assessment between 01-03-2020 and 29-02-2024 - reg

**Cluster 2** (16 docs): staff, source url, url, source, emr, list, working, bhatnagar
- 'आजादी का अमृत महोत्सव' के उपलक्ष्य में 'हर घर तिरंगा' अभियान के संबंध में।
- Bank details for EMR-I, CSIR -HRDG
- Shanti Swarup Bhatnagar Prize : Enhancement of prize money and introduction of special incentives

**Cluster 3** (29 docs): fellows, fellowship, claims, fellow, host, portal, ams, fellow ams
- Updation of Fellow's information -reg
- Instructions regarding transfer of fellowship associateship
- Submission of Contingency Claims for 2021-2022 -reg

**Cluster 4** (10 docs): ugc, net, jrf, exam, net exam, validity, ugc net, ugc jrf
- Advisory regarding CSIR HRDG guidelines to all concerned
- Consultation from stakeholders on the proposed revised syllabus for combined discipline of Life Sciences & Biotechnology (LS-BT) in the Join
- Joint CSIR UGC JRF NET Exam

## DGFT

Silhouette by k (smallest cluster): k=2: 0.068 (165), k=3: 0.091 (41), k=4: 0.092 (41), k=5: 0.101 (36), k=6: 0.111 (29), k=7: 0.102 (29), k=8: 0.132 (15), k=9: 0.135 (22), k=10: 0.139 (14)

Chosen k = 8 on 486 documents.

**Cluster 0** (33 docs): sion, standard input, input output, output, input, output norms, standard, norms
- Fixation of four new Standard Input-Output Norms (SIONs) at SION Nos. A-3715, A-3716, A-3717 & A-3718 under "Chemical and Allied Product" (P
- Fixation of Six New Standard Input Output Norms (SIONs) at SION No. A-3702, A-3703, A-3704, A-3705, A-3706 & A-3707 under "Chemical and Alli
- Fixation of four new Standard Input Output Norms (SIONs) at SION No. A-3698, A-3699, A-3700 & A3701 under "Chemical and Allied Product" (Pro

**Cluster 1** (82 docs): export policy, schedule export, itc, read, read development, conferred read, amendment export, prohibited
- - Amendment in Export Policy of Agarwood under Chapter 12,
- Section (ii)
- Amendment in Export Policy of Sugar - regarding.

**Cluster 2** (77 docs): import policy, import, schedule import, condition, policy condition, itc, chapter itc, itc schedule
- Section (ii)]
- Section (ii)]
- Section (ii)]

**Cluster 3** (15 docs): ncel, cooperative exports, limited ncel, cooperative, exports limited, limited, exports, rice
- Section (i)]
- Section (ii)
- Section (i)]

**Cluster 4** (116 docs): authorisation, clarification, advance, advance authorisation, applications, application, applicability, allocation
- SECTION (ii)]
- section (II)
- Section (ii))

**Cluster 5** (29 docs): mission, promotion mission, epm, mission epm, export promotion, niryat, support, promotion
- Amendment to Notification No. 65/2025-26 for inclusion of Egypt and Jordan under RELIEF – reg.
- Amendment to Notification No. 65/2025-26 and 21/2026-27 for extension of timelines under Component II of Resilience & Logistics Intervention
- Time-limited Support for Exporters in view of Geopolitical Disruptions in the Gulf and West Asia Maritime Corridor – reg.

**Cluster 6** (115 docs): handbook, handbook procedures, procedures, origin, appendix, para handbook, preferential, hbp
- Section (ii)]
- Section(ii)]
- section (ii)]

**Cluster 7** (19 docs): rodtep, rates, rodtep scheme, annual rodtep, filing annual, caps, value caps, rodtep rates
- section (ii)]
- Alignment of RoDTEP Schedule consequent to changes in the First
- Section (ii)]

## DOE

Silhouette by k (smallest cluster): k=2: 0.065 (75), k=3: 0.086 (75), k=4: 0.094 (72), k=5: 0.119 (24), k=6: 0.126 (24), k=7: 0.128 (21), k=8: 0.146 (21), k=9: 0.138 (21), k=10: 0.143 (21)

Chosen k = 8 on 711 documents.

**Cluster 0** (110 docs): allowance, pay, employees, dearness, dearness allowance, rates, grant, allowance employees
- Grant of additional HRA to the civilian employees of the Central Government serving in the States of North Eastern Region, Andaman & Nicobar
- Construction Projects-Grant of Project Allowance- Revision of rates.
- Improvement in allowances and facilities for Central employees of the Central Government serving in the States and Union Territories of Nort

**Cluster 1** (183 docs): manual, manual procurement, posts, procurement, consultancy, consultancy services, cars, staff cars
- General Financial Rules, 2017 2.58 MB
- Delegation of Financial Power Rules 1.66 MB
- Clarification whether iPad comes under the definition of personal Computer for the purpose of grant of Computer Advance – reg.

**Cluster 2** (75 docs): funds, css, procedure, centrally, centrally sponsored, schemes, sponsored, release
- Revised procedure for flow of funds under Central Sector Schemes – Issuance of ‘token assignment’ for 2025-26 - reg.
- Revised procedure for flow of funds under Central Sector Schemes – uninterrupted availability of funds in 2025-26 for central sector schemes
- Revised procedure for flow of funds under Central Sector Schemes – schemes to be implemented under Model-1/1A of DoE’s guidelines dated 21st

**Cluster 3** (92 docs): travel, air, foreign, economy, economy measures, measures, management economy, air travel
- Modification of instructions regarding Booking of Air Tickets on Government account.
- Modification of instructions regarding Air Travel on Government account.
- Air travel on official tour where the cost of air passage is not borne by the Government of India – clarification reg.

**Cluster 4** (115 docs): general financial, financial rules, procurement, rule, rule general, rules, global, gfrs
- Revised guidelines on financial limits to be observed in determining cases relating to New Service (NS) / New Instrument of Service (NIS) - 
- Amendment in General Financial Rules, 2017 – reg.
- [file] GFR2005

**Cluster 5** (21 docs): insurance, insurance scheme, group insurance, group, savings fund, employees group, savings, benefits savings
- Simplification of procedure for payment of Central Government Employees Group Insurance Scheme (CGEGIS) dues - regarding
- Introduction of a new Group Insurance Scheme for Central Government employees on self-financing and contributory basis.
- Central Government Employees Insurance Scheme.

**Cluster 6** (24 docs): rti, room, north block, block, room north, cpio, appellate, north
- [file] CPIO Order dated 13 03 2023
- [file] CPIO Order dated 12 04 2023 1
- [file] CPIO Order dated 28 02 2023

**Cluster 7** (91 docs): appraisal, plan, schemes, projects, efc, committee, schemes projects, plan schemes
- Allocation of Business 4.69 MB
- Prevention of Sexual Harassment 371 KB
- Economy in non-plan expenditure of Government.

## IACS

Silhouette by k (smallest cluster): k=2: 0.08 (18), k=3: 0.101 (4), k=4: 0.089 (4), k=5: 0.093 (4), k=6: 0.079 (4), k=7: 0.086 (4), k=8: 0.093 (4), k=9: 0.098 (3), k=10: 0.111 (4)

Chosen k = 2 on 62 documents.

**Cluster 0** (18 docs): semester, chs, phs, ais, core, course, phd, mas
- [file] notice 23 09 259638
- [file] notice 13 12 252744
- [file] notice 30 07 255856

**Cluster 1** (44 docs): kolkata, candidates, jadavpur kolkata, committee, time, rules, jadavpur, technology
- Hall Booking Charges at IACS
- Arrears of Post-Doctoral/Doctoral fellowships.
- [file] notice 15 02 239315

## ICAR

Silhouette by k (smallest cluster): k=2: 0.047 (22), k=3: 0.062 (14), k=4: 0.072 (14), k=5: 0.1 (8), k=6: 0.109 (8), k=7: 0.11 (8), k=8: 0.126 (4), k=9: 0.128 (7), k=10: 0.142 (4)

Chosen k = 9 on 183 documents.

**Cluster 0** (7 docs): bharat, matter, matter examined, justice, purview, purview guidance, working purview, examined upload
- "Celebration of Nasha Mukt Bharat Abhiyaan (NMBA)"
- Section 34(3) of the Arbitration and Conciliation Act, 1996 – reg.
- Endorsement of two OM issued by Ministry of Law & Justice related to recommendations and Final Guidelines for Mitigating Contractual Dispute

**Cluster 1** (8 docs): foreign visit, visit, foreign, visit proposal, excluding journey, journey time, excluding, formalities
- Permission for rescheduling of foreign visit of Dr. C.R. Mehta, Director, ICAR - CIAE, Bhopal for participating in the National Multi-stakeh
- Foreign visit proposals of Dr. Amaresh Kumar Nayak, DDG (NRM) and Dr. Rajbir Singh, DDG (Agri.Extn.), ICAR Hq, New Delhi to participate in t
- Foreign visit proposals of Dr. Manjeet Kumar, Scientist (SS), ICAR-IARI, New Delhi and Dr. Rahul Gajghate, Senior Scientist, ICAR-IARI RS In

**Cluster 2** (14 docs): seniority list, seniority, list, final seniority, final, finalized, circulated, provisional
- Final Seniority list of Sr. Finance & Accounts Officers (SFAOs) as on 31.12.2025 in ICAR - reg.
- Final Seniority list of Administrative Officers in ICAR as on 31.12.2025 - circulation thereof.
- Final Seniority list of Principal Private Secretaries of ICAR as on 31.12.2025 - circulation thereof.

**Cluster 3** (17 docs): nodal, grievances, public grievances, public, pension adalat, adalat, personnel, pensions
- Holding of Pension Adalat by PAUs of ICAR-reg.
- [file] Notice for Grievance Pension Adalat
- Central Civil Services (Leave Travel Concession) Rules, 1988- Relaxation to travel by air to visit North East Region, UT of Jammu & Kashmir,

**Cluster 4** (9 docs): revised guidelines, guidelines, revised, emeritus, guidelines emeritus, scheme, governing, governing body
- Revised Guidelines for ICAR- National Fellow.
- Revised Guidelines for Emeritus Professor Scheme of the ICAR.
- Revised Guidelines for Emeritus Scientist Scheme of the ICAR.

**Cluster 5** (81 docs): employees, candidates, degree, posted, rates, procurement, ensure, areas
- Online lecture on "Administrative Reform for Effective and Accountable Governance" in collaboration with MDI, Gurugram - reg.
- [file] 2026 10 21 Public Notice for Mop Up round 2026 27
- Strengthening the APAR System as a Performance Management and Capacity Building Tool – reg.

**Cluster 6** (26 docs): research, indian, indian research, amendment, charge, charge post, amendment indian, place posting
- [file] Document.2026 09 09.1788955556003 1788955556008STENOGRAPHICCADRE INT INST TRANSFER001
- [file] 1788772431146Additionalcharge Financecadre ICAR 07092026001
- [file] Document.2026 09 02.1788346579051 1788346579056TransferOrderVikramSinghADOL

**Cluster 7** (13 docs): smds, celebration, diwas, gac, certificate, word, constitution, smds word
- Celebration of Rashtriya Ekta Diwas-2026 on 151st birth anniversary of Sardar Vallabhbhai Patel-reg.
- वस्तु प्रभागों (SMDs) को प्रस्तुत करें। संबंधित विषय-वस्तु प्रभाग इन रिपोर्टों का समेकन कर दैनिक समेकित रिपोर्ट (Word प्रारूप में) तैयार करे
- Observance of Vigilance Awareness Week - 2026

**Cluster 8** (8 docs): matters pertaining, designated, matters, pertaining, designated post, appellate, designation, cpio
- [file] Circular 22.10.2026
- Identification of Posts under ICAR Technical Services suitable for Persons with Benchmark Disabilities (PwBD) – reg.
- [file] 1789543137049OfficeOrder 16092026

## ICMR

Silhouette by k (smallest cluster): k=2: 0.068 (102), k=3: 0.098 (37), k=4: 0.121 (37), k=5: 0.128 (37), k=6: 0.135 (37), k=7: 0.14 (34), k=8: 0.153 (25), k=9: 0.158 (25), k=10: 0.157 (17)

Chosen k = 8 on 496 documents.

**Cluster 0** (80 docs): message, awareness, observance, training, pledge, swachhata, awareness week, ministries
- Integrity Pledge taking ceremony on Observance of Vigilance Awareness Week, 2026.
- Observance of Vigilance Awareness Week 2026.
- Labs List ( 385.50 KB) View

**Cluster 1** (151 docs): technical, assessment, division, apar, submission, issues, scientist, reimbursement
- Timely Processing of Payments Against Purchase Orders Placed on GeM portal by ICMR HQ and all its Institutes – Reg.
- - Rotation of officials working in sensitive posts- reg.
- Opening of online portal for submission of STS-2024 1st and 2nd year batch interim report:-reg.

**Cluster 2** (41 docs): promotion, promotion post, acceptance, post, accept promotion, accept, debarred, stipulated period
- Promotion to the post of Lower Division Clerk (LDC) in ICMR Hqrs-reg.
- Promotion to the post of Section Officer on regular basis-Reg.
- ICMR-NIRT चेन्नई में अनुभाग अधिकारी (Section Officer) के पद पर प्रतिवर्तन (Reversion) के संबंध में।

**Cluster 3** (79 docs): health, health family, family welfare, family, welfare, indian health, health health, indian
- [file] 1791890526 generalcicular
- Adoption and Implementation of the ICMR Conflict of Interest (CoI) Policy – reg.
- [file] 1791541655 vacancycircular09102026

**Cluster 4** (46 docs): joining time, transfer, posting, place posting, additional charge, present, charge, place
- Transfer of Technical staff reg. -
- [file] 1789041502 transferpostingorder
- - Transfer of staff - reg.

**Cluster 5** (25 docs): adhoc, adhoc basis, post, post administrative, joining post, post adhoc, basis, joining
- आईसीएमआर में नियमित आधार पर अनुभाग अधिकारी के पद पर कार्यभार ग्रहण करने के संबंध में।
- - आईसीएमआर में नियमित आधार पर अनुभाग अधिकारी के पद पर कार्यभार ग्रहण करने के संबंध में।/ Joining to the post of Section Officer on regular b
- - Joining to the post of Accounts Officer in ICMR-reg.

**Cluster 6** (37 docs): seniority list, seniority, list, common seniority, common, provisional, provisional common, final
- आईसीएमआर मुख्यालय/संस्थान/केंद्रों के संबंध में निजी सहायक की अनंतिम सामान्य वरिष्ठता सूची / Provisional Common Seniority List of Personal A
- Provisional Common Seniority List of Assistant in respect of ICMR Hqrs and its Institutes/Centres.
- आईसीएमआर मुख्यालय/संस्थान/केंद्रों के संबंध में प्रशासनिक अधिकारी की अंतिम सामान्य वरिष्ठा सूची / Final Common Seniority List of Administrat

**Cluster 7** (37 docs): pension, special campaign, grievances, campaign, pensioners, special, public grievances, public
- Pending Public Grievances and Appeals in ICMR on CPGRAMS Portal – reg.
- Allocation of activities/parameters for the Preparatory Phase of Special Campaign 6 – reg.
- Guildelines ( 13.67 MB) View

## IRDAI

Silhouette by k (smallest cluster): k=2: 0.028 (175), k=3: 0.041 (55), k=4: 0.048 (18), k=5: 0.056 (18), k=6: 0.068 (18), k=7: 0.078 (17), k=8: 0.087 (18), k=9: 0.091 (17), k=10: 0.107 (9)

Chosen k = 10 on 566 documents.

**Cluster 0** (77 docs): investment, investments, registration, foreign, shares, brokers, investment regulations, regulations
- बीमाकर्ताओं के पंजीकरण, पूँजी विन्यास, शेयरों के अंतरण और समामेलन संबंधी मास्टर परिपत्र, 2026 _ Master Circular on Registration, Capital Str
- बीमाकर्ताओं को भारतीय रिज़र्व बैंक द्वारा विनियमित अखिल भारतीय वित्तीय संस्थाओं (एआईएफआईएस) के एटी1 बांडों और टियर 2 पूंजी में निवेश करने के
- अन्य प्रकार की पूँजी के अभिदाता

**Cluster 1** (194 docs): policies, extension, issuance, point sales, sales, point, products, kyc
- पॉलिसीधारकों को सेवाएं प्रदान करने हेतु- चालू वित्तीय वर्ष 2025-26 के लिए विशेष उपाय
- अयाचित वाणिज्यिक संदेशों (यूसीसी) के संकट को नियंत्रित करने के लिए 1600-भूखला के अनिवार्य अंगीकरण संबंधी ट्राई (भारतीय दूरसंचार विनियामक प्र
- धन-शोधन निवारण (अभिलेखों का रखरखाव) संशोधन नियम, 2024

**Cluster 2** (51 docs): guidelines, product, health, product filing, standard, standardization, guidelines standardization, health product
- Use and File procedure for Agriculture and allied products.pdf
- Modifications in definition of Critical Illnesses prescribed in Guidelines on Standardization in Health Insurance.pdf
- निवास-स्थानों, सूक्ष्म और लघु व्यवसायों के लिए अग्रिम बीमा उत्पादों की फाइलिंग

**Cluster 3** (24 docs): motor, motor party, party, vehicles, vehicle, motor vehicles, wheelers, cover
- निजी कार पालिसी में एक अंतर्निहित कवरेज के रूप में आईएमटी-29 के अंतर्गत कवरेज, प्रीमियम के भुगतान को अनिवार्य (मैंडेटरी) बनाना
- मोटर यान (संशोधन) अधिनियम, 2019 को ध्यान में रखते हुए एमओआरटीएच अधिसूचनाओं का अनुपालन
- एमटीपी दायित्व सूचित करते समय आवक सह-बीमा का व्यवहार

**Cluster 4** (43 docs): returns, submission, bap, filing returns, public disclosures, yearly, filing, disclosures
- मात्रात्मक प्रभाव अध्ययन-2
- अग्रिम पुनर्बीमा कार्यक्रम का प्रस्तुतीकरण
- Circular on HI returns - extension of timelines.pdf

**Cluster 5** (19 docs): surveyors, assessors, loss assessors, surveyors loss, loss, surveyor, license, assessors regulations
- 2001-02 में जारी किये गये श्रेणीकरण पत्र के आधार पर सर्वेक्षकों और हानि निर्धारकों को व्यवसाय/विभाग की अतिरिक्त व्यवस्था की अनुमति की प्रथा 
- चक्रवात मिचौंग और अनुवर्ती भारी बारिश / बाढ़ से संबंधित बीमा दावे
- IRDAI Circular dated 26.12.2022 G20 Presidency.pdf

**Cluster 6** (26 docs): claims, settlement, floods, state, victims, claims victims, affected, immediately
- असम के चार जिलों - शिवसागर, चराइदेव, जोरहाट और गोलाघाट को प्रभावित करने वाली प्राकृतिक आपदा से संबंधित बीमा दावों पर दिशानिर्देश
- आंध्र प्रदेश और तेलंगाना में बाढ़ से संबंधित बीमा दावे
- वायनाड, केरल के भूस्खलन से संबंधित बीमा दावे

**Cluster 7** (9 docs): border, cross border, cross, border reinsurers, reinsurers, frn, reinsurers granted, frn cross
- Allotment of Filing Reference Number (FRN) for Cross Border Reinsurers.pdf
- Filing Reference Number (FRN) for Cross Border Reinsurers granted approval.pdf
- Cross Border Reinsurers granted approval under Regulation 4 of IRDA (Re-ins.pdf

**Cluster 8** (105 docs): regulations, solvency, actuaries, actuary, master, margin, solvency margin, panel
- पालिसीधारकों के हितों के संरक्षण संबंधी मास्टर परिपत्र
- परिपत्र आईआरडीए/आईएनटी/सीआईआर/सीओएमएम/139/08/2018 दिनांकित
- विवरणियों के प्रस्तुतीकरण संबंधी मास्टर परिपत्र

**Cluster 9** (18 docs): cyber, cyber security, security, guidelines cyber, security guidelines, security insurers, audit, ciso
- राष्ट्रीय साइबर सुरक्षा जागरूकता मह (एनसीएसएम) का अनुपालन - अक्टूबर 2026
- राष्ट्रीय साइबर सुरक्षा जागरूकता माह (एनसीएसएम)2024
- साइबर सुरक्षा संबंधी अंतर-अनुशासन स्थायी समिति का गठन _ Constitution of Inter-Disciplinary Standing Committee on Cyber Security.pdf

## KVS

Silhouette by k (smallest cluster): k=2: 0.172 (3)

Chosen k = 2 on 11 documents.

**Cluster 0** (3 docs): interview, area shaheed, jeet singh, jeet, shaheed, singh, shaheed jeet, institutional
- प्रशिक्षण नीति
- विज्ञापन संख्या 02/2026 के तहत प्रतिनियुक्ति के आधार पर उपायुक्त (प्रशासन) पद के लिए साक्षात्कार के लिये चयनित उम्मीदवारों की सूची।
- सीमित विभागीय परीक्षा के माध्यम से उप-प्राचार्य के पद हेतु साक्षात्कार के संबंध में सूचना । नई

**Cluster 1** (8 docs): vidyalayas, revision, learning, education, process, class, employees, orders
- Recruitment Rules for the post of Commissioner and Additional Commissioner (Admin.)
- Input material information for new KVS Hqrs Website – regarding
- स्कूल भवन की विशिष्टताएँ

## UGC

Silhouette by k (smallest cluster): k=2: 0.114 (9), k=3: 0.129 (9), k=4: 0.123 (7), k=5: 0.125 (6), k=6: 0.135 (4), k=7: 0.159 (3), k=8: 0.182 (2), k=9: 0.195 (2), k=10: 0.218 (2)

Chosen k = 3 on 55 documents.

**Cluster 0** (26 docs): press release, release, press, culture, education culture, human, semester, students
- Section (i)
- [file] 3794883 UGC Recruitment U S Amendment Rules 1990
- [file] 8814120 UGC Delegation of Powers Regulations 1992

**Cluster 1** (20 docs): rules, regulations, read, amendment, force, clause, called, established
- section (1) of section 26 read with section 14 of the University Grants Commission Act, 1956 (3 of 1956), the University Grants Commission h
- UGC Organisational Chart
- Section (1) of Section 26 of the University Grants Commission Act, 1956, the University Grants Commission with the approval of the Central G

**Cluster 2** (9 docs): cup, act act, cup cup, master, continuation gazette, continuation, act continuation, act
- [file] F87 9 58
- Section (3) of Section 22 of the UGC Act,
- Section (3) of Section 22 of the U.G.C. Act,
