#!/usr/bin/env python
"""Write iado/data/sources.tsv: one row per source file that the examples cite, with its document id, issuing
body, split, form, year, path in the corpus and SHA-256.

  python iado/scripts/make_sources_table.py      (from the folder above iado/)

The table is built from the project's corpus manifest (kg/manifest.jsonl), which is not part of the release;
the release ships the table instead, so that the coverage table and the split of each example source can be
checked without the manifest. The corpus files themselves are not redistributed: each row gives the path under
the corpus folder and the checksum that the file must match.
"""
import csv
import glob
import json
import os
import re

import rdflib

I = rdflib.Namespace("https://w3id.org/iado#")
SPDX = rdflib.Namespace("http://spdx.org/rdf/terms#")


def main():
    man = {}
    for line in open("kg/manifest.jsonl"):
        d = json.loads(line)
        man[d["doc_id"]] = d
    g = rdflib.Graph()
    for f in sorted(glob.glob("iado/examples/*.ttl")):
        g.parse(f)
    rows = []
    for f in set(g.subjects(rdflib.URIRef("http://spdx.org/rdf/terms#fileName"), None)):
        path = str(g.value(f, rdflib.URIRef("http://spdx.org/rdf/terms#fileName")))
        doc = re.sub(r"\.\w+$", "", os.path.basename(path))
        m = man.get(doc, {})
        sha = g.value(g.value(f, SPDX.checksum), SPDX.checksumValue)
        rows.append({"doc_id": doc, "body": m.get("body", ""), "split": m.get("split", "not in manifest"),
                     "form": m.get("doc_type", ""), "year": m.get("year", ""), "language": m.get("lang", ""),
                     "corpus_path": path, "sha256": str(sha or ""),
                     "example_file": str(f).replace("https://w3id.org/iado/example/", "ex:")})
    rows.sort(key=lambda r: (r["body"], r["doc_id"]))
    os.makedirs("iado/data", exist_ok=True)
    with open("iado/data/sources.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote iado/data/sources.tsv ({len(rows)} source files; splits: "
          f"{sorted({r['split'] for r in rows})})")


if __name__ == "__main__":
    main()
