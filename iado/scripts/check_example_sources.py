#!/usr/bin/env python
"""Mechanical part of the example audit (docs/example-audit.md): for each example document, check against its
source text that the reference number, the issue date, every stated start and end date (or the day before an
exclusive end) and every amount can be found, and flag quotes over 700 characters (a provision boundary that
may be too wide). Prints one line per document: ok, or what was not found.

  python iado/scripts/check_example_sources.py [--corpus DIR]   (from the folder above iado/, in owlready2's environment)
"""
import sys, os, re, glob, datetime
sys.path.insert(0, "iado/scripts")
import check_iado as c
from rdflib import Namespace, URIRef, Literal
I = Namespace("https://w3id.org/iado#"); EX = Namespace("https://w3id.org/iado/example/")
DCT = Namespace("http://purl.org/dc/terms/")
core = c.load(c.CORE); ex = c.load(sorted(glob.glob("iado/examples/*.ttl")))
g, _ = c.derive(core + ex)
norm = lambda t: re.sub(r"\s+", " ", t).lower()
def text_of(n):
    files = {f for sd in g.objects(n, I.hasSourceDocument) for f in g.objects(sd, I.hasSourceCopy)} \
        | {f for r in g.objects(n, I.hasProvision) for e in g.objects(r, I.hasEvidence) for f in g.objects(e, I.evidenceIn)}
    return norm(" ".join(open(p, errors="replace").read() for f in files for p in c.source_files(g, f)[:1]))
MON = ["january","february","march","april","may","june","july","august","september","october","november","december"]
def date_forms(d):
    d = datetime.date.fromisoformat(str(d)[:10]); D, M, Y = d.day, d.month, d.year
    f = {f"{D:02d}.{M:02d}.{Y}", f"{D}.{M}.{Y}", f"{D:02d}/{M:02d}/{Y}", f"{D}/{M}/{Y}", f"{D:02d}-{M:02d}-{Y}",
         f"{D}-{M}-{Y}", f"{D:02d}.{M:02d}.{str(Y)[2:]}", f"{D} {MON[M-1]}", f"{D}th {MON[M-1]}", f"{D}st {MON[M-1]}",
         f"{D}nd {MON[M-1]}", f"{D}rd {MON[M-1]}", f"{MON[M-1]} {D}", f"{MON[M-1][:3]} {D}", f"{D} {MON[M-1][:3]}",
         f"{D}/{M}/{str(Y)[2:]}", f"{Y}-{M:02d}-{D:02d}", f"{D:02d}{M:02d}{Y}", f"{D:02d}.{M:02d}. {Y}"}
    return f
def found(d, t): return any(x in t for x in date_forms(d))
rows = []
for n in sorted(set(g.subjects(I.hasProvision, None))):
    t = text_of(n)
    if not t:
        rows.append((c.compact(n), "NO SOURCE TEXT (stub?)", "")); continue
    flags = []
    ref = g.value(n, I.documentNumber)
    if ref and norm(re.sub(r"[\s.]", "", str(ref))) not in re.sub(r"[\s.]", "", t):
        flags.append(f"ref '{ref}' not found")
    iss = g.value(n, I.issueDate)
    asserted_iss = (n, I.issueDate, iss) in ex
    if iss and not found(iss, t): flags.append(f"issued {iss} not found")
    for r in g.objects(n, I.hasProvision):
        q = " ".join(str(x) for e in g.objects(r, I.hasEvidence) for x in g.objects(e, I.quotedText))
        if len(q) > 700: flags.append(f"{c.compact(r)} quote long ({len(q)})")
        if (r, I.effectiveFrom, None) in ex:
            e = ex.value(r, I.effectiveFrom)
            if not found(e, t): flags.append(f"{c.compact(r)} effectiveFrom {e} not found")
        if (r, I.effectiveUntil, None) in ex:
            e = ex.value(r, I.effectiveUntil)
            if not found(e, t) and not found(datetime.date.fromisoformat(str(e)) - datetime.timedelta(days=1), t):
                flags.append(f"{c.compact(r)} effectiveUntil {e} (or day before) not found")
        for v in g.objects(r, I.hasValue):
            a = g.value(v, I.amount)
            if a is None: continue
            s = str(a); s2 = s.rstrip("0").rstrip(".") if "." in s else s
            forms = {s, s2, f"{float(s):,.0f}", f"{float(s):,.2f}", re.sub(r"(\d)(?=(\d{2})+\d{3}$)", r"\1,", s2)}
            if not any(x in q or x in t for x in forms):
                flags.append(f"{c.compact(v)} amount {s} not in quote/source")
    rows.append((c.compact(n), "; ".join(flags) or "ok", ""))
for r in rows: print(r[0], "|", r[1])
