# IADO: Indian Administrative Documents Ontology

Version 1.0.0 (the w3id redirects are pending; until they work, use the repository). Namespace
`iado:` = `https://w3id.org/iado#`. Licences: CC BY 4.0 for the ontology, documentation, examples and data
(`LICENSE`); MIT for the code in `scripts/` (`LICENSE-CODE`). The licence covers what this release adds:
the ontology, the descriptions in the examples and the code. The documents themselves, and the quotes from them
in `iado:quotedText`, remain the work of the bodies that issued them and are reused under their own terms; the
examples point to each source file and its checksum rather than copying whole documents.

IADO is an OWL 2 DL ontology of the administrative documents that Indian public bodies publish: office
memoranda, office orders, circulars, notifications, letters, public and trade notices, advertisements and
press releases, and their corrigenda and addenda. It records who published a document, under which law or
policy, and to whom; what each provision in it sets, requires, permits, advises or announces, for which
group and under which conditions; from when and until when it holds; the exact words it is drawn from, with
the source file and the activity that read them; and how later documents change earlier ones. Many changes
are stated ("in supersession of", "for clause 26 substitute ..."); many are not, and a later document simply
sets a new rate for the same thing. IADO models both, down to a single value in a rate table.

A core holds for any administration. Eight field modules add the classes that recur in one area of
government work, and a legal module adds the laws and policies that documents are made under. The release
includes SPARQL update rules that derive unstated replacements, start and end dates and the status of each
document; SHACL shapes; 48 general competency questions, tested by 53 queries
with expected answers on the examples; example
graphs built from real documents of ministries, regulators, schools and universities; and tests.

## Modules

| module | IRI | what it adds |
|---|---|---|
| core | `https://w3id.org/iado/core` | AdministrativeDocument and its forms (OfficeMemorandum, OfficeOrder, Circular, Notification, Letter, PublicNotice, TradeNotice, Advertisement, PressRelease), document characteristics (corrigendum, addendum), subject domains, DocumentPart, ContactPoint; Provision with kind and modality; Value with amount, QUDT unit and conditions; Condition; RegulatedItem (Entitlement, Charge); TargetGroup; the bodies (central authorities, statutory bodies, institutions); Event; PublishedList; TextAmendment; the change properties and document status; provenance (SourceDocument, SourceCopy, EvidenceSpan and the extraction, classification, review and validation activities, on PROV-O) |
| service | `/service` | staff and pensioner groups, career changes (appointment, promotion, transfer, deputation, retirement, ...), posts, vacancies, seniority lists |
| pay | `/pay` | pay, allowances (DA, HRA, TA, DA on tour, LTC, ...), pension, dearness relief, gratuity, leave, medical benefit, group insurance, honorarium |
| finance | `/finance` | fees, penalties, grants-in-aid, procurement |
| trade | `/trade` | traded goods by ITC(HS) code, export benefits, trader groups |
| insurance | `/insurance` | insurance products, policyholder and intermediary groups, insurers |
| education | `/education` | students, teachers, scientists, fellowships, scholarships, research grants, courses, degrees, universities, schools, laboratories, examination results |
| governance | `/governance` | committees and their chairs, grievances, RTI requests |
| events | `/events` | examinations, interviews, conferences, workshops, training, campaigns, observances, competitions, exhibitions, visits |
| legal | `/legal` | LegalInstrument (Act, StatutoryRules, Regulation, Policy, Handbook, Guideline), LegalInstrumentPart, `issuedUnder` |
| align | `/align` | mappings to ELI, PROV-O, W3C ORG, DUL, QUDT and SKOS |

`https://w3id.org/iado` imports the core, all field modules and the legal module. A module imports the core and nothing else,
except education, which also imports service.

## The core in brief

- An **AdministrativeDocument** may be typed with one or more form classes (`iado:OfficeMemorandum`,
  `iado:Circular`, ...; a document whose form is not known is typed only `iado:AdministrativeDocument`).
  Corrigendum and addendum are characteristics (`iado:hasDocumentCharacteristic`), not forms, and a
  document can have several subject domains (`iado:hasSubjectDomain`). It has a body that published it, the
  post and the person who signed it, addressees and a copy list, what it applies to, its number, title and
  dates, the law or part of a policy it is made under (`iado:issuedUnder`, legal module), and the source
  document it was read from, with each copy's file and checksum.
- A document holds **Provisions**, each in one document and possibly in one numbered part
  (**DocumentPart**). A provision has a kind (`iado:hasProvisionKind`: norm, terms, decision, announcement,
  procedure, clarification, constitution, change) and a modality (mandatory, permissive, prohibitive,
  advisory, informs).
- Every statement taken from a document carries **EvidenceSpans** (`iado:hasEvidence`): the quoted text, the
  source copy it is in, and optionally the page, paragraph, table, cell or character offsets. Extraction,
  classification, review and validation are recorded as PROV-O activities.
- A provision regulates a **RegulatedItem** (`iado:regulates`) for a **TargetGroup** (`iado:hasTargetGroup`). Its **Values** carry the amount, the unit, what it is a
  percentage of, and its own conditions, so a table of rates by class of city is one provision with one
  value per cell.
- A provision can change the words of a part of a legal instrument or of an earlier document through a
  **TextAmendment** (`iado:amendsTextOf`) (substitute, insert or omit, with the old and new text).
- `iado:changes` and its sub-properties (`replaces`, `implicitlyReplaces`, `corrects`, `withdraws`,
  `extends`, `suspends`, `modifies`) link provisions; `revisesValue` links values; `revises` and
  `supersedes` link documents. `iado:hasStatus` gives a document's state on a date (in force, partly superseded,
  fully superseded, lapsed, ended, not yet in force), derived on a run date that can be fixed. The status says what the rules can tell from the documents in the
  graph; it does not decide whether a document is legally valid or binding.
- An Entitlement is never a Charge, and a document, a provision, a value, a group, an item, a body and an
  event are never the same thing: the disjointness axioms make a reasoner reject such data.

## Rules

`rules/iado-rules.ru` runs to a fixpoint, then `rules/iado-status.ru` once.

| rule | derives |
|---|---|
| R0 | inverse links between documents, parts and provisions |
| R1, R2 | a provision's start and end dates from its document; a correction's start from what it corrects |
| R3 | an adopting provision takes the start date, item and values of the provision it adopts |
| R4 | a blanket clause ("all earlier orders on the subject") replaces every earlier provision of the same body on that kind of thing; a document supersedes an earlier one when it replaces or withdraws all its provisions |
| R5 | implicit revision, value by value: a later value with the same scope (the same sets of items, groups, places and conditions; the same unit, base and period) revises the nearest earlier one; groups match exactly, not by inclusion; a value under an unknown condition takes no part; two values of the same dates with different amounts conflict (`conflictsWith`, shape S20); a provision that revises every value of an earlier one implicitly replaces it, one that revises some of them modifies it |
| R6 | what a provision is about, from the class of what it sets or announces |
| R7, R8 | the date each provision in fact ends (`endedOn`), kept apart from the end its source sets (`effectiveUntil`), and each document's status on the run date; `docs/status.md` gives the truth table |
| R9 | a text amendment of an instrument part amends it; of a provision, modifies it |

## Folders

| folder | what |
|---|---|
| `ontology/` | `iado.ttl` (umbrella), `iado-core.ttl`, the eight field modules, `iado-align.ttl` |
| `rules/` | the SPARQL update rules |
| `shapes/` | SHACL shapes S1 to S24 |
| `cqs/` | competency questions: each query file states the general question (`# CQn`) and the parameters its test fixes (`# Test:`); `expected.json` holds the expected rows; design checks |
| `examples/` | example graphs; every provision quotes its source file verbatim |
| `kg/` | a curated knowledge graph of 15 dev-split documents on different subjects, with quotes and checksums (see `kg/README.md`) |
| `tests/` | `owl/` (consistency and entailment), `rules/` (rule behaviour), `negative.ttl` (data each shape must reject) |
| `data/` | `sources.tsv`: each source document of the examples, with its path in the corpus folder and its SHA-256; `cq-sample/`: the clustering of the notices and the two samples drawn from it for the competency questions, with the scripts (see its README) |
| `docs/` | `iado-explorer.html`: one offline page to browse every term, diagram and example, and to collect comments; `status.md`: end dates and the status truth table; `example-audit.md`: each example checked against its source; `coverage.md`: what the examples cover, by body; `term-evidence.tsv`: where each term is used, and its `vs:term_status` |
| `scripts/` | `make_iado_explorer.py` (builds the explorer page), `check_iado.py` (runs every check, writes `reports/check_<date>.md`), `term_evidence.py`, `coverage_matrix.py`, `check_example_sources.py` (write or check the files in `docs/`), `derive_snapshot.py` (data plus derived triples as of a date), `make_sources_table.py` (writes `data/sources.tsv`), `make_release.py` (builds the release archive with a checksum manifest) |
| `reports/` | the latest check report, and `examples_inferred.ttl`, the examples with what the rules derive |
| `void.ttl` | VoID and DCAT description of the release: the ontology, the example graphs and the knowledge graph, with licences, triple counts and download locations |

## Running the checks

`environment.yml` lists the exact versions used (Python 3.12, rdflib, pyshacl, owlrl, owlready2, which
brings HermiT, and Java 21). From the folder that holds `iado/`:

```
conda env create -f iado/environment.yml
conda run -n iado python iado/scripts/check_iado.py [--date YYYY-MM-DD] [--corpus DIR] [--external DIR]
```

The run takes about ten minutes and writes `iado/reports/check_<date>.md`, which starts with the versions of
the tools it ran with. It checks the OWL 2 DL profile, consistency with and without the external vocabularies
and the examples, the logic and rule tests, the shapes, every competency question against its
expected answer, and, when the source files are present, that every quote appears in its source file and that
every source file matches its recorded SHA-256.

`--date` fixes the date on which the status rules judge each document (default: today), so a report can be
repeated. `--corpus` names the folder that holds the source files (default `corpus`); `data/sources.tsv` lists
each source document with its path in that folder, its checksum and the example that uses it. The source files
are not part of the release, since they are the bodies' own publications; without them the quote and
checksum checks are skipped and the report says so. Two checks merge the full external vocabularies.
`ontology/external/` holds ELI, PROV-O, ORG, QUDT and SKOS, each under its own licence (listed with checksums
in `ontology/external/SOURCES.md`). DUL is not included, since we could not confirm its licence; download it into
that folder, or into a folder given with `--external DIR`, to merge it as well. Without it the report says
that DUL was not merged.

`scripts/derive_snapshot.py --date D -o OUT.ttl DATA.ttl ...` writes a data graph with the derived triples as
of date D. Derived statuses carry `iado:statusDerived true`, so a later run on that graph replaces them;
`docs/status.md` describes how to refresh a snapshot.

## Maintenance

IADO is maintained by its authors, Prantika Chakraborty and Debarshi Kumar Sanyal (Indian Association for the
Cultivation of Science, Kolkata). Questions, errors and requests for new terms go to the issue tracker of the
repository. Versions follow semantic versioning: a patch release corrects definitions, examples or data; a minor
release adds terms or modules and keeps every existing IRI; a major release may change the meaning of a term,
and the changelog then says how to migrate. Terms are never deleted, only marked deprecated (`owl:deprecated`)
with a pointer to their replacement. Each release has its own version IRI (`https://w3id.org/iado/X.Y.Z` and
`https://w3id.org/iado/X.Y.Z/<module>`), a Git tag `vX.Y.Z` and an archived copy with a DOI, so that data written
against an older release can always be read with the release it was written for. A new field of administration
is added as a new module that imports only the core. Before a release, `scripts/check_iado.py` must pass.

## How to cite

Cite the archived release by its DOI (see `CITATION.cff` at the top of the repository).
