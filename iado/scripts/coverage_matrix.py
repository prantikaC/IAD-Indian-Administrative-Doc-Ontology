#!/usr/bin/env python
"""Which capabilities of IADO the examples show, for each issuing body (docs/coverage.md).

  python iado/scripts/coverage_matrix.py

Run from the folder above iado/, in owlready2's environment (as check_iado.py). A cell is ticked only when an
example document of that body shows the capability and its source file is in the dev split of data/sources.tsv
(matched by the doc_id in spdx:fileName). Documents from the test split are counted in a separate column, so the
table also shows what the examples draw from documents kept for testing. Stub documents (no source file) are
not counted.
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_iado as c  # noqa: E402

PFX = """PREFIX iado: <https://w3id.org/iado#>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX spdx: <http://spdx.org/rdf/terms#>
"""
# capability -> a graph pattern on ?n (the document) and ?r (one of its provisions)
CAPS = [
    ("envelope", "?n iado:issuedBy ?b ; iado:issueDate ?d ; a ?f . ?f rdfs:subClassOf iado:AdministrativeDocument ."),
    ("legal basis", "{ ?n iado:issuedUnder ?x } UNION { ?r iado:issuedUnder ?x }"),
    ("values", "?r iado:hasValue/iado:amount ?a ."),
    ("conditions", "{ ?r iado:hasCondition ?x } UNION { ?r iado:hasValue/iado:hasCondition ?x }"),
    ("modality", "?r iado:hasModality ?m ."),
    ("deadline", "?r iado:deadline ?x ."),
    ("stated change", "?r iado:replaces|iado:corrects|iado:withdraws|iado:extends|iado:keepsApplicable ?x ."),
    ("implicit revision", "{ ?r iado:hasValue/iado:revisesValue ?x } UNION { ?x iado:hasValue/iado:revisesValue/^iado:hasValue ?r }"),
    ("adoption", "{ ?r iado:adopts ?x } UNION { ?x iado:adopts ?r }"),
    ("text amendment", "?r iado:hasTextAmendment ?x ."),
    ("parts", "{ ?n iado:hasPart ?x } UNION { ?r iado:inPart ?x }"),
    ("posts and committees", "{ ?r iado:makes|iado:constitutes ?x } UNION { ?r iado:advertises ?x }"),
    ("events", "?r iado:announces ?x ."),
    ("status", "?n iado:hasStatus ?s . FILTER (?s != iado:InForce)"),
]


def main():
    man = {}
    import csv
    for d in csv.DictReader(open("iado/data/sources.tsv"), delimiter="\t"):
        man[d["doc_id"]] = d
    core = c.load(c.CORE)
    examples = c.load(sorted(glob.glob("iado/examples/*.ttl")))
    g, _ = c.derive(core + examples)
    notices = {}
    for n, p in g.query(PFX + "SELECT ?n ?p WHERE { ?n a iado:AdministrativeDocument ; iado:hasSourceDocument/iado:hasSourceCopy/spdx:fileName ?p }"):
        doc = re.sub(r"\.\w+$", "", os.path.basename(str(p)))
        if doc in man:
            notices[n] = man[doc]
    cells = defaultdict(lambda: defaultdict(set))  # body -> cap -> {"dev": notices, "test": notices}
    counts = defaultdict(lambda: defaultdict(int))
    for n, d in notices.items():
        counts[d["body"]][d["split"]] += 1
        for cap, pat in CAPS:
            q = PFX + "ASK { OPTIONAL { ?n iado:hasProvision ?r } " + pat + " }"
            if g.query(q, initBindings={"n": n}).askAnswer:
                cells[d["body"]][cap].add(d["split"])
    bodies = sorted(counts)
    caps = [k for k, _ in CAPS]
    out = ["# What the examples cover, by body", "",
           "Written by `scripts/coverage_matrix.py`. A tick means an example document of that body, taken from a",
           "dev-split document, shows the capability. (t) means only test-split documents show it: these cells are",
           "not counted as covered. Documents with no source file (stubs) are left out. The body is the collection",
           "the source file came from (data/sources.tsv), so a DoE O.M. collected from the UGC site counts under UGC.", "",
           "| body | dev / test documents | " + " | ".join(caps) + " |",
           "|---|---|" + "---|" * len(caps)]
    covered = defaultdict(int)
    for b in bodies:
        row = []
        for cap in caps:
            s = cells[b][cap]
            row.append("✓" if "dev" in s else "(t)" if "test" in s else "")
            covered[cap] += "dev" in s
        out.append(f"| {b.upper()} | {counts[b]['dev']} / {counts[b]['test']} | " + " | ".join(row) + " |")
    out.append("| **bodies covered** | | " + " | ".join(str(covered[k]) for k in caps) + " |")
    out += ["", "Capabilities:", ""]
    for cap, pat in CAPS:
        out.append(f"- **{cap}**: `{pat.strip()}`")
    open("iado/docs/coverage.md", "w").write("\n".join(out) + "\n")
    print(f"{len(notices)} documents with a source file, {len(bodies)} bodies; wrote iado/docs/coverage.md")


if __name__ == "__main__":
    main()
