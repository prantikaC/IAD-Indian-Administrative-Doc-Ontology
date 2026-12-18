#!/usr/bin/env python
"""Evidence for each IADO term: where it is used, and the vs:term_status that follows from that.

  python iado/scripts/term_evidence.py            write docs/term-evidence.tsv and the status block of each module
  python iado/scripts/term_evidence.py --check    only compare; exit 1 if a module's status block is out of date

Run from the folder above iado/ (it needs owlready2's environment, as check_iado.py does).

A term is used in the examples if it occurs in the example graphs after the rules have run (so derived terms
such as endedOn count); in a competency question if its query names it, or, for a class, if its query names a
property whose domain or range is that class or one of its subclasses (a union domain or range does not count,
since a query may use only one branch; column cqs_via_properties); in a test if a file of tests/owl or
tests/rules names it; in the rules if a rule names it.
A class counts as used where one of its subclasses or instances is (Group through StaffGroup, AdministrativeDocument through
Circular), a value list where one of its values is, and a property where one of its subproperties is.
  stable    used in the examples and in a competency question or a test
  testing   used in only one of these: the examples, or questions, tests and rules
  unstable  defined only: nothing uses it yet
"""
import glob
import os
import re
import sys

import rdflib
from rdflib import OWL, RDF, RDFS, URIRef

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_iado as c  # noqa: E402

NEW = "https://w3id.org/iado#"
VS = "http://www.w3.org/2003/06/sw-vocab-status/ns#"
MODULES = sorted(f for f in glob.glob("iado/ontology/iado-*.ttl") if not f.endswith("iado-align.ttl"))
BEGIN = "# Term status (written by scripts/term_evidence.py from the use of each term; do not edit by hand)"
KINDS = [(OWL.Class, "class"), (OWL.ObjectProperty, "object property"), (OWL.DatatypeProperty, "datatype property"),
         (OWL.AnnotationProperty, "annotation property"), (OWL.NamedIndividual, "value")]


def defined_terms():
    terms = {}
    for f in MODULES:
        g = rdflib.Graph().parse(f)
        for kind_iri, kind in KINDS:
            for s in g.subjects(RDF.type, kind_iri):
                if isinstance(s, URIRef) and str(s).startswith(NEW) and str(s) not in terms:
                    terms[str(s)] = (os.path.basename(f), kind)
    return terms


def names_in(files):
    used = {}
    for f in files:
        for local in set(re.findall(r"\biado:([A-Za-z_][\w-]*)", open(f).read())):
            used.setdefault(NEW + local, []).append(os.path.basename(f))
    return used


def cq_key(x):
    m = re.match(r"CQ(\d+)(\w?)", x)
    return (int(m.group(1)), m.group(2))


def evidence():
    terms = defined_terms()
    core = c.load(c.CORE)
    examples = c.load(sorted(glob.glob("iado/examples/*.ttl")))
    derived, _ = c.derive(core + examples)
    ex_terms = set()
    for t in derived - core:
        for x in t:
            if isinstance(x, URIRef) and str(x).startswith(NEW):
                ex_terms.add(str(x))
    # lift use to superclasses, the classes of used values, and superproperties
    lift = {}
    in_scheme = URIRef("http://www.w3.org/2004/02/skos/core#inScheme")
    for a, b in (list(core.subject_objects(RDFS.subClassOf)) + list(core.subject_objects(RDFS.subPropertyOf))
                 + list(core.subject_objects(in_scheme))):
        lift.setdefault(str(a), set()).add(str(b))
    for a, b in core.subject_objects(RDF.type):
        if str(a).startswith(NEW) and str(b).startswith(NEW):
            lift.setdefault(str(a), set()).add(str(b))

    def close(used):
        todo, seen = list(used), set(used)
        while todo:
            for b in lift.get(todo.pop(), ()):
                if b not in seen:
                    seen.add(b)
                    todo.append(b)
        return seen
    ex_terms = close(ex_terms)
    cqs = names_in(sorted(glob.glob("iado/cqs/cq*.rq")))
    tests = names_in(sorted(glob.glob("iado/tests/owl/*.ttl") + glob.glob("iado/tests/rules/*.ttl")))
    rules = names_in(c.RULES)
    # classes a CQ uses through its properties: the single-class domain or range of each property it names,
    # lifted to superclasses
    I = rdflib.Namespace(NEW)
    sub_of = {}
    for a, b in core.subject_objects(RDFS.subClassOf):
        if isinstance(b, URIRef):
            sub_of.setdefault(str(a), set()).add(str(b))

    def up(x):
        todo, seen = [x], {x}
        while todo:
            for b in sub_of.get(todo.pop(), ()):
                if b not in seen:
                    seen.add(b)
                    todo.append(b)
        return seen
    via = {}
    for t_, files in cqs.items():
        p_ = URIRef(t_)
        if (p_, RDF.type, OWL.ObjectProperty) not in core and (p_, RDF.type, OWL.DatatypeProperty) not in core:
            continue
        for end in (core.value(p_, RDFS.domain), core.value(p_, RDFS.range)):
            if isinstance(end, URIRef) and str(end).startswith(NEW):
                for cl in up(str(end)):
                    via.setdefault(cl, set()).update(files)
    rows = []
    for t, (module, kind) in sorted(terms.items(), key=lambda kv: (kv[1][0], kv[0])):
        in_ex = t in ex_terms
        q = sorted({re.sub(r"^cq0*(\d+)(\w?)\.rq$", r"CQ\1\2", f) for f in cqs.get(t, [])}, key=cq_key)
        qv = sorted({re.sub(r"^cq0*(\d+)(\w?)\.rq$", r"CQ\1\2", f) for f in via.get(t, ())} - set(q), key=cq_key) \
            if kind == "class" else []
        n_tests = len(tests.get(t, []))
        in_rules = t in rules
        if in_ex and (q or qv or n_tests):
            status = "stable"
        elif in_ex or q or qv or n_tests or in_rules:
            status = "testing"
        else:
            status = "unstable"
        rows.append((t[len(NEW):], kind, module, "yes" if in_ex else "no", " ".join(q) or "-", " ".join(qv) or "-",
                     str(n_tests), "yes" if in_rules else "no", status))
    return rows


def status_block(rows, module):
    lines = [BEGIN, f"@prefix vs: <{VS}> ."]
    lines += [f'iado:{r[0]} vs:term_status "{r[8]}" .' for r in rows if r[2] == module]
    return "\n".join(lines) + "\n"


def with_block(text, block):
    i = text.find(BEGIN)
    base = text[:i] if i >= 0 else text
    return base.rstrip("\n") + "\n\n" + block


def main():
    rows = evidence()
    stale = []
    for f in MODULES:
        text = open(f).read()
        new = with_block(text, status_block(rows, os.path.basename(f)))
        if new != text:
            stale.append(f)
            if "--check" not in sys.argv:
                open(f, "w").write(new)
    if "--check" in sys.argv:
        print("out of date: " + ", ".join(stale) if stale else "term status up to date")
        sys.exit(1 if stale else 0)
    with open("iado/docs/term-evidence.tsv", "w") as fh:
        fh.write("term\tkind\tmodule\tin_examples\tcompetency_questions\tcqs_via_properties\ttest_files\tin_rules\tstatus\n")
        for r in rows:
            fh.write("\t".join(r) + "\n")
    counts = {s: sum(r[8] == s for r in rows) for s in ("stable", "testing", "unstable")}
    print(f"{len(rows)} terms: {counts}; wrote iado/docs/term-evidence.tsv and the status block of "
          f"{len(stale)} module(s)")


if __name__ == "__main__":
    main()
