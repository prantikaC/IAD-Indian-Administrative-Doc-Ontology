# Example audit

Every example document was checked against its source file on eight points:

1. **document**: the document is the one in the source file (reference number, issue date, issuer);
2. **quote**: every `iado:quotedText` occurs in its source (whitespace ignored);
3. **provision boundary**: each provision is one rule, entitlement, procedure or announcement, not a whole
   page and not half a sentence;
4. **item**: what the provision sets is the thing the source names;
5. **group and scope**: who it applies to, and its conditions and place, are as printed;
6. **value and unit**: amounts, units, bases (`percentOf`) and periods (`paidPer`) are as printed;
7. **dates**: issue, start and end dates are printed, or follow from printed words, which are quoted;
8. **derived changes**: what the rules derive (revisions, replacements, end dates, status) agrees with what the
   sources say.

Points 2 and part of 1, 6 and 7 are checked by script. `scripts/check_iado.py` checks every quote, and the checksum of
every source file; the counts are in the latest check report (`reports/`). `scripts/check_example_sources.py` checks that the reference numbers, dates and amounts can be found in
the source. The rest was read by hand, one provision at a time, alongside the source and the derived graph.

## Fixed

| example | point | what was wrong | fix |
|---|---|---|---|
| `doe-hra-table.ttl`, `ex:hra08-rates` | 2 | stub provision had no quote | quote of the citation in the 2017 O.M. |
| `doe-hra-table.ttl`, `ex:hra17-rates` | 7 | `validity "until further orders"` is not printed | removed |
| `doe-hra-table.ttl`, `ex:hra15-special` | 4 | the stub set no item, so CQ26 picked it up wrongly | sets `ex:HRA-CG`, with a quote |
| `doe-hra-table.ttl`, DA-linked HRA values | 5 | one condition node joined city class and DA threshold | plain city-class conditions; the DA threshold is the provision's condition |
| `doe-hra-table.ttl`, DA-linked HRA values | 6 | no period, unlike the plain rates | `paidPer "month"` |
| `wise-phd.ttl`, both fellowship values | 6 | no period; the table is headed "Amount of Fellowship per month" | `paidPer "month"`, with the header as a quote |
| `da-chain.ttl`, `dr-pensioners.ttl` | 6 | `percentOf` and `paidPer` were lost when the values moved out of the items | restored on 12 values |
| 11 files, 49 provisions | 3 | no modality | must, may, must not or informs, read from the wording |
| `dgft-rodtep.ttl` | 4 | groups, the rate schedule and the HS entry were typed too generally | TraderGroup, ExportBenefit, TradeItem with `itcHsCode` |
| `irdai-nisarga.ttl`, `notice-envelopes.ttl` | 5 | institutional groups untyped | InstitutionGroup |
| `notice-envelopes.ttl`, `ex:csir-net-2023-11-08` | 1, 7 | no date is printed, and nothing said where `iado:issueDate` came from | comment: read from the time stamp in the file name |
| rules, RoDTEP chain (since removed, see below) | 8 | notification 41 extends 74, which extends 35, but 35 kept 74's old end, so notification 35 came out as ended in December 2026 | R7 follows chains of extensions; test in `tests/rules/r7-extends.ttl` |
| `wise-phd.ttl`, the cited JRF O.M. | 4, 8 | the stub recorded no provision, so CQ26 read its matter as different; the WISE-PhD O.M. says it revised the JRF fellowship, also a fellowship | stub provision setting the DST JRF fellowship; CQ26 now requires a cited notice with recorded provisions |
| `dgft-*.ttl` | split | five RoDTEP notices came from test-split documents | replaced by dev-split notices (below) |
| rules, stub notices | 8 | a stub with one recorded provision, replaced, came out fully superseded; the 2017 HRA O.M. replaces the 2008 rates "in modification of" that O.M., and the IACS corrigendum changes only the interview date of its advertisement | the unrecorded provisions of a stub count as applying (`docs/status.md`) |
| rules, replaced provisions | 8 | a replacement dated in the future ended a provision already, and a printed end date stayed even when a replacement ended it earlier | `endedOn` kept apart from `effectiveUntil` (`docs/status.md`) |

## Checked and kept, with the reading behind it

| example | point | reading |
|---|---|---|
| `corrigendum.ttl`, `ex:iacs-corr-2023-12-21` | 1, 7 | no date or number is printed; `iado:issueDate` comes from the file name, as its comment says; shape S1 warns |
| `committee.ttl`, CSIR CGC | 7 | "for a period of two years from the date of issuance of this OM" (13.05.2025): `effectiveUntil` 2027-05-13, exclusive |
| `dgft-rodtep.ttl`, notification 35/2025 | 7 | "extension ... beyond 30.09.2025": start 2025-10-01, the day after; end "up to 31.03.2026", exclusive 2026-04-01 |
| `dgft-rodtep.ttl`, 35/2025 alone | 8 | its later extensions are in the test split, so as known from this graph the scheme provision lapses on 01.04.2026 and the rates provision still applies: in force |
| `dgft-trade-policy.ttl`, onions 28/2024-25 | 1 | cites 10/2024-25 as "dt. 4th May 2024"; 10/2024-25 prints "7th May, 2024"; the printed date is used and the comment records the difference |
| `dgft-trade-policy.ttl`, onions 67/2023 | 1, 7 | numbered in the 2023 series but dated 6th March, 2024, as printed |
| `dgft-trade-policy.ttl`, onions 10/2024-25 | 3, 8 | "free subject to MEP of USD 550" is two provisions, the policy and the minimum price, because 28/2024-25 removes only the price: 10/2024-25 is partly superseded |
| `dgft-trade-policy.ttl`, the prohibition | 1 | the table gives "Prohibited" as the existing policy; the notification that set it is not in the corpus, so it is a stub with no number or date |
| `dgft-trade-policy.ttl`, Appendix 2Y | 3 | each public notice reprints the whole appendix; the amendment records only the entry its "Effect" paragraph says it adds |
| `da-chain.ttl`, 28 % stub | 8 | the 31 % O.M. of 25.10.2021 applies from 1.7.2021, the start of the 28 % rate, so the 28 % rate never applied as known today |
| `da-chain.ttl`, stub start dates | 7 | a stub's start is its issue date, an upper bound; the true start is printed only in the O.M. that is not in the corpus |
| `iacs-fees.ttl`, O.M. 1286 | 8 | replaced by O.M. 1300 ("supersedes ... all the other OMs") but kept for students admitted July to December 2017: partly superseded |
| `ugc-*.ttl`, adopted DA | 8 | UGC adopts each DoE rate for its own staff; the 46 % circular is not in the collection, so the 50 % circular revises the 34 % one directly |

## Sources from the test split

Every example source is in the dev split of the project's corpus manifest, except two from the separate IDiOM pool, which is neither test nor gold data: the UGC washing allowance letter (`washing-forwarding.ttl`) and the undated Jadavpur University notice (`ju-internship.ttl`). `data/sources.tsv` lists each source with its split. Five RoDTEP notifications (60/2025-26 and
its corrigendum, 74/2025-26, 06/2026-27, 41/2026-27) came from test-split documents and were removed; only
35/2025 (dev) stays in `dgft-rodtep.ttl`. In their place, `dgft-trade-policy.ttl` models ten dev-split DGFT
documents: the export policy of onions (notifications 67/2023, 10/2024-25, 28/2024-25) and the exemption of
inputs from mandatory QCOs (notifications 69/2023 and 71/2023, public notices 47/2023, 50/2023, 04/2024-25,
10/2024-25, 31/2024-25). What the removed notices showed is still tested: corrections in `corrigendum.ttl` and
`tests/rules/r5-corrects.ttl`, chained extensions in `tests/rules/r7-extends.ttl`. A provision backdated by
years (06/2026-27, from 15.12.2022) has no dev-split counterpart; the WISE-PhD O.M. (effective 290 days
before its date) is the longest backdating left in the examples.
