# What the examples cover, by body

Written by `scripts/coverage_matrix.py`. A tick means an example document of that body, taken from a
dev-split document, shows the capability. (t) means only test-split documents show it: these cells are
not counted as covered. Documents with no source file (stubs) are left out. The body is the collection
the source file came from (data/sources.tsv), so a DoE O.M. collected from the UGC site counts under UGC.

| body | dev / test documents | envelope | legal basis | values | conditions | modality | deadline | stated change | implicit revision | adoption | text amendment | parts | posts and committees | events | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CBSE | 1 / 0 | ✓ |  | ✓ | ✓ | ✓ |  |  |  |  |  |  |  | ✓ |  |
| CSIR | 2 / 0 | ✓ |  |  |  | ✓ |  |  |  |  |  |  | ✓ | ✓ |  |
| DGFT | 14 / 0 | ✓ | ✓ | ✓ |  | ✓ |  | ✓ |  |  | ✓ |  |  |  | ✓ |
| DOE | 4 / 0 | ✓ |  | ✓ | ✓ | ✓ |  | ✓ | ✓ |  |  | ✓ |  |  | ✓ |
| IACS | 3 / 0 | ✓ |  | ✓ |  | ✓ |  | ✓ | ✓ |  |  |  |  | ✓ |  |
| ICAR | 1 / 0 | ✓ |  |  |  | ✓ |  | ✓ |  |  |  |  |  |  |  |
| ICMR | 4 / 0 | ✓ |  |  | ✓ | ✓ | ✓ |  |  |  |  |  | ✓ | ✓ |  |
| IRDAI | 2 / 0 | ✓ |  |  | ✓ | ✓ |  |  |  |  | ✓ |  |  |  |  |
| JU | 0 / 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| KVS | 1 / 0 | ✓ |  | ✓ |  | ✓ |  |  |  |  |  |  |  |  |  |
| UGC | 14 / 0 | ✓ |  | ✓ |  | ✓ |  | ✓ | ✓ |  |  |  | ✓ |  | ✓ |
| **bodies covered** | | 10 | 1 | 6 | 4 | 10 | 1 | 5 | 3 | 0 | 2 | 1 | 3 | 4 | 3 |

Capabilities:

- **envelope**: `?n iado:issuedBy ?b ; iado:issueDate ?d ; a ?f . ?f rdfs:subClassOf iado:AdministrativeDocument .`
- **legal basis**: `{ ?n iado:issuedUnder ?x } UNION { ?r iado:issuedUnder ?x }`
- **values**: `?r iado:hasValue/iado:amount ?a .`
- **conditions**: `{ ?r iado:hasCondition ?x } UNION { ?r iado:hasValue/iado:hasCondition ?x }`
- **modality**: `?r iado:hasModality ?m .`
- **deadline**: `?r iado:deadline ?x .`
- **stated change**: `?r iado:replaces|iado:corrects|iado:withdraws|iado:extends|iado:keepsApplicable ?x .`
- **implicit revision**: `{ ?r iado:hasValue/iado:revisesValue ?x } UNION { ?x iado:hasValue/iado:revisesValue/^iado:hasValue ?r }`
- **adoption**: `{ ?r iado:adopts ?x } UNION { ?x iado:adopts ?r }`
- **text amendment**: `?r iado:hasTextAmendment ?x .`
- **parts**: `{ ?n iado:hasPart ?x } UNION { ?r iado:inPart ?x }`
- **posts and committees**: `{ ?r iado:makes|iado:constitutes ?x } UNION { ?r iado:advertises ?x }`
- **events**: `?r iado:announces ?x .`
- **status**: `?n iado:hasStatus ?s . FILTER (?s != iado:InForce)`
