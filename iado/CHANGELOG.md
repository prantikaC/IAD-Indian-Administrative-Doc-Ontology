# IADO changelog

Semantic versioning: major = a removal or a change of meaning; minor = new terms, widened domains or
ranges, new shapes or rules; patch = labels, definitions, examples, documentation.

## 1.0.0 (2026-12-18)

First release.

Ontology
- Namespace `https://w3id.org/iado#`. A core (`iado-core.ttl`), nine field modules (service, pay, finance,
  trade, insurance, education, governance, events, legal), the umbrella ontology `iado.ttl` and the alignments
  `iado-align.ttl`, whose import closure is OWL 2 DL. Hindi labels for most terms.
- Documents: `AdministrativeDocument` with form subclasses (office memorandum, circular, notification, office
  order, letter, public notice, trade notice, advertisement, press release); corrigendum and addendum as document
  characteristics; numbered `DocumentPart`s and `LegalInstrumentPart`s; legal instruments in the legal module.
- Provisions: each `Provision` has a kind (instruction, terms, decision, announcement, procedure,
  clarification, constitution, change) and a modality (mandatory, permissive, prohibitive, advisory, requested,
  informative). Amounts are `Value` nodes with unit (QUDT), base, period, groups and their own conditions;
  `Condition` nodes have a type, a value and the printed words. `TextAmendment` records changes to the words
  of a document or instrument part.
- Change and time: replaces, corrects, withdraws, adopts, forwards, keepsApplicable, readWith, exceptionTo,
  revisesValue, implicitlyReplaces and modifies; `effectiveFrom`, `effectiveUntil` (the end the sources set)
  and `endedOn` (the date a provision in fact stops applying); document status, including `Undetermined`,
  as known from the documents in the graph; `allProvisionsRecorded` marks a document entered in full.
- Actors: `actionAssignedTo`, `deadlineAt`, `requiresRatificationBy`, `signedBy` (the post) and `signatory`
  (the person).
- Evidence: `EvidenceSpan` (the quoted words), `SourceDocument` and `SourceCopy`, with PROV-O provenance.
- Each term carries `vs:term_status` (stable, testing, unstable) from where it is used, with the evidence in
  `docs/term-evidence.tsv`.

Rules (`rules/`, SPARQL updates)
- R0 parts and provisions of a document; R1 start dates; R2 corrections; R3 adoption; R4 blanket clauses and
  R4b document supersession; R5 implicit revision, value by value, with conflicting values; R6 topic classes;
  R7 end dates; R8 document status as of a run date; R9 text amendments.

Shapes (`shapes/`)
- SHACL shapes S1 to S24, with severities violation, warning and information, and a negative test
  (`tests/negative.ttl`).

Competency questions, examples and knowledge graph
- 48 competency questions in general form, with 53 SPARQL tests that fix their parameters on the examples, and
  their expected answers (`cqs/`); design checks in `cqs/checks/`.
- Example graphs from dev-split notices, every provision quoting its source verbatim (`examples/`); a curated
  knowledge graph of 15 documents (`kg/`); a use case (`usecase/`); the clustering and samples of notices used
  for the competency questions (`data/cq-sample/`).

Checks and tools
- `scripts/check_iado.py`: OWL 2 DL profile, HermiT consistency, logic tests, rules, SHACL, quotes against
  their sources and their SHA-256, competency questions, rule tests and term status; writes
  `reports/check_<date>.md`.
- Explorer page (`docs/iado-explorer.html`), coverage by body, derived snapshots as of a date, the source table
  (`data/sources.tsv`) and the release builder.

Release
- `LICENSE` (CC BY 4.0: ontology, documentation, examples, data) and `LICENSE-CODE` (MIT: scripts);
  `environment.yml`; `void.ttl` (VoID and DCAT description); `RELEASE-MANIFEST.sha256`.
