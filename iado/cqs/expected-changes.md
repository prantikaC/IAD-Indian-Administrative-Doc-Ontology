# Changes to cqs/expected.json, 18 December 2026

Merge of the v19 review (queries, rules, data) and the v20 audit. Each new expected answer was checked against the
source documents before it was written here; where the answer is incomplete because data is not yet entered, the
gap is stated. CQ9 (as known on date K) was removed at the user's request; its old entry is kept in the scratch backup.

| Test | Reason |
|---|---|
| CQ5 | Adds the DA orders of 3 Oct 2022 and 3 Apr 2023 (now in the examples). The 46% order of 20 Oct 2023 is known only by citation; stubs take no part in R5, so the chain reaches the 50% order through 42%. |
| CQ7 | Fuller columns (document, item, value entry, end, conditions, exceptions) from the v19 query fix. Same answer: DR 53% from 1 Jul 2024. Open data gap (v20): the six pensioner categories, rounding and arrears paragraphs are not entered. |
| CQ8 | v19 query logic (value-level revision chain, stubs excluded, end dates, withdrawals). Same answer: 31% from 1 Jul 2021, order of 25 Oct 2021; checked against the order. |
| CQ8b | New test, 15 Feb 2022: 34% from 1 Jan 2022, order of 31 Mar 2022; checked against the order. |
| CQ10 | Adds the 38% order (94 days after its start), the 42% order (92 days) and the washing allowance order (10 days); day counts checked by hand. |
| CQ11 | Who must act is now actionAssignedTo; adds the timed-deadline column (empty). Same actions. |
| CQ11b | As CQ11. Same action. |
| CQ13 | New R8: stubs, and documents whose entered provisions are all superseded but which are not marked allProvisionsRecorded, are Undetermined; the 25 Oct 2021 order is partly superseded because its rounding clause (now entered) still applies. The 2013-09-25 and 2024-03-12 orders show in force only because later orders are not in the examples. |
| CQ17 | 7th pay commission series only (the 2012-13 rates are now the separate item DA_pre2014); adds 38% and 42%; stubs flagged, their dates are citation dates (upper bounds). |
| CQ18 | R5 runs on all data without stubs: the chain 31->34->38->42->50 and 65->72->90. Two links skip an order known only by citation (90 over the 80% stub, 50 over the 46% stub); S24 reports both, since the orders state their previous rate. The UGC copies drop out (forwarding, not adoption). DR 53->50 drops out (50% stub). |
| CQ19 | v19 state logic on 2026-12-18: 34% ended by the 38% order (now entered); arrears and rounding clauses still apply. |
| CQ20 | Only the labels found in the sources remain (HRA special orders, onion export policy); eight unsupported labels removed (v20). The onion MEP provision has ended. |
| CQ23 | Adds the UGC washing allowance letter (1,362 days after the DoPT order). Adoption false throughout: the UGC circulars forward the orders and use no adoption wording (v20). |
| CQ24 | No UGC adoption is recorded (see CQ23), so every DoE/DoPPW order in the examples that sets a value is listed. |
| CQ25 | Correct abstention: no recorded provision of UGC governs DA for UGC employees once the unsupported adoptions are removed (v20). |
| CQ27 | Seats and named members (agreed wording change): 8 seats, 5 named, from the CSIR order of 13 May 2025. |
| CQ31 | Adds the timed-deadline column (empty). Same answer. |
| CQ34 | Adds the three washing allowance provisions (iado:Allowance). |
| CQ36 | v19 query returns the actor and action: Central Ministries must upload the activities daily on the SHS portal. |
| CQ38 | Fuller columns from the v19 query fix. Same answer. |
| CQ42 | v19 logic: the chair on 2026-12-12 and the recorded predecessor; only one constitution is in the data, so the predecessor is unknown. |
| CQ44 | Fuller columns. Same six rates. Open data gap (v20): the minimum amounts (Rs 5,400/3,600/1,800) and the 30/20/10% tier above 50% DA are not entered. |
| CQ9 | Restored with one test, 15 Feb 2022 as known on 15 Feb 2022: 31% from 1 Jul 2021 (order of 25 Oct 2021); the 34% order was issued on 31 Mar 2022, after the cut-off. Checked against both orders. The earlier test on 1 Sep 2021 was dropped: its answer, 28%, rests on the order of 20 Jul 2021, which is in the test split. |
| CQ7 (2nd change) | v20 data added from the DoPPW O.M. of 30 Oct 2024: paragraph 2 (six categories of pensioners; category (i) is the tested group), paragraph 3 (rounding to the next higher rupee, mandatory) and paragraph 4 (no arrears before the October 2024 pension, prohibitive). The query now also returns the base (percentOf): 53% of basic pension from 1 Jul 2024. The arrears restriction has no recorded end, although it only governed the October 2024 disbursement. |
| CQ11 (2nd change) | Paragraph 8 of the SHS-2026 letter now entered in full. The list opens with "are requested to", so items i, ii, iv and v are requests, item iii ("should ensure") is advisory, and only item vi ("are to be uploaded on daily basis") is mandatory. CQ11 asks what the group must do: the daily upload. The nodal-officer item (i) was coded mandatory before and is a request. |
| CQ34 (2nd change) | Adds the HRA tier that applies when DA crosses 50% (paragraph 3 of the DoE O.M. of 7 Jul 2017): six HRA provisions. |
| CQ44 (2nd change) | v20 data added from the DoE O.M. of 7 Jul 2017: the tier of 30/20/10% when DA crosses 50% (para 3) and the minimum amounts of Rs 5,400/3,600/1,800 (para 2), now values of the same item under a condition giving the printed words ("minimum"). Twelve values, all checked against the O.M. |
| CQ6 | Each DGFT notification is issued under the Act and the FTP 2023 paragraphs its empowering clause names (1.02 and 2.01, 2.03 or both; 1.02 alone for RoDTEP), checked against the six clauses. The RTI order (arrangements "as per RTI Act") and the KVS letter (aligned "with the mandate of NEP 2020") invoke no power, so they are no longer listed: only "in exercise of the powers conferred by ..." counts as a legal basis. |
| CQ11b | Adds the three duties of clause 16.2 as substituted by the circular ("shall ensure adequate IT systems and internal controls", "IT systems shall also capture", "shall submit a certificate ... signed by CEO and Appointed Actuary"). |
| CQ13 | Adds the DoE O.M. of 3 Feb 2017 (known only from para 6 of the HRA order), Undetermined as a stub. |
| CQ14 | Adds the second order whose special HRA arrangements para 6 continues: "O.M. No. 2/2/2016-E.II(B) dated 03.02.2017". |
| CQ15 | Also returns the group a savings clause of the same document keeps the covered document for: students admitted between July and December 2017 (para 13). |
| CQ29 | Returns the passage that states each body's ministry instead of a count: the letterheads of UGC, CBSE and KVS. NVS and NTA appear in the example sources only as recipient or organiser; no passage states their ministry. |
| CQ31 | Adds the service route ("at least 5/8 years of regular service ... Level-12/Level-11"), the three essential qualifications and the age limit ("shall not exceed 56 years"), one row per group or condition. |
| CQ34 | HRA count 6 -> 7 with the stub provision of the 3 Feb 2017 order. |
| CQ38 | Adds the other steps of paras 2 and 3, each with its modality: district nodal officers, contact details and help lines, the death-claim process, publicity of camps, surveys and payment, surveyors, awareness campaign, electronic communication, reporting to the General Insurance Council. |
| CQ45 | Adds the sub-paras appended to 4.24 ("(d) Import of Inputs without compliance ... not allowed.") and 6.07 ("(k) Exemption from applicability of mandatory Quality Control Orders ..."); each amendment is a row of its own (no DISTINCT). |
| CQ45b | Returns the amendment as well. Same change. |
| CQ45c | Annexure II(b) ("to be read as \"Guaranteed Maturity Benefit in absolute amount\"") is now a substitution, so all four instructions are returned, each with its amendment. |
