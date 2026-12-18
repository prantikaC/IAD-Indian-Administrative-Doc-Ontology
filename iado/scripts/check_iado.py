#!/usr/bin/env python
"""Check the IADO ontology end to end and write iado/reports/check_<date>.md.

Steps
  1. parse every TTL file (ontology/, shapes/, examples/)
  2. OWL 2 DL profile (OWL API in owlready2's HermiT.jar, scripts/java/DLProfile.java)
       a. the modules (core, eight field modules, umbrella)
       b. the import closure IADO ships: the modules + iado-align, which declares the external terms it uses
          (MIREOT) and imports no external vocabulary
       c. optional merges with each full external vocabulary, violations split by origin: external (the
          vocabulary alone has it), IADO (the closure has it) or interaction (only the merge has it)
  3. HermiT (owlready2's bundled jar) consistency and unsatisfiable classes for the modules; the modules +
     align + ELI, DUL, PROV-O, ORG, QUDT, SKOS; the modules + examples. HermiT runs with
     --ignoreUnsupportedDatatypes because xsd:date is not in the OWL 2 datatype map.
  4. derivation rules as plain SPARQL updates (rules/iado-rules.ru to a fixpoint, then rules/iado-status.ru)
     over the ontology + examples, then the OWL-RL closure (property chains, subproperties, inverses)
  4b. logic tests with HermiT: tests/owl/inc-*.ttl must make the ontology inconsistent, con-*.ttl must not,
     ent-*.ttl must be entailed and non-*.ttl must not be; every revises/forwards link that the rules and
     OWL-RL derive must also be entailed by HermiT; the inferred class hierarchy is compared with the asserted one
  5. data check: SHACL validation (pySHACL) of the derived graph, plus a negative test
  6. evidence grounding: every iado:quotedText must occur in one of its iado:evidenceIn files (whitespace-normalised)
  6b. curated KG (kg/*.ttl): HermiT consistency of the modules + KG, the rules, SHACL, and the quotes and
     checksums of its source files, as for the examples
  7. competency questions: each cqs/cq*.rq is one test of a general question, checked against
     cqs/expected.json; design checks in cqs/checks/
  7c. rule tests: tests/rules/*.ttl with the expectations in their header
  8. term status: vs:term_status of each term against its use (scripts/term_evidence.py --check)

Options: --date YYYY-MM-DD fixes the run date of the status rules; --corpus DIR names the folder of source files;
--external DIR names a folder to look in first for the external vocabularies (see iado/ontology/external/SOURCES.md).

Run from the project root (the folder that holds iado/ and corpus/):
  conda run -n ontoom python iado/scripts/check_iado.py
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter

import owlready2
import owlrl
import pyshacl
import rdflib
from rdflib.namespace import OWL, RDF, RDFS

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
NS = rdflib.Namespace("https://w3id.org/iado#")
EX = rdflib.Namespace("https://w3id.org/iado/example/")
OA = rdflib.Namespace("http://www.w3.org/ns/oa#")
SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")

CORE = ["iado/ontology/iado-core.ttl"] + [f"iado/ontology/iado-{m}.ttl" for m in ("service", "pay", "finance", "trade", "insurance", "education", "governance", "events", "legal")] + ["iado/ontology/iado.ttl"]
ALIGN = "iado/ontology/iado-align.ttl"
EXTERNAL = {"eli.owl": "xml", "DUL.owl": "xml", "prov-o.ttl": "turtle", "org.ttl": "turtle", "qudt.ttl": "turtle",
            "skos.rdf": "xml"}
EXT_NAMES = {"eli.owl": "ELI", "DUL.owl": "DUL", "prov-o.ttl": "PROV-O", "org.ttl": "ORG", "qudt.ttl": "QUDT",
             "skos.rdf": "SKOS"}
# Where each external vocabulary is found: --external DIR, else iado/ontology/external (shipped, except DUL;
# see iado/ontology/external/SOURCES.md), else ontology/external next to iado/. Missing ones are skipped.
EXT_DIRS = ([sys.argv[sys.argv.index("--external") + 1]] if "--external" in sys.argv else []) + \
           ["iado/ontology/external", "ontology/external"]
EXT_PATH = {f: next((os.path.join(d, f) for d in EXT_DIRS if os.path.exists(os.path.join(d, f))), None)
            for f in EXTERNAL}
EXT_FOUND = {f: fmt for f, fmt in EXTERNAL.items() if EXT_PATH[f]}
EXT_MISSING = [EXT_NAMES[f] for f in EXTERNAL if not EXT_PATH[f]]
RULES = ["iado/rules/iado-rules.ru", "iado/rules/iado-status.ru"]
SHAPES = ["iado/shapes/iado-shapes.ttl"]
EXAMPLES = sorted(glob.glob("iado/examples/*.ttl"))
KG = sorted(glob.glob("iado/kg/*.ttl"))
HERMIT_JAR = os.path.join(os.path.dirname(owlready2.__file__), "hermit", "HermiT.jar")
HERMIT_CP = os.pathsep.join([os.path.join(os.path.dirname(owlready2.__file__), "hermit"), HERMIT_JAR])
TODAY = datetime.date.today().isoformat()
# --corpus DIR: the folder that holds the source files under their spdx:fileName (default: corpus, next to iado/)
CORPUS = sys.argv[sys.argv.index("--corpus") + 1] if "--corpus" in sys.argv else "corpus"
# --date YYYY-MM-DD fixes the run date of the status rules (default: today)
STATUS_DATE = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else TODAY
PREFIXES = {"iado": str(NS), "ex": str(EX), "kg": "https://w3id.org/iado/kg/", "unit": "http://qudt.org/vocab/unit/",
            "org": "http://www.w3.org/ns/org#", "eli": "http://data.europa.eu/eli/ontology#",
            "iadsh": "https://w3id.org/iado/shapes#"}

report = []


def say(line=""):
    print(line)
    report.append(line)


def load(files, fmt="turtle"):
    g = rdflib.Graph()
    for f in files:
        g.parse(f, format=fmt)
    return g


def external_graph():
    """The external vocabularies that are present, merged, or None when none is."""
    if not EXT_FOUND:
        return None
    g = rdflib.Graph()
    for f, fmt in EXT_FOUND.items():
        g.parse(EXT_PATH[f], format=fmt)
    return g


def to_owl(g, path):
    g = rdflib.Graph() + g
    g.remove((None, OWL.imports, None))
    g.serialize(path, format="xml")
    return path


def norm_violation(v):
    """A profile violation as (kind, offending term), so that runs on different merges compare: the OWL API
    reports a pun or an undeclared term through whichever axiom it meets first, which differs between merges."""
    v = re.sub(r"\s+in OntologyID\(.*$", "", v.strip()).rstrip("]").strip()
    m = re.match(r"(.*?)\s*(<[^>]*>|\b(?:xsd|rdf|rdfs|owl):\w+)", v)
    return (m.group(1).rstrip(": "), m.group(2)) if m else (v[:80], "")


def dl_profile(path):
    r = subprocess.run(["java", "-cp", HERMIT_JAR, "iado/scripts/java/DLProfile.java", path],
                       capture_output=True, text=True, timeout=900)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    head = lines[0] if lines else ("ERROR " + r.stderr[-300:])
    return head, lines[1:]


def hermit(path):
    r = subprocess.run(["java", "-Xmx6G", "-cp", HERMIT_CP, "org.semanticweb.HermiT.cli.CommandLine",
                        "-k", "-U", "--ignoreUnsupportedDatatypes", "file://" + path],
                       capture_output=True, text=True, timeout=1800)
    out = r.stdout + r.stderr
    consistent = r.returncode == 0 and "is satisfiable" in out
    unsat = []
    if "Classes equivalent to 'owl:Nothing'" in out:
        tail = out.split("Classes equivalent to 'owl:Nothing':", 1)[1]
        unsat = [l.strip() for l in tail.splitlines() if l.strip() and l.strip() != "owl:Nothing"]
    return consistent, unsat, out[-400:]


def hermit_entails(premise_path, conclusion_path):
    r = subprocess.run(["java", "-Xmx4G", "-cp", HERMIT_CP, "org.semanticweb.HermiT.cli.CommandLine",
                        "--ignoreUnsupportedDatatypes", f"--premise=file://{premise_path}",
                        f"--conclusion=file://{conclusion_path}", "--checkEntailment"],
                       capture_output=True, text=True, timeout=900)
    last = (r.stdout.strip().splitlines() or [""])[-1].strip()
    return {"true": True, "false": False}.get(last), (r.stdout + r.stderr)[-300:]


def hermit_consistency(path):
    """'consistent', 'inconsistent' (only on HermiT's InconsistentOntologyException) or 'error'."""
    r = subprocess.run(["java", "-Xmx4G", "-cp", HERMIT_CP, "org.semanticweb.HermiT.cli.CommandLine",
                        "-k", "--ignoreUnsupportedDatatypes", "file://" + path],
                       capture_output=True, text=True, timeout=900)
    out = r.stdout + r.stderr
    if r.returncode == 0 and "is satisfiable" in out:
        return "consistent"
    return "inconsistent" if "InconsistentOntologyException" in out else "error"


def conclusion_graph(test, onto):
    """The test axioms plus declarations, so that the OWL API parses them as logical axioms."""
    c = rdflib.Graph() + test
    c.add((rdflib.URIRef("urn:iado:test-conclusion"), RDF.type, OWL.Ontology))
    for s_, p_, o_ in test:
        for t_ in (s_, p_, o_):
            for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
                if (t_, RDF.type, k) in onto:
                    c.add((t_, RDF.type, k))
        if p_ == RDF.type and o_ != OWL.Ontology:
            c.add((o_, RDF.type, OWL.Class)); c.add((s_, RDF.type, OWL.NamedIndividual))
        elif isinstance(o_, rdflib.URIRef) and (p_, RDF.type, OWL.ObjectProperty) in onto:
            c.add((s_, RDF.type, OWL.NamedIndividual)); c.add((o_, RDF.type, OWL.NamedIndividual))
    return c


def logic_tests(core, examples, expanded, tmp):
    say("## 4b. Logic tests with HermiT")
    say()
    onto = core + rdflib.Graph()
    with_ex = to_owl(core + examples, f"{tmp}/lt_onto_ex.owl")
    only = to_owl(core, f"{tmp}/lt_onto.owl")
    say("| Test | Expected | Got | Result |")
    say("|---|---|---|---|")
    passed = total = 0
    for f in sorted(glob.glob("iado/tests/owl/*.ttl")):
        text = open(f).read()
        expect = re.search(r"#\s*expect:\s*(\S+)", text).group(1)
        premise = with_ex if "premise: ontology+examples" in text else only
        test = rdflib.Graph().parse(f, format="turtle")
        if expect in ("inconsistent", "consistent"):
            got = hermit_consistency(to_owl(core + test, f"{tmp}/lt_{os.path.basename(f)}.owl"))
        else:
            cpath = f"{tmp}/lt_c_{os.path.basename(f)}.owl"
            conclusion_graph(test, onto + examples).serialize(cpath, format="xml")
            ent, _ = hermit_entails(premise, cpath)
            got = {True: "entailed", False: "not-entailed", None: "error"}[ent]
        ok = got == expect
        passed += ok; total += 1
        say(f"| `{os.path.basename(f)}` | {expect} | {got} | {'PASS' if ok else 'FAIL'} |")
    # every document-level link that the SPARQL rules + OWL-RL produce must also follow in OWL (HermiT)
    links = rdflib.Graph()
    for p_ in (NS.revises, NS.forwards):
        for t in expanded.triples((None, p_, None)):
            links.add(t)
    rules_only, _ = derive(core + examples)
    prem = to_owl(rules_only, f"{tmp}/lt_rules.owl")
    cpath = f"{tmp}/lt_c_links.owl"
    conclusion_graph(links, onto).serialize(cpath, format="xml")
    ent, _ = hermit_entails(prem, cpath)
    ok = ent is True
    passed += ok; total += 1
    say(f"| all {len(links)} `revises`/`forwards` links from rules + OWL-RL | entailed | "
        f"{ {True: 'entailed', False: 'not-entailed', None: 'error'}[ent] } | {'PASS' if ok else 'FAIL'} |")
    say()
    say(f"{passed} of {total} logic tests pass.")
    say()
    # classification review: inferred hierarchy among IADO classes vs the asserted one
    tax = f"{tmp}/lt_taxonomy.txt"
    subprocess.run(["java", "-Xmx4G", "-cp", HERMIT_CP, "org.semanticweb.HermiT.cli.CommandLine",
                    "--ignoreUnsupportedDatatypes", "-c", "-o", tax, "file://" + only],
                   capture_output=True, text=True, timeout=900)
    inferred, equiv = set(), []
    for line in open(tax):
        m = re.match(r"SubClassOf\( <([^>]+)> <([^>]+)> \)", line.strip())
        if m:
            inferred.add((m.group(1), m.group(2)))
        elif line.startswith("EquivalentClasses") and line.count(str(NS)) > 1:
            equiv.append(line.strip())
    asserted = {(str(a), str(b)) for a, b in core.subject_objects(RDFS.subClassOf)
                if isinstance(b, rdflib.URIRef)}
    closure = set(asserted)
    while True:
        new = {(a, d) for a, b in closure for c, d in closure if b == c} - closure
        if not new:
            break
        closure |= new
    unexpected = sorted((compact(rdflib.URIRef(a)), compact(rdflib.URIRef(b))) for a, b in inferred
                        if a.startswith(str(NS)) and b.startswith(str(NS)) and (a, b) not in closure)
    say(f"Classification (HermiT, modules only): {len(inferred)} direct subclass axioms inferred; "
        f"subsumptions between IADO classes that were not asserted: {unexpected or 'none'}; "
        f"equivalences between IADO classes: {equiv or 'none'}.")
    say()


RUN = rdflib.URIRef("urn:iado:tmp:run")
RUN_DATE = rdflib.URIRef("urn:iado:tmp:date")


def set_run_date(g, on):
    """Give the status rules their run date (an ISO date string); None means today."""
    g.remove((RUN, RUN_DATE, None))
    if on:
        g.add((RUN, RUN_DATE, rdflib.Literal(on, datatype=rdflib.XSD.date)))


def source_files(g, f):
    """Paths of the text of source file f: the file at its spdx:fileName under CORPUS (for a PDF, the extracted text
    at text/<body>/<id>.txt), else the project-internal ex:localPath."""
    out = []
    p = g.value(f, rdflib.URIRef("http://spdx.org/rdf/terms#fileName"))
    if p is not None:
        p = str(p)
        if p.endswith(".pdf"):
            out.append(os.path.join(CORPUS, "text", *p.split("/")[1:])[:-4] + ".txt")
        else:
            out.append(os.path.join(CORPUS, p))
    lp = g.value(f, EX.localPath)
    if lp is not None:
        out.append(str(lp))
    return [x for x in out if os.path.exists(x)]


def derive(g, on=None):
    """Copy g and run the SPARQL rules: rules/iado-rules.ru to a fixpoint, then rules/iado-status.ru once,
    with `on` (YYYY-MM-DD) as the run date of the status rules (default: STATUS_DATE, else today)."""
    g = rdflib.Graph() + g
    set_run_date(g, on or STATUS_DATE)
    texts = [open(f).read() for f in RULES]
    # rdflib applies a PREFIX only to the first operation of a request, so pass the prefixes explicitly
    ns = dict(re.findall(r"^PREFIX\s+(\w*):\s*<([^>]+)>", "\n".join(texts), flags=re.M))
    rounds = 0
    while True:
        rounds += 1
        before = len(g)
        g.update(texts[0], initNs=ns)
        if len(g) == before or rounds > 20:
            break
    g.update(texts[1], initNs=ns)
    set_run_date(g, None)
    return g, rounds


def rerun_status(g, on):
    """Run rules/iado-status.ru again on an already derived graph, as of another date."""
    ns = dict(re.findall(r"^PREFIX\s+(\w*):\s*<([^>]+)>", open(RULES[1]).read(), flags=re.M))
    set_run_date(g, on)
    g.update(open(RULES[1]).read(), initNs=ns)
    set_run_date(g, None)
    return g


def compact(term):
    if term is None:
        return None
    if isinstance(term, rdflib.URIRef):
        s = str(term)
        for p, ns in PREFIXES.items():
            if s.startswith(ns):
                return f"{p}:{s[len(ns):]}"
        return s
    return str(term)


def norm(s):
    s = s.replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", s).strip()


def source_text(path, cache={}):
    if path not in cache:
        if path.lower().endswith(".pdf"):
            import pymupdf
            cache[path] = "".join(p.get_text() for p in pymupdf.open(path))
        else:
            cache[path] = open(path, encoding="utf-8").read()
    return cache[path]


def tool_versions():
    """Versions of the tools the checks depend on, as installed where the check runs."""
    import importlib.metadata as md
    import platform
    import zipfile
    v = {"Python": platform.python_version()}
    for pkg in ("rdflib", "pyshacl", "owlrl", "owlready2"):
        try:
            v[pkg] = md.version(pkg)
        except md.PackageNotFoundError:
            v[pkg] = getattr(sys.modules.get(pkg), "__version__", "unknown")
    try:
        mf = zipfile.ZipFile(HERMIT_JAR).read("META-INF/MANIFEST.MF").decode(errors="replace")
        m = re.search(r"(?:Implementation|Bundle)-Version:\s*(\S+)", mf)
        v["HermiT.jar (with OWL API)"] = m.group(1) if m else "version not in manifest"
    except (OSError, KeyError, zipfile.BadZipFile):
        v["HermiT.jar (with OWL API)"] = "unknown"
    try:
        r = subprocess.run(["java", "-version"], capture_output=True, text=True)
        v["Java"] = (r.stderr or r.stdout).splitlines()[0].strip()
    except OSError:
        v["Java"] = "not found"
    return v


def grounding(g):
    """Quotes found in their source files, and source files that match their SHA-256: (total, bad, good, files, wrong)."""
    import hashlib
    SPDX = rdflib.Namespace("http://spdx.org/rdf/terms#")
    total, bad = 0, []
    for subj, quote in g.subject_objects(NS.quotedText):
        total += 1
        paths = [x for f in g.objects(subj, NS.evidenceIn) for x in source_files(g, f)]
        if not paths:
            bad.append((compact(subj), str(quote)[:60], "source path missing"))
        elif not any(norm(str(quote)) in norm(source_text(x)) for x in paths):
            bad.append((compact(subj), str(quote)[:80], "quote not found"))
    files = sorted(set(g.subjects(rdflib.URIRef("http://spdx.org/rdf/terms#fileName"), None)))
    good, wrong = 0, []
    for f in files:
        p = os.path.join(CORPUS, str(g.value(f, rdflib.URIRef("http://spdx.org/rdf/terms#fileName"))))
        sha = g.value(g.value(f, SPDX.checksum), SPDX.checksumValue)
        if os.path.exists(p) and sha is not None and hashlib.sha256(open(p, "rb").read()).hexdigest() == str(sha):
            good += 1
        else:
            wrong.append(compact(f))
    return total, bad, good, len(files), wrong


def kg_section(core, shapes, tmp):
    say("## 6b. Curated knowledge graph (`kg/`)")
    say()
    kg = load(KG)
    docs = set(kg.subjects(NS.hasProvision, None))
    stubs = {n for n in docs if (n, NS.knownOnlyByCitation, rdflib.Literal(True)) in kg}
    srcs = set(kg.subjects(rdflib.URIRef("http://spdx.org/rdf/terms#fileName"), None))
    say(f"{len(KG)} files, {len(kg)} triples: {len(docs) - len(stubs)} documents read in full and {len(stubs)} "
        f"stubs (earlier documents known only from them), from {len(srcs)} source copies; "
        f"{len(set(kg.subjects(RDF.type, NS.Provision)))} provisions.")
    say()
    consistent, unsat, tail = hermit(to_owl(core + kg, f"{tmp}/h_kg.owl"))
    say(f"- HermiT, modules + KG: consistent = {consistent}; unsatisfiable classes = {unsat or 'none'}")
    if not consistent:
        say(f"    - output tail: `{tail.strip()[-300:]}`")
    data = core + kg
    expanded, rounds = derive(data)
    say(f"- Rules: {len(data)} -> {len(expanded)} triples ({rounds} rounds).")
    st = Counter(compact(o) for s, o in expanded.subject_objects(NS.hasStatus) if s in docs)
    say(f"- Document status as of {STATUS_DATE}: " + ", ".join(f"{k} {v}" for k, v in sorted(st.items())) + ".")
    conforms, rg, _ = pyshacl.validate(expanded, shacl_graph=shapes, advanced=True, inference="none",
                                       allow_infos=True, allow_warnings=True)
    rows = []
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        rows.append((compact(rg.value(r, SH.resultSeverity)).split("#")[-1], compact(rg.value(r, SH.focusNode)),
                     str(rg.value(r, SH.resultMessage))))
    sev = Counter(r[0] for r in rows)
    say(f"- SHACL conforms (violations only): {conforms}. Results by severity: {dict(sev) or 'none'}.")
    for s_, f_, m_ in sorted(r for r in rows if r[0] != "Info"):
        say(f"    - {s_} `{f_}`: {m_}")
    if os.path.isdir(CORPUS):
        total, bad, good, nf, wrong = grounding(kg)
        say(f"- {total - len(bad)} of {total} quotes found verbatim in their source files; {good} of {nf} source "
            f"files match their SHA-256." + (f" Not matching: {', '.join(wrong)}." if wrong else ""))
        for b in bad:
            say(f"    - NOT FOUND `{b[0]}`: \"{b[1]}\" ({b[2]})")
    else:
        say(f"- Grounding skipped: no corpus folder `{CORPUS}`.")
    say()


def main():
    tmp = tempfile.mkdtemp(prefix="omo_check_")
    say(f"# IADO check report ({TODAY})")
    say()
    say("Generated by `iado/scripts/check_iado.py`. Namespace `https://w3id.org/iado#` (w3id redirect not registered yet).")
    say(f"Status rules (R7, R8) run as of {STATUS_DATE} (`--date YYYY-MM-DD` to change).")
    say()
    say("Tools: " + "; ".join(f"{k} {v}" for k, v in tool_versions().items()) + ".")
    say()

    # 1. parse ---------------------------------------------------------------------------------
    say("## 1. Parsing")
    say()
    say("| File | Triples |")
    say("|---|---|")
    ok = True
    for f in CORE + [ALIGN] + SHAPES + EXAMPLES + KG + ["iado/tests/negative.ttl"]:
        try:
            n = len(load([f]))
            say(f"| `{f}` | {n} |")
        except Exception as e:  # noqa: BLE001
            ok = False
            say(f"| `{f}` | PARSE ERROR {e} |")
    if not ok:
        say("\nParsing failed; stopping.")
        write_report()
        sys.exit(1)
    core = load(CORE)
    align = load([ALIGN])
    ext = external_graph()
    examples = load(EXAMPLES)
    terms = {s for s in core.subjects() if isinstance(s, rdflib.URIRef) and str(s).startswith(str(NS))}
    classes = {s for s in core.subjects(RDF.type, OWL.Class) if str(s).startswith(str(NS))}
    oprops = {s for s in core.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(str(NS))}
    dprops = {s for s in core.subjects(RDF.type, OWL.DatatypeProperty) if str(s).startswith(str(NS))}
    unlabelled = sorted(compact(t) for t in classes | oprops | dprops if (t, RDFS.label, None) not in core)
    undefined = sorted(compact(t) for t in classes | oprops | dprops
                       if (t, rdflib.URIRef("http://www.w3.org/2004/02/skos/core#definition"), None) not in core
                       and (t, RDFS.comment, None) not in core)
    say()
    say(f"IADO terms: {len(classes)} classes, {len(oprops)} object properties, {len(dprops)} datatype properties "
        f"({len(terms)} IRIs in the iado namespace including individuals). "
        f"Missing label: {unlabelled or 'none'}. Missing definition: {undefined or 'none'}.")
    say()

    # 2. OWL 2 DL profile ------------------------------------------------------------------------
    say("## 2. OWL 2 DL profile (OWL API)")
    say()
    head, _ = dl_profile(to_owl(core, f"{tmp}/core.owl"))
    say(f"- core modules: `{head}`")
    r = subprocess.run(["java", "-cp", HERMIT_JAR, "iado/scripts/java/DLExpr.java", f"{tmp}/core.owl"],
                       capture_output=True, text=True, timeout=900)
    say(f"- DL expressivity of the modules (OWL API): `{' '.join(r.stdout.split()) or r.stderr[-200:]}`")
    # The import closure IADO ships: core, field modules, umbrella and the alignment module, which declares
    # the external terms it uses (MIREOT) instead of importing ELI, PROV-O, ORG, QUDT or DUL.
    head, viol = dl_profile(to_owl(core + align, f"{tmp}/closure.owl"))
    say(f"- the import closure IADO ships (modules + iado-align, no external vocabulary imported): `{head}`")
    for v in viol[:10]:
        say(f"    - {v[:220]}")
    own = {norm_violation(v) for v in viol}
    # Optional merges with the full external vocabularies. A violation is external when the vocabulary
    # alone has it, IADO when the closure above has it, and an interaction when only the merge has it.
    say("- merged with each full external vocabulary (optional; not imported by IADO):")
    say()
    say("Counted as distinct problems (a kind of violation on one term, such as a pun on prov:wasRevisionOf).")
    say()
    say("| vocabulary | problems alone | problems merged | from IADO | interactions |")
    say("|---|---|---|---|---|")
    notes = []
    for name in EXT_MISSING:
        say(f"| {name}: skipped, not here (see `iado/ontology/external/SOURCES.md`; or `--external DIR`) | | | | |")
    for src, fmt in EXT_FOUND.items():
        g_ext = rdflib.Graph().parse(EXT_PATH[src], format=fmt)
        _, e = dl_profile(to_owl(g_ext, f"{tmp}/ext_{src}.owl"))
        _, m = dl_profile(to_owl(core + align + g_ext, f"{tmp}/merge_{src}.owl"))
        e = {norm_violation(v) for v in e}
        m = {norm_violation(v) for v in m}
        inter = sorted(m - e - own)
        say(f"| {src} | {len(e)} | {len(m)} | {len(m & own)} | {len(inter)} |")
        kinds = Counter()
        for kind, term in inter:
            kinds[(kind[:45], term)] += 1
        if inter:
            notes.append(f"  - {src}: " + "; ".join(f"{n} x {a} {b}" for (a, b), n in kinds.most_common(5)))
    say()
    if notes:
        say("Interactions by kind (all are triggered by the external vocabulary's own typing: QUDT uses "
            "xsd:string as a class, so the OWL API reads every string range in the merge, IADO's included, as an "
            "object property range; PROV-O types prov:wasRevisionOf both as an annotation and an object property; "
            "ORG leaves foaf:Person undeclared):")
        for n_ in notes:
            say(n_)
    say()

    # 3. HermiT ----------------------------------------------------------------------------------
    say("## 3. HermiT")
    say()
    for name, g in [("core", core),
                    ("core + align + " + ", ".join(EXT_NAMES[f] for f in EXT_FOUND)
                     + (f" (not here, so not merged: {', '.join(EXT_MISSING)})" if EXT_MISSING else ""),
                     core + align + ext if ext is not None else None),
                    ("core + examples (ABox)", core + examples)]:
        if g is None:
            say("- core + align + external vocabularies: skipped, none is here (see "
                "`iado/ontology/external/SOURCES.md`; or `--external DIR`)")
            continue
        consistent, unsat, tail = hermit(to_owl(g, f"{tmp}/h_{abs(hash(name))}.owl"))
        say(f"- {name}: consistent = {consistent}; unsatisfiable classes = {unsat or 'none'}")
        if not consistent:
            say(f"    - output tail: `{tail.strip()[-300:]}`")
    say("- Run with `--ignoreUnsupportedDatatypes` (xsd:date is outside the OWL 2 datatype map). "
        "SKOS, DCTERMS and schema.org are not merged.")
    say()

    # 4. rules ----------------------------------------------------------------------------------
    say("## 4. SPARQL rules, then OWL-RL closure")
    say()
    shapes = load(SHAPES)
    data = core + examples
    n0 = len(data)
    expanded, rounds = derive(data)
    n1 = len(expanded)
    # SHACL runs on this graph (rules, no OWL-RL): inferred range types would hide wrong classes (S8, S10)
    rules_graph = rdflib.Graph() + expanded
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics, axiomatic_triples=False, datatype_axioms=False).expand(expanded)
    n2 = len(expanded)
    derived = Counter()
    for p in (NS.topicClass, NS.effectiveFrom, NS.effectiveUntil, NS.endedOn, NS.implicitlyReplaces, NS.replaces,
              NS.hasStatus, NS.revises, NS.supersedes, NS.forwards, NS.adopts, NS.keepsApplicable):
        derived[compact(p)] = len(list(expanded.triples((None, p, None))))
    say(f"Triples: {n0} asserted (ontology + examples) -> {n1} after the SPARQL rules ({rounds} rounds of "
        f"`rules/iado-rules.ru`, then `rules/iado-status.ru`) -> {n2} after OWL-RL.")
    say()
    say("| Property | Triples after derivation |")
    say("|---|---|")
    for k, v in derived.items():
        say(f"| `{k}` | {v} |")
    os.makedirs("iado/reports", exist_ok=True)
    out_g = rdflib.Graph()
    for t in expanded:
        if not (t[0], t[1], t[2]) in core:
            out_g.add(t)
    for p, ns in PREFIXES.items():
        out_g.bind(p, ns)
    out_g.serialize("iado/reports/examples_inferred.ttl", format="turtle")
    say()
    say("Derived graph written to `reports/examples_inferred.ttl`.")
    say()
    logic_tests(core, examples, expanded, tmp)

    # 5. validation -----------------------------------------------------------------------------
    say("## 5. Data check (SHACL)")
    say()
    conforms, rg, _ = pyshacl.validate(rules_graph, shacl_graph=shapes, advanced=True,
                                       inference="none", allow_infos=True, allow_warnings=True)
    sev = Counter()
    rows = []
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        s = compact(rg.value(r, SH.resultSeverity)).split("#")[-1]
        sev[s] += 1
        rows.append((s, compact(rg.value(r, SH.focusNode)), str(rg.value(r, SH.resultMessage))))
    say(f"Conforms (violations only): {conforms}. Results by severity: {dict(sev) or 'none'}.")
    say()
    if rows:
        say("| Severity | Focus node | Message |")
        say("|---|---|---|")
        order = {"Violation": 0, "Warning": 1, "Info": 2}
        for s, f, m in sorted(rows, key=lambda x: (order.get(x[0], 3), x[1] or "")):
            say(f"| {s} | `{f}` | {m.replace('|', '/')} |")
    say()

    # 5b. negative test: the shapes must catch deliberately broken data
    neg = core + load(["iado/tests/negative.ttl"])
    negr, _ = derive(neg)
    _, nrg, _ = pyshacl.validate(negr, shacl_graph=shapes, advanced=True, inference="none",
                                 allow_infos=True, allow_warnings=True)
    fired = set()
    for r in nrg.subjects(RDF.type, SH.ValidationResult):
        src_shape = nrg.value(r, SH.sourceShape)
        lab = shapes.value(src_shape, RDFS.label)
        if lab is None:  # property shapes: report the node shape that owns them
            owner_ = shapes.value(None, SH.property, src_shape)
            lab = shapes.value(owner_, RDFS.label)
        fired.add(str(lab).split()[0] if lab else compact(src_shape))
    want = {f"S{i}" for i in range(1, 22)}
    # shapes that share a number with others are also required by name
    fired_nodes = set()
    for r in nrg.subjects(RDF.type, SH.ValidationResult):
        sh_ = nrg.value(r, SH.sourceShape)
        fired_nodes.add(compact(shapes.value(None, SH.property, sh_) or sh_))
    want_nodes = {"iadsh:PercentShape", "iadsh:PercentFractionShape", "iadsh:ConflictShape"}
    ok = want <= fired and want_nodes <= fired_nodes
    say(f"Negative test (`tests/negative.ttl`): shapes fired {sorted(fired)}; expected at least {sorted(want)}, "
        f"and by name {sorted(want_nodes)}: "
        f"{'PASS' if ok else 'FAIL, missing ' + str(sorted((want - fired) | (want_nodes - fired_nodes)))}.")
    say()

    # 6. evidence grounding ---------------------------------------------------------------------
    say("## 6. Evidence grounding")
    say()
    if not os.path.isdir(CORPUS):
        n = len(list(examples.subject_objects(NS.quotedText)))
        say(f"Skipped: the corpus folder `{CORPUS}` is not here, so the {n} quotes and the checksums of the source")
        say("files cannot be checked. `data/sources.tsv` lists each source file with its path and SHA-256; put the")
        say("files under one folder and pass it with `--corpus DIR`.")
        say()
    total, bad = 0, []
    for subj, quote in (examples.subject_objects(NS.quotedText) if os.path.isdir(CORPUS) else []):
        total += 1
        paths = [x for f in examples.objects(subj, NS.evidenceIn) for x in source_files(examples, f)]
        if not paths:
            bad.append((compact(subj), str(quote)[:60], "source path missing"))
            continue
        if not any(norm(str(quote)) in norm(source_text(x)) for x in paths):
            bad.append((compact(subj), str(quote)[:80], "quote not found"))
    if os.path.isdir(CORPUS):
        say(f"{total - len(bad)} of {total} quotes found verbatim (whitespace-normalised) in their source files.")
        for b in bad:
            say(f"- NOT FOUND `{b[0]}`: \"{b[1]}\" ({b[2]})")
        # each source file must match the SHA-256 recorded for it
        import hashlib
        SPDX = rdflib.Namespace("http://spdx.org/rdf/terms#")
        files = sorted(set(examples.subjects(rdflib.URIRef("http://spdx.org/rdf/terms#fileName"), None)))
        good, wrong = 0, []
        for f in files:
            p = os.path.join(CORPUS, str(examples.value(f, rdflib.URIRef("http://spdx.org/rdf/terms#fileName"))))
            sha = examples.value(examples.value(f, SPDX.checksum), SPDX.checksumValue)
            if os.path.exists(p) and sha is not None and hashlib.sha256(open(p, "rb").read()).hexdigest() == str(sha):
                good += 1
            else:
                wrong.append(compact(f))
        say(f"{good} of {len(files)} source files match their recorded SHA-256 (`{CORPUS}/<spdx:fileName>`)."
            + (f" Not matching or missing: {', '.join(wrong)}." if wrong else ""))
    say()

    kg_section(core, shapes, tmp)

    # 7. competency questions -------------------------------------------------------------------
    say("## 7. Competency questions")
    say()
    expected = json.load(open("iado/cqs/expected.json"))
    say("Each competency question is general (document N, group G, date D, ...); each test fixes the parameters on")
    say("the examples (the `# Test:` line of its query). Tests are named CQn, CQnb, CQnc, ...; a question passes")
    say("when all its tests pass.")
    say()
    say("| Test | Result | Rows or answer | Note |")
    say("|---|---|---|---|")
    passed = 0
    details = []
    by_cq = {}
    for cq in sorted(expected, key=lambda k: (int(re.sub(r"\D", "", k) or 0), k)):
        spec = expected[cq]
        q = open(os.path.join("iado/cqs", spec["file"])).read()
        res = expanded.query(q)
        if res.type == "ASK":
            got = bool(res.askAnswer)
            good = got == spec["expected"]
            nrows = f"ASK {str(got).lower()}"
        else:
            got = [[compact(r[v]) for v in res.vars] for r in res]
            exp = spec["expected"]
            good = got == exp if spec.get("ordered") else sorted(map(json.dumps, got)) == sorted(map(json.dumps, exp))
            nrows = len(got)
        passed += good
        by_cq.setdefault(re.match(r"CQ\d+", cq).group(0), []).append(good)
        say(f"| {cq} | {'PASS' if good else 'FAIL'} | {nrows} | {spec.get('note', '')} |")
        if not good:
            details.append((cq, got, spec["expected"]))
    say()
    say(f"{sum(all(v) for v in by_cq.values())} of {len(by_cq)} competency questions pass "
        f"({passed} of {len(expected)} tests).")
    # 7b. design checks: queries that test the design rather than answer a user's question
    chk = json.load(open("iado/cqs/checks/expected.json"))
    cpass = 0
    for name, spec in chk.items():
        res = expanded.query(open(os.path.join("iado/cqs/checks", spec["file"])).read())
        if res.type == "ASK":
            got = bool(res.askAnswer)
            ok = got == spec["expected"]
        else:
            got = [[compact(r[v]) for v in res.vars] for r in res]
            ok = sorted(map(json.dumps, got)) == sorted(map(json.dumps, spec["expected"]))
        cpass += ok
        if not ok:
            details.append((name, got, spec["expected"]))
    say(f"{cpass} of {len(chk)} design checks pass (`cqs/checks/`).")
    for cq, got, exp in details:
        say()
        say(f"**{cq} got** `{json.dumps(got)[:900]}`")
        say()
        say(f"**{cq} expected** `{json.dumps(exp)[:900]}`")

    # 7c. rule tests: small graphs with what the SPARQL rules must (not) derive ----------------
    say()
    say("## 7c. Rule tests (`tests/rules/`)")
    say()
    say("| Test | Result | Failed expectations |")
    say("|---|---|---|")
    rpass, rtot = 0, 0
    for f in sorted(glob.glob("iado/tests/rules/*.ttl")):
        txt = open(f).read()
        case = rdflib.Graph().parse(data=txt, format="turtle")
        # optional headers: "# date: D" runs the rules as of D; "# rerun: D2" then reruns the status rules as of D2
        m = re.search(r"^# date: (\d{4}-\d\d-\d\d)", txt, flags=re.M)
        got, _ = derive(core + case, m.group(1) if m else None)
        m = re.search(r"^# rerun: (\d{4}-\d\d-\d\d)", txt, flags=re.M)
        if m:
            got = rerun_status(got, m.group(1))
        # "# add-then-rerun: D": add the Turtle on the "#+ " lines to the derived graph, then run all rules as of D
        m = re.search(r"^# add-then-rerun: (\d{4}-\d\d-\d\d)", txt, flags=re.M)
        if m:
            pre = "".join(f"@prefix {p}: <{n}> .\n" for p, n in case.namespaces())
            added = "\n".join(line[3:] for line in txt.splitlines() if line.startswith("#+ "))
            got, _ = derive(got + rdflib.Graph().parse(data=pre + added, format="turtle"), m.group(1))
        fails = []
        for kind, q in re.findall(r"^# (expect|expect-not): (ASK .*)$", txt, flags=re.M):
            ans = bool(got.query(q, initNs=dict(case.namespaces())).askAnswer)
            if ans != (kind == "expect"):
                fails.append(f"{kind}: {q}")
        rtot += 1
        rpass += not fails
        say(f"| `{os.path.basename(f)}` | {'PASS' if not fails else 'FAIL'} | {'; '.join(fails).replace('|', '/')} |")
    say()
    say(f"{rpass} of {rtot} rule tests pass.")
    say()
    # 8. term status: the vs:term_status of each term must match its use (scripts/term_evidence.py)
    say("## 8. Term status")
    say()
    r = subprocess.run([sys.executable, "iado/scripts/term_evidence.py", "--check"], capture_output=True, text=True)
    say(f"`vs:term_status` against the use of each term (`docs/term-evidence.tsv`): "
        f"{'PASS' if r.returncode == 0 else 'FAIL, ' + (r.stdout.strip().splitlines() or ['error'])[-1]}.")
    write_report()


def write_report():
    os.makedirs("iado/reports", exist_ok=True)
    path = f"iado/reports/check_{TODAY}.md"
    with open(path, "w") as fh:
        fh.write("\n".join(report) + "\n")
    print(f"\nreport written to {path}")


if __name__ == "__main__":
    # rdflib writes triples in an order set by Python's hash seed, and OWL API types punned external
    # terms (QUDT, PROV-O) by that order; a fixed seed makes the report the same for the same files.
    if os.environ.get("PYTHONHASHSEED") != "0":
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable] + sys.argv)
    main()
