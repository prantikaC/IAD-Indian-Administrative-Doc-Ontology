# Use case: the administration office of a research institute

The administration office of a research institute receives orders from several bodies (funding councils, its
ministry, the Ministry of Finance), forwards some of them to its staff, and has to answer questions such as
what a scholar is to be paid, how equipment may be bought and which benefits its staff may get. The example
institute is IACS, Kolkata, an autonomous body under DST. Its office holds three of the source files of the
curated knowledge graph (`kg/`):

- `kg/csir-fellowship-rates.ttl`: the CSIR O.M. of 27 Sep 2023 that revises fellowship rates;
- `kg/doe-gfr-scientific-procurement.ttl`: the DoE O.M. of 5 Jun 2025 on procurement by scientific bodies,
  with the IACS O.M. of 18 Jun 2025 that forwards it;
- `kg/dst-gratuity-act.ttl`: the DST O.M. of 18 Apr 2024 on gratuity for NPS staff of DST autonomous bodies,
  with the DoE I.D. Note of 13 Dec 2023 that advised it.

The KG was built before this use case was chosen and was not changed for it.

## Questions

Each question is general, and its test fixes the parameters, as for the competency questions.

| | Question | Test | Query |
|---|---|---|---|
| U1 | What does a holder of fellowship F receive on date D, under which order, from when and with what caveat? Optionally count only documents issued by date K. | CSIR JRF-NET, 1 Mar 2023; K = none, and K = 1 Mar 2023 | `u1-fellowship.rq` |
| U2 | Which procurement provisions reach institution X, directly or through a document X forwarded, with their limits and conditions? | IACS | `u2-procurement.rq` |
| U3 | Which benefits may be extended to staff group G, by which document, on what earlier basis and under what condition? | NPS employees of DST autonomous bodies | `u3-benefits.rq` |
| U4 | Which actions do documents S ask for, of whom, with what force and by when? | the five documents above | `u4-actions.rq` |
| U5 | Which earlier documents do documents S rely on that are known only from a citation? | the five documents above | `u5-gaps.rq` |

## Method

1. The reference answers in `reference.md` were written from the source transcripts, with line numbers,
   before any query was run.
2. `scripts/run_usecase.py` runs the same pipeline as the competency questions: modules and KG, then the
   rules (status as of 17 Dec 2026), then the OWL-RL closure, then the queries. It writes `results.md`.
3. Each returned row was compared with the reference answer.

The same person who built the KG chose the questions and wrote the reference answers. That makes this a check
against the sources, not an independent evaluation.

## Verification (18 Dec 2026)

| | Result | Verdict | Details |
|---|---|---|---|
| U1, known today | 2 rows: Rs 37,000 (first two years) and Rs 42,000 (after two years) a month; order of 27 Sep 2023; from 1 Jan 2023; retrospective; "subject to ratification by the Governing Body, CSIR" | **Correct** | Every value, date and caveat matches S1 L4-27. The answer for the test (after two years) is Rs 42,000. |
| U1, known on 1 Mar 2023 | no rows | **Correct abstention** | The order was issued after the cut-off. The earlier rate (Rs 35,000) is printed in S1, but the order that set it is not named or held, so the KG does not record it. |
| U2 | 8 rows: the limits for rules 154 (Rs 2 lakh), 155 (Rs 2 lakh to 25 lakh), 162 (up to Rs 1 crore) and 161 (above Rs 1 crore), the global tender enquiry (up to Rs 200 crore), buying outside GeM, the yearly list; the research-only condition; reached IACS through its O.M. of 18 Jun 2025 | **Correct** | All 6 amounts and the forwarding chain match S2 L32-75. The yearly list ("may be compiled", S2 L45) is a request. The old limits are kept only in the quotes, by design. The status InForce assumes a start date, because the O.M. prints none. |
| U3 | gratuity under the Payment of Gratuity Act 1972, Permissive ("may be extended"), condition "covered under the NPS Scheme"; DST O.M. based on the DoE I.D. Note and the MoLE O.M. (a stub) | **Correct, but incomplete** | Matches S3 L16-22. The DoP&PW O.M. of 26.08.2016, cited in the I.D. Note (S3 L37, L39), is not recorded. |
| U4 | 5 actions (one returned twice, once for each of its two quotes), each with the body it is assigned to | **Correct, but incomplete** | The actions, actors and modalities match the wording: the yearly list (S2 L45), the gratuity request (S3 L22) and the IACS forwarding note to the Chairs of Schools (S2 L75) are requests; buying outside GeM is permitted; the CSIR O.M. asks the Head, IT Division to upload it. DoE para 5, "may also adhere to the extant instructions" (S2 L46), is not recorded. |
| U5 | 2 earlier documents: DoE O.M. 20.05.2024 and MoLE O.M. 15.03.2024 | **Incomplete** | The sources cite 5 named earlier documents. The KG misses DoE O.M.s 04.05.2018 and 08.01.2021 (S2 L46) and the DoP&PW O.M. of 26.08.2016 (S3 L37). |

**In short:**
- Every amount and date the KG returns is right: 8 amounts and 7 dates.
- The cut-off question abstains correctly.
- The KG makes the forwarding chain and the retrospective revision explicit, which the documents themselves do not do in any one place.
- Requests are coded as requests and assigned to the bodies the documents name.
- 1 provision and 3 cited documents are not recorded.
- The KG cannot say that IACS falls under para 2 of the DoE O.M.: the group is given by its label, not by a list of members. The answer reaches IACS only because IACS forwarded the O.M.

## How to run

From the folder that holds `iado/`:

    conda run -n iado python iado/scripts/run_usecase.py
