# IADO: Indian Administrative Documents Ontology

IADO is an OWL 2 DL ontology of the administrative documents that Indian public bodies publish: office
memoranda, office orders, circulars, notifications, letters, public and trade notices, advertisements and
press releases, and their corrigenda and addenda. Version 1.0.0. Namespace `iado:` = `https://w3id.org/iado#`
(persistent IRI `https://w3id.org/iado`; until its redirects work, use this repository). How to cite:
`CITATION.cff`. Release metadata (VoID and DCAT): `iado/void.ttl`.

| folder | what it holds |
|---|---|
| `iado/` | IADO 1.0.0: ontology modules, SPARQL rules, SHACL shapes, competency questions with expected answers, examples, a small knowledge graph, tests, scripts and docs. Start with `iado/README.md` |

The source documents (the PDFs as downloaded, their transcripts, and `files.tsv` with the path, SHA-256 and
source URL of every file) are archived separately on Zenodo as the IADO source corpus. They belong to the bodies
that published them and are not covered by the licences of this repository.

To run all checks (OWL 2 DL profile, HermiT consistency, logic and rule tests, SHACL, competency questions, and
the quotes and checksums against the source documents), unzip the corpus archive in this folder, so that
`corpus/` sits next to `iado/`, and run:

```
conda env create -f iado/environment.yml
conda run -n iado python iado/scripts/check_iado.py
```

Without `corpus/` the check skips the quotes and checksums and says so in its report.

Licences: CC BY 4.0 for the ontology, documentation, examples and data (`LICENSE`); MIT for the code
(`LICENSE-CODE`). The external vocabularies in `iado/ontology/external/` keep their own licences (see the
`SOURCES.md` there).
