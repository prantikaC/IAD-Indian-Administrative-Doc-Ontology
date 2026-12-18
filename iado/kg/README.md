# IADO knowledge graph (curated)

This folder holds a small knowledge graph of 15 Indian administrative documents, written by hand in IADO 1.0.0.
Each document was read in full and modelled the way the examples are: document, parts, provisions, values,
conditions, groups, events and the earlier documents it cites. Every provision and value carries a quote from the
source text (`iado:quotedText`, `iado:evidenceIn`). Each source file is recorded with its path in the corpus and its
SHA-256 (`spdx:fileName`, `spdx:checksum`). All 15 sources come from the dev split, so none of them is a test document.

Namespace: `https://w3id.org/iado/kg/` (prefix `kg:`). The organisations, posts and groups that several files
share are in `kg-context.ttl`.

## Documents

The documents were picked to cover different subjects and issuing bodies, and to use IADO terms that the examples
did not yet use (marked unstable or testing in `docs/term-evidence.tsv`).

| File | Source | Document | Subject | What it shows |
|---|---|---|---|---|
| `icmr-transfer-order.ttl` | icmr-e6faa0282c | ICMR Office Order, 13 Feb 2026 | Transfer of a scientist | Order form; Transfer and AdditionalCharge made by a provision; travelling allowance not paid (MustNot) |
| `icar-seniority-list.ttl` | icar-33f1bf867b | ICAR circular, 16 Sep 2026 | Final seniority list | SeniorityList published; the provisional list (stub) replaced |
| `doe-cgegis-tables.ttl` | doe-2d59a6c10b | DoE O.M., 17 Mar 2017 | CGEGIS tables of benefits | GroupInsurance; values picked by table, entry year and cessation month (date conditions); a provision that lapses |
| `doe-ltc-clarification.ttl` | doe-9717230cc4 | DoE O.M., 4 Dec 2008 | LTC air travel | Clarification of an earlier O.M. (stub); date and amount conditions |
| `doppw-fma-nps.ttl` | icmr-366813dc4e | DoPPW O.M., 6 Dec 2023 | Fixed medical allowance for NPS retirees | MedicalBenefit; service status and place conditions |
| `dst-gratuity-act.ttl` | iacs-7c6a86bb27 | DST O.M., 18 Apr 2024 | Gratuity under the Payment of Gratuity Act | Gratuity; an Act and its section; an I.D. Note (OtherForm) |
| `csir-fellowship-rates.ttl` | csir-684e512d7a | CSIR HRDG O.M., 27 Sep 2023 | Revised fellowship rates | Fellowship and ResearchAssociateship; 11 table rows, two values each; retrospective effect |
| `csir-ysa-grant.ttl` | csir-5fc7be001a | CSIR HRDG letter, 10 Mar 2008 | Young Scientist Award research grant | Letter form; ResearchGrant and ResearchProject; approved by the Governing Body; modifies the earlier terms (stub) |
| `cbse-cbp-addendum.ttl` | cbse-7282d4d93c | CBSE notification (addendum), 7 Jan 2026 | Capacity building programmes | Addendum form; one training moved (replaces), one postponed with no new date (suspends) |
| `ugc-recruitment-rules-1993.ttl` | ugc-73f75d3c65 | MHRD notification, 26 Nov 1993 | UGC (Recruitment) (Amendment) Rules, 1993 | Issued under a section of the UGC Act; text amendment of a schedule of StatutoryRules; age and mode conditions |
| `aicte-mtech-eligibility.ttl` | aicte-6d3dd344a0 | AICTE circular, 21 Aug 2026 | Four-year B.Sc. graduates and M.E./M.Tech. admission | Course; issued under a policy and a regulation; one row of the annexed table |
| `irdai-arogya-sanjeevani.ttl` | irdai-7c886f399a | IRDAI circular, 18 Mar 2021 | Sum insured of Arogya Sanjeevani | HealthInsurance; a clause of a Guideline; modifies the 2020 guidelines (stub) |
| `cbse-skill-expo.ttl` | cbse-9f5b4ca46b | CBSE notification, 7 Sep 2026 | Venues of the Skill Expo 2026-27 | Exhibition events, one per venue, three of them with no date yet; registration deadline |
| `doe-gfr-scientific-procurement.ttl` | iacs-645d213a1b | DoE (PPD) O.M., 5 Jun 2025, and IACS O.M., 18 Jun 2025 | Procurement limits for scientific bodies under GFR 2017 | Procurement; mode condition (outside GeM); a forwarding O.M. in the same file |
| `ugc-swayam-press.ttl` | ugc-68be09aa3d | UGC press release, 28 Jun 2022 | SWAYAM courses for July 2022 | PressRelease form; OnlineCourse and Semester; clarifies a regulation |

The graph has 15 source files, 17 documents read in full (two files hold a second document), 77 provisions and 9 stubs, which are
earlier documents known only from the ones read.

## What is left out

- Personal data that a document lists, such as the names in a seniority list, is not copied. Only the people who
  sign a document or who are the subject of an order are named.
- Long tables are sampled: a few cells or rows are recorded as values, and the quote shows where they come from.
- When a document does not print a date or reference number, none is recorded. The checks report these as warnings.

## Checks

`scripts/check_iado.py` checks this folder in section 6b of its report:
- HermiT consistency of the modules with the KG;
- the derivation rules and the SHACL shapes;
- every quote against its source text;
- every source file against its SHA-256.

The source files are in the corpus folder (`--corpus DIR`).
