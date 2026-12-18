# End dates and document status

Rules R7 and R8 (`rules/iado-status.ru`) give each provision an end date and each document a status. Both hold
**on the day the rules run** (`iado:statusDate`) and **as known from the documents in the graph**. A document that
is not in the graph can still end a provision that the graph shows as applying, so a status is only as
complete as the collection behind it. The status does not decide whether a document is legally valid or
binding; it records what the documents in the graph say about one another.

## Dates at a glance

| Level | Start | End | Other |
|---|---|---|---|
| document | `iado:entryIntoForceDate` ("comes into force from"), when printed | `iado:expiryDate`, when printed | `iado:issueDate`, the date printed on the document |
| provision | `iado:effectiveFrom` ("with effect from"); else the document's entry-into-force date, else its issue date (rule R1) | `iado:effectiveUntil` (its own term; else the document's expiry date, rule R1) and `iado:endedOn` (derived, below) | `iado:deadline`, the last date for the action |
| event | `iado:startDate` | `iado:endDate` | |
| document status | | | `iado:statusDate`, the run date on which the status holds |

## Two end dates

| Property | Meaning | Source |
|---|---|---|
| `iado:effectiveUntil` | the day from which the provision no longer applies by its own term | printed on the provision, or moved by a later provision that `extends` it |
| `iado:endedOn` | the day from which the provision in fact no longer applies | derived: the earlier of `effectiveUntil` and the `effectiveFrom` of the first provision that replaces, implicitly replaces, corrects or withdraws it |

Both dates are exclusive: the provision applies up to the day before.

- A savings clause (`keepsApplicable`) keeps a provision applying after a later provision replaces it. Only
  its own `effectiveUntil` can then end it.
- A correction takes effect from the start of the provision it corrects (rule R2). The corrected provision
  therefore ends on its own start date and never applied as printed.
- A modification (`modifies`, partial revision under R5, text amendment under R9) does not end a provision.
- A suspension (`suspends`) does not end a provision either. It only holds it in abeyance for a while.
- Questions about what applies on a date D use `endedOn`. These are CQ7, CQ20, CQ25, CQ38, CQ42 and CQ44.
- Questions about the term a source set use `effectiveUntil`. These are CQ21, CQ27 and CQ43; CQ43 compares
  that term with the date a later provision ended it.

## State of a provision on date D

| State | When |
|---|---|
| P, not yet applying | `effectiveFrom` is after D |
| A, applying | none of the other rows |
| S, ended by a later provision | `endedOn` is on or before D, and the change came first (on or before its own end) |
| L, lapsed | `endedOn` is on or before D, and its own end came first |
| K, kept | a later provision in effect on or before D replaced, corrected or withdrew it, but a savings clause keeps it |

## Status of a document on date D

The document takes the first row that fits its provisions' states.

| Status | Provisions | Test document in `tests/rules/r8-status-table.ttl` |
|---|---|---|
| `NotYetInForce` | every one is P | `t:n-future` |
| `InForce` | some A or P, none S or K (some may be L) | `t:n-live`; `t:n-live-lapsed` (one lapsed); `t:n-later` (its replacement takes effect in 2099) |
| `PartlySuperseded` | some A, P or K, and some S or K | `t:n-part` (one replaced, one applies); `t:n-kept` (replaced but kept by a savings clause) |
| `FullySuperseded` | every one is S | `t:n-full` (one replaced before its printed end, one corrected, one withdrawn) |
| `Lapsed` | every one is L | `t:n-lapsed`; also `tests/rules/r8-lapsed.ttl` |
| `Ended` | none A, P or K; some S and the rest L | `t:n-mixed` (one lapsed before its replacement, one replaced) |

A stub document (`iado:knownOnlyByCitation true`) is known only from later documents that cite it, so the graph holds only
the provisions they mention. Its other provisions are not ended by anything in the graph, so they count as
A. A stub whose one recorded provision was replaced is therefore partly superseded, not fully superseded
(`t:n-stub`). This is how the 2008 HRA O.M. comes out: the 2017 O.M. replaces its rates "in modification
of" it, not in supersession.

An extension moves the end of everything it extends, directly or through other extensions: when C extends
B and B extends A, all three end on C's end date (`tests/rules/r7-extends.ttl`).

A status asserted in the data is kept; the rules do not overwrite it.

## Run date and reruns

The rules judge each provision and document on the **run date**. By default this is the day they run. To fix
it, add the triple `<urn:iado:tmp:run> <urn:iado:tmp:date> "D"^^xsd:date` before running the status rules;
`check_iado.py --date D` and `derive_snapshot.py --date D` do this, so a report or a snapshot can be repeated
on another day with the same result.

A derived status carries `iado:statusDerived true` and `iado:statusDate` the run date. A status without
`statusDerived` was asserted in the data and stays. Each run of `rules/iado-status.ru` first deletes every
derived status and every `endedOn`, then derives them again for the run date, so a graph that already holds
derived triples can be brought up to date:

1. Add the new documents to the derived graph (or to the data files and derive again).
2. Run `rules/iado-rules.ru` to its fixpoint, then `rules/iado-status.ru` once, with the new run date;
   `derive_snapshot.py --date D -o OUT.ttl FILES` does both.

A status read from a snapshot holds on its `statusDate` and for the documents in that snapshot only.
`tests/rules/r8-rerun.ttl` checks that a document passes from `InForce` to `FullySuperseded` when the same graph
is judged again after its replacement takes effect, and that the new status replaces the old one;
`tests/rules/r7-rerun-new-data.ttl` checks that a document added to a derived graph moves the `endedOn` of the
provision it replaces.
