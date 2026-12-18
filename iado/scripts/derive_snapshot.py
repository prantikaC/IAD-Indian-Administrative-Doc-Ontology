#!/usr/bin/env python
"""Derive a snapshot of IADO data as of a given date: run the SPARQL rules over the asserted data and write the
result.

  python iado/scripts/derive_snapshot.py --date 2026-12-15 -o snapshot.ttl DATA.ttl [DATA2.ttl ...]

Run from the folder above iado/. The ontology modules are loaded with the data; the output holds the data plus
everything the rules derive (end dates, revisions, replacements, status on the given date), without the
ontology. Without --date the status rules use today's date.

Keep the asserted data and the snapshots apart, and derive each snapshot from the asserted data. The status
rules can also be rerun on a snapshot (they replace the statuses and end dates they derived before and keep a
status stated in the data), but the other rules only add links: a value added between two earlier ones would
leave the old revision link in place. Deriving from the asserted data avoids that.
"""
import argparse
import os
import sys

import rdflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_iado as c  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("data", nargs="+", help="asserted data (Turtle)")
    ap.add_argument("-o", "--out", required=True, help="output Turtle file")
    ap.add_argument("--date", help="run date of the status rules, YYYY-MM-DD (default: today)")
    a = ap.parse_args()
    core = c.load(c.CORE)
    data = c.load(a.data)
    g, rounds = c.derive(core + data, a.date)
    out = rdflib.Graph()
    for p, n in list(core.namespaces()) + list(data.namespaces()):
        out.bind(p, n, replace=True)
    for t in g:
        if t not in core:
            out.add(t)
    out.serialize(a.out, format="turtle")
    print(f"{len(data)} asserted triples -> {len(out)} in {a.out} ({rounds} rounds; status as of "
          f"{a.date or c.TODAY})")


if __name__ == "__main__":
    main()
