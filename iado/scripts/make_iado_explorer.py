#!/usr/bin/env python
"""One self-contained HTML page to explore IADO and comment on it.

Everything is read from the IADO files, so the page matches them:
  iado/ontology/iado-core.ttl, the eight domain modules, iado-legal.ttl, iado-align.ttl   terms, definitions, hierarchy, mappings
  iado/examples/*.ttl, iado/reports/examples_inferred.ttl               example triples (derived ones marked)
  iado/cqs/cq*.rq, iado/rules/*.ru, iado/shapes/iado-shapes.ttl         which questions, rules and checks use a term
Diagrams are drawn with Graphviz (dot, unflatten); every box and arrow label can be clicked.
Comments are kept in the browser (localStorage) and exported as Markdown or JSON.
Works offline from file://, no external scripts or fonts.

  python iado/scripts/make_iado_explorer.py iado/docs/iado-explorer.html
(run iado/scripts/check_iado.py first, so that iado/reports/examples_inferred.ttl is current)
"""
import argparse
import collections
import datetime
import glob
import html
import json
import re
import subprocess
from pathlib import Path

import rdflib
from rdflib import OWL, RDF, RDFS, BNode, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import SKOS

ROOT = Path(__file__).resolve().parent.parent          # the iado/ folder
IADO = "https://w3id.org/iado#"
MODULES = ["core", "service", "pay", "finance", "trade", "insurance", "education", "governance", "events", "legal"]
FIELD_NAMES = {"service": "Service and careers", "pay": "Pay and pension", "finance": "Finance and procurement",
               "trade": "Trade", "insurance": "Insurance", "education": "Education and research",
               "governance": "Committees and grievances", "events": "Events",
               "legal": "Legal instruments"}
PFX = {IADO: "", "https://w3id.org/iado/example/": "ex:", "http://www.w3.org/ns/org#": "org:",
       "http://www.w3.org/ns/prov#": "prov:", "http://data.europa.eu/eli/ontology#": "eli:",
       "http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#": "dul:", "http://purl.org/dc/terms/": "dct:",
       "http://qudt.org/schema/qudt/": "qudt:", "http://qudt.org/vocab/unit/": "unit:",
       "http://www.w3.org/2006/time#": "time:", "http://www.w3.org/2004/02/skos/core#": "skos:",
       "http://xmlns.com/foaf/0.1/": "foaf:", "http://schema.org/": "schema:", "https://schema.org/": "schema:",
       "http://www.w3.org/ns/oa#": "oa:", "http://spdx.org/rdf/terms#": "spdx:",
       "http://www.w3.org/2001/XMLSchema#": "xsd:", "http://www.w3.org/2000/01/rdf-schema#": "rdfs:",
       "http://www.w3.org/1999/02/22-rdf-syntax-ns#": "rdf:", "http://www.w3.org/2002/07/owl#": "owl:",
       "http://www.wikidata.org/entity/": "wd:", "http://www.w3.org/ns/locn#": "locn:"}
# reference palette (validated categorical order); white text on core and field, dark text on concepts
CORE, FIELD, EXT, CONC = "#257de0", "#f47230", "#8a94a6", "#00b894"
FONT = 'fontname="DejaVu Sans"'
KIND = {OWL.Class: "class", OWL.ObjectProperty: "object property", OWL.DatatypeProperty: "datatype property",
        OWL.AnnotationProperty: "annotation property"}
# example shown first for a few central classes
PREFER = {"Provision": "ex:hra17-rates", "Value": "ex:hra17-x", "AdministrativeDocument": "ex:doe-om-2017-07-07",
          "Condition": "ex:CityClassX", "TextAmendment": "ex:pn52-walnut-amend", "TargetGroup": "ex:CentralGovtEmployees",
          "StaffGroup": "ex:CentralGovtEmployees", "HouseRentAllowance": "ex:HRA-CG",
          "DearnessAllowance": "ex:DArate", "SourceCopy": "ex:src-doe-ce31b4b4c5", "LegalInstrumentPart": "ex:FTP2023-app2E-19",
          "DocumentPart": "ex:irdai-mc-cl26", "Policy": "ex:FTP2023", "Handbook": "ex:HBP2023"}


def q(u):
    """Name with prefix; IADO terms without one."""
    s = str(u)
    for ns, p in sorted(PFX.items(), key=lambda kv: -len(kv[0])):
        if s.startswith(ns):
            return p + s[len(ns):]
    return "<" + s + ">"


def short(u):
    s = str(u)
    for ns, p in sorted(PFX.items(), key=lambda kv: -len(kv[0])):
        if s.startswith(ns):
            return p + s[len(ns):]
    return s.rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def qi(u):
    """Name for example triples: iado: kept."""
    return "iado:" + str(u)[len(IADO):] if str(u).startswith(IADO) else q(u)


def esc(s):
    return str(s).replace('"', '\\"')


def node(n, label, fill, dark=True, extra="", style="rounded,filled"):
    fc = "white" if dark else "#1a1a1a"
    return (f'  "{esc(n)}" [label="{esc(label)}", shape=box, style="{style}", fillcolor="{fill}", '
            f'color="{fill}", fontcolor="{fc}", {FONT}, fontsize=11 {extra}];\n')


def head(title, sub, rankdir="LR", extra=""):
    return (f'digraph G {{\n  graph [rankdir={rankdir}, {FONT}, labelloc=t, fontsize=18, nodesep=0.18, ranksep=0.5, '
            f'label=<<b>{title}</b><br/><font point-size="11" color="#555555">{sub}</font>>, pad=0.3 {extra}];\n'
            f'  edge [{FONT}, fontsize=9, color="#888888", fontcolor="#444444", arrowsize=0.7];\n')


def show(o, g):
    if isinstance(o, Literal):
        s = str(o)
        s = s if len(s) <= 140 else s[:137] + "..."
        dt = f"^^{qi(o.datatype)}" if o.datatype and o.datatype != rdflib.XSD.string else ""
        lang = f"@{o.language}" if o.language else ""
        return json.dumps(s, ensure_ascii=False) + (lang or dt)
    if isinstance(o, BNode):
        inner = "; ".join(f"{qi(p)} {show(x, g)}" for p, x in g.predicate_objects(o) if not isinstance(x, BNode))
        return f"[ {inner} ]" if inner else "[ ]"
    return qi(o)


def members(g, x):
    if x is None:
        return []
    lst = g.value(x, OWL.unionOf)
    if lst is not None:
        return [m for m in Collection(g, lst) if isinstance(m, URIRef)]
    return [x] if isinstance(x, URIRef) else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    a = ap.parse_args()
    out = Path(a.out)
    mods = {m: rdflib.Graph().parse(ROOT / f"ontology/iado-{m}.ttl") for m in MODULES}
    align = rdflib.Graph().parse(ROOT / "ontology/iado-align.ttl")
    onto = rdflib.Graph()
    for g in mods.values():
        onto += g
    version = str(onto.value(URIRef("https://w3id.org/iado/core"), OWL.versionInfo) or "")

    ex = rdflib.Graph()
    for f in sorted(glob.glob(str(ROOT / "examples/*.ttl"))):
        ex.parse(f)
    infp = ROOT / "reports/examples_inferred.ttl"
    inf = rdflib.Graph().parse(infp) if infp.exists() else rdflib.Graph()
    derived = {t for t in set(inf) - set(ex) - set(onto)
               if str(t[1]).startswith(IADO) and isinstance(t[0], URIRef) and not isinstance(t[2], BNode)}

    # terms: classes and properties, plus the SKOS concepts of the value lists
    terms = {}
    for m, g in mods.items():
        for t, kind in KIND.items():
            for s in g.subjects(RDF.type, t):
                if isinstance(s, URIRef) and str(s).startswith(IADO) and s not in terms:
                    terms[s] = {"kind": kind, "module": m}
        for s in g.subjects(SKOS.inScheme, None):
            if isinstance(s, URIRef) and str(s).startswith(IADO) and s not in terms:
                terms[s] = {"kind": "concept", "module": m}
    allx = onto + align

    def own(u):
        return str(u).startswith(IADO) and URIRef(u) in terms

    def ref(u):
        return {"id": short(u), "own": own(u)}

    # competency questions: general question per CQ, tests per file
    cq_text, cq_bodies = {}, collections.defaultdict(list)
    for f in sorted(glob.glob(str(ROOT / "cqs/cq[0-9]*.rq"))):
        txt = open(f).read()
        m = re.search(r"^# (CQ\d+) (.*)$", txt, re.M)
        cq_text[m.group(1)] = m.group(2)
        cq_bodies[m.group(1)].append(txt)
    rules = {}
    for f in ("rules/iado-rules.ru", "rules/iado-status.ru"):
        txt = open(ROOT / f).read()
        for m in re.finditer(r"^# (R\d+[a-z]?) (.*?)$(.*?)(?=^# R\d+[a-z]? |\Z)", txt, re.M | re.S):
            rules[m.group(1)] = (m.group(2).strip(), m.group(0))
    shapes = {}
    stxt = open(ROOT / "shapes/iado-shapes.ttl").read()
    for m in re.finditer(r"^# -{5,} (S\d+) (.*?)$(.*?)(?=^# -{5,} S\d+ |\Z)", stxt, re.M | re.S):
        shapes[m.group(1)] = (m.group(2).strip(), m.group(0))

    def sub_closure(c):
        seen, todo = set(), [c]
        while todo:
            x = todo.pop()
            for s_ in onto.subjects(RDFS.subClassOf, x):
                if s_ not in seen:
                    seen.add(s_)
                    todo.append(s_)
        return seen

    def block(s_):
        rows = [(f"    {qi(p_)} {show(o_, ex)}", "") for p_, o_ in
                sorted(ex.predicate_objects(s_), key=lambda po: str(po[0])) if p_ != RDF.type]
        rows += [(f"    {qi(p_)} {show(o_, inf)}", "   # derived by the rules") for p_, o_ in
                 sorted(((p_, o_) for (s2, p_, o_) in derived if s2 == s_), key=lambda po: str(po[0]))]
        more = len(rows) > 14
        rows = rows[:14]
        lines = [f"{qi(s_)} a {', '.join(qi(c) for c in ex.objects(s_, RDF.type))}" + (" ;" if rows else " .")]
        for i, (txt, note) in enumerate(rows):
            end = " ." if i == len(rows) - 1 and not more else " ;"
            lines.append(txt + end + note)
        if more:
            lines.append("    ...")
        return "\n".join(lines)

    # A CQ uses a class through a property when its query names a property whose domain or range is that one
    # class or a subclass of it (union domains and ranges are skipped: the query may use only one branch).
    def single_class(x):
        return x if isinstance(x, URIRef) and str(x).startswith("https://w3id.org/iado#") and \
            onto.value(x, OWL.unionOf) is None else None
    supers = collections.defaultdict(set)
    for a_, b_ in onto.subject_objects(RDFS.subClassOf):
        if isinstance(b_, URIRef):
            supers[a_].add(b_)

    def up(c):
        seen, todo = {c}, [c]
        while todo:
            for b_ in supers.get(todo.pop(), ()):
                if b_ not in seen:
                    seen.add(b_)
                    todo.append(b_)
        return seen
    cq_via = collections.defaultdict(lambda: collections.defaultdict(set))  # class -> CQ -> properties
    for k in cq_text:
        names = set(re.findall(r"\biado:([A-Za-z_][\w-]*)", "\n".join(cq_bodies[k])))
        for nm in names:
            p_ = URIRef("https://w3id.org/iado#" + nm)
            if (p_, RDF.type, OWL.ObjectProperty) not in onto and (p_, RDF.type, OWL.DatatypeProperty) not in onto:
                continue
            for end in (onto.value(p_, RDFS.domain), onto.value(p_, RDFS.range)):
                c = single_class(end)
                if c is not None:
                    for c2 in up(c):
                        cq_via[c2][k].add(nm)

    data = {}
    for t, info in sorted(terms.items(), key=lambda kv: short(kv[0]).lower()):
        n = short(t)
        d = {"id": n, "iri": str(t), "kind": info["kind"], "module": info["module"],
             "label": str(next((x for x in onto.objects(t, RDFS.label) if getattr(x, "language", None) in (None, "en")), n)),
             "hindi": str(next((x for x in onto.objects(t, RDFS.label) if getattr(x, "language", None) == "hi"), "")),
             "alt": [str(x) for x in onto.objects(t, SKOS.altLabel)],
             "definition": str(onto.value(t, SKOS.definition) or ""),
             "comment": " ".join(str(x) for x in onto.objects(t, RDFS.comment)),
             "note": " ".join(str(x) for x in onto.objects(t, SKOS.scopeNote)),
             "examples_text": [str(x) for x in onto.objects(t, SKOS.example)]}
        if info["kind"] == "class":
            d["super"] = [ref(x) for x in allx.objects(t, RDFS.subClassOf) if isinstance(x, URIRef)]
            d["sub"] = [ref(x) for x in sorted(onto.subjects(RDFS.subClassOf, t), key=short) if isinstance(x, URIRef)]
            dis = {x for x in onto.objects(t, OWL.disjointWith) if isinstance(x, URIRef)}
            dis |= {x for x in onto.subjects(OWL.disjointWith, t) if isinstance(x, URIRef)}
            for ax in onto.subjects(RDF.type, OWL.AllDisjointClasses):
                ms = list(Collection(onto, onto.value(ax, OWL.members)))
                if t in ms:
                    dis |= {x for x in ms if x != t}
            d["disjoint"] = [ref(x) for x in sorted(dis, key=short)]
            d["values"] = [ref(x) for x in sorted(onto.subjects(RDF.type, t), key=short) if URIRef(x) in terms]
            out_p, in_p = [], []
            for p_ in onto.subjects(RDFS.domain, None):
                if t in members(onto, onto.value(p_, RDFS.domain)) and p_ in terms:
                    rng = onto.value(p_, RDFS.range)
                    to = [ref(x) for x in members(onto, rng)] or ([{"id": q(rng), "own": False}] if rng else [])
                    out_p.append({"p": short(p_), "to": to})
            for p_ in onto.subjects(RDFS.range, None):
                if t in members(onto, onto.value(p_, RDFS.range)) and p_ in terms:
                    in_p.append({"p": short(p_), "from": [ref(x) for x in members(onto, onto.value(p_, RDFS.domain))]})
            d["out"] = sorted(out_p, key=lambda x: x["p"].lower())
            d["in"] = sorted(in_p, key=lambda x: x["p"].lower())
            inst = [s_ for s_ in ex.subjects(RDF.type, t) if isinstance(s_, URIRef)]
            via = ""
            if not inst:
                for c in sorted(sub_closure(t), key=short):
                    inst += [s_ for s_ in ex.subjects(RDF.type, c) if isinstance(s_, URIRef)]
                via = " (instances of subclasses)"
            prefer = PREFER.get(n)
            inst = sorted(set(inst), key=lambda s_: (q(s_) != prefer, ex.value(s_, RDFS.label) is None,
                                                     -len(list(ex.predicate_objects(s_))), str(s_)))[:2]
            d["ex_blocks"], d["ex_via"] = [block(s_) for s_ in inst], via
        elif info["kind"] == "concept":
            d["of"] = [ref(x) for x in onto.objects(t, RDF.type) if own(x)]
            d["scheme"] = [ref(x) for x in onto.objects(t, SKOS.inScheme)]
            trip = sorted(ex.subject_predicates(t), key=lambda sp: (str(sp[0]), str(sp[1])))
            d["ex_blocks"] = ["\n".join(f"{qi(s_)} {qi(p_)} {qi(t)} ." for s_, p_ in trip[:8])] if trip else []
            d["ex_n"] = len(trip)
        else:
            d["domain"] = [ref(x) for x in members(onto, onto.value(t, RDFS.domain))]
            r = onto.value(t, RDFS.range)
            d["range"] = [ref(x) for x in members(onto, r)] or ([{"id": q(r), "own": False}] if r else [])
            d["super"] = [ref(x) for x in allx.objects(t, RDFS.subPropertyOf) if isinstance(x, URIRef)]
            d["sub"] = [ref(x) for x in sorted(onto.subjects(RDFS.subPropertyOf, t), key=short)]
            inv = onto.value(t, OWL.inverseOf) or onto.value(None, OWL.inverseOf, t)
            d["inverse"] = [ref(inv)] if inv else []
            d["traits"] = [short(c).replace("owl:", "").replace("Property", "") for c in onto.objects(t, RDF.type)
                           if c in (OWL.FunctionalProperty, OWL.InverseFunctionalProperty, OWL.TransitiveProperty,
                                    OWL.SymmetricProperty, OWL.AsymmetricProperty, OWL.IrreflexiveProperty)]
            d["chains"] = [" ∘ ".join(short(x) for x in Collection(onto, lst))
                           for lst in onto.objects(t, OWL.propertyChainAxiom)]
            trip = sorted(ex.subject_objects(t), key=lambda so: (str(so[0]), str(so[1])))
            lines = [f"{qi(s_)} {qi(t)} {show(o_, ex)} ." for s_, o_ in trip[:6]]
            dl = sorted(((s_, o_) for (s_, p_, o_) in derived if p_ == t), key=lambda so: (str(so[0]), str(so[1])))
            lines += [f"{qi(s_)} {qi(t)} {show(o_, inf)} .   # derived by the rules" for s_, o_ in dl[:4]]
            d["ex_blocks"] = ["\n".join(lines)] if lines else []
            d["ex_n"] = len(trip) + len(dl)
        d["align"] = [{"rel": short(p_), "to": q(o_)} for p_, o_ in align.predicate_objects(t)
                      if isinstance(o_, URIRef) and p_ in (RDFS.subClassOf, RDFS.subPropertyOf, SKOS.closeMatch,
                                                           SKOS.exactMatch, SKOS.broadMatch, SKOS.narrowMatch,
                                                           OWL.equivalentClass, OWL.equivalentProperty)]
        pat = re.compile(r"iado:" + re.escape(n) + r"(?![A-Za-z0-9_])")
        d["cqs"] = [{"id": k, "text": v, "tests": len(cq_bodies[k])} for k, v in cq_text.items()
                    if any(pat.search(b) for b in cq_bodies[k])]
        named = {c_["id"] for c_ in d["cqs"]}
        d["cqs_via"] = [{"id": k, "text": cq_text[k], "props": sorted(v, key=str.lower)}
                        for k, v in sorted(cq_via.get(t, {}).items(), key=lambda kv: int(kv[0][2:]))
                        if k not in named] if info["kind"] == "class" else []
        d["rules"] = [{"id": k, "text": v[0]} for k, v in rules.items() if pat.search(v[1])]
        d["shapes"] = [{"id": k, "text": v[0]} for k, v in shapes.items() if pat.search(v[1])]
        data[n] = d

    ext = {}
    for t in set(allx.objects(None, None)) | set(allx.subjects(None, None)):
        if isinstance(t, URIRef) and not str(t).startswith(IADO) and str(t).startswith("http") \
                and not str(t).startswith("https://w3id.org/iado") \
                and not str(t).startswith("http://www.w3.org/2003/06/sw-vocab-status/"):
            ext[short(t)] = {"id": short(t), "iri": str(t),
                             "mapped_from": [{"rel": short(p_), "from": short(s_)} for s_, p_ in
                                             align.subject_predicates(t) if str(s_).startswith(IADO)],
                             "used_in": sorted({short(s_) for s_ in onto.subjects(None, t) if str(s_).startswith(IADO)})}

    # ---------- diagrams
    def fill_of(c):
        if c in terms:
            return CONC if terms[c]["kind"] == "concept" else CORE if terms[c]["module"] == "core" else FIELD
        return EXT

    def idnode(c, dashed=False):
        nid = short(c)
        extra = f', id="t-{esc(nid)}", tooltip="{esc(nid)}"'
        style = "rounded,filled,dashed" if dashed else "rounded,filled"
        f = fill_of(c)
        return node(nid, nid, f, dark=f != CONC, style=style, extra=extra)

    def svg(dot, chain=0):
        if chain:
            dot = subprocess.run(["unflatten", "-f", "-l", str(chain), "-c", str(chain)], input=dot, text=True,
                                 capture_output=True, check=True).stdout
        s = subprocess.run(["dot", "-Tsvg"], input=dot, text=True, capture_output=True, check=True).stdout
        return s[s.index("<svg"):]

    cls = lambda ms: {t for t, i in terms.items() if i["kind"] == "class" and i["module"] in ms}  # noqa: E731
    objp = lambda ms: {t for t, i in terms.items() if i["kind"] == "object property" and i["module"] in ms}  # noqa: E731
    fields = MODULES[1:]

    def hier(classes, title, clusters=False):
        dot = head(title, "click a box for its definition, examples and questions")
        shown = set()
        if clusters:
            for m in fields:
                ms = sorted((c for c in classes if terms[c]["module"] == m), key=short)
                if ms:
                    dot += f'  subgraph "cluster_{m}" {{ label="{FIELD_NAMES[m]}"; fontsize=13; color="#dddddd"; style=rounded;\n'
                    for c in ms:
                        dot += "  " + idnode(c)
                        shown.add(c)
                    dot += "  }\n"
        for c in sorted(classes, key=short):
            if c not in shown:
                dot += idnode(c)
                shown.add(c)
        for c in sorted(classes, key=short):
            for s_ in allx.objects(c, RDFS.subClassOf):
                if isinstance(s_, URIRef) and (s_ in onto.subjects(RDF.type, OWL.Class) or not str(s_).startswith(IADO)):
                    if s_ in align.objects(c, RDFS.subClassOf):
                        continue
                    if s_ not in shown:
                        dot += idnode(s_, dashed=True)
                        shown.add(s_)
                    dot += f'  "{esc(short(c))}" -> "{esc(short(s_))}" [arrowhead=onormal, color="#666666"];\n'
        return dot + "}\n"

    def props(prs, fill, title):
        dot = head(title, "click a box for a class, an arrow label for a property", extra=", overlap=false")
        seen, i = set(), 0
        for p_ in sorted(prs, key=short):
            for dd in members(onto, onto.value(p_, RDFS.domain)):
                for rr in members(onto, onto.value(p_, RDFS.range)):
                    for c in (dd, rr):
                        if c not in seen:
                            dot += idnode(c)
                            seen.add(c)
                    i += 1
                    dot += (f'  "{esc(short(dd))}" -> "{esc(short(rr))}" [label="{short(p_)}", color="{fill}", '
                            f'id="p-{short(p_)}-{i}", tooltip="{short(p_)}"];\n')
        return dot + "}\n"

    vdot = head("Value lists", "each green box is a value; the arrow points to the list (class) it belongs to")
    seen = set()
    for c in sorted((t for t, i in terms.items() if i["kind"] == "concept"), key=short):
        for k in onto.objects(c, RDF.type):
            if own(k):
                for x in (c, k):
                    if x not in seen:
                        vdot += idnode(x)
                        seen.add(x)
                vdot += f'  "{esc(short(c))}" -> "{esc(short(k))}" [arrowhead=empty, color="#666666"];\n'
    for p_ in sorted(t for t, i in terms.items() if i["kind"] == "object property"):
        for rr in members(onto, onto.value(p_, RDFS.range)):
            if rr in seen and terms.get(rr, {}).get("kind") == "class":
                for dd in members(onto, onto.value(p_, RDFS.domain)):
                    if dd not in seen:
                        vdot += idnode(dd, dashed=True)
                        seen.add(dd)
                    vdot += (f'  "{esc(short(dd))}" -> "{esc(short(rr))}" [label="{short(p_)}", color="{CORE}", '
                             f'id="p-{short(p_)}-v", tooltip="{short(p_)}"];\n')

    adot = head("Alignment to reused vocabularies", "solid = subclass / subproperty; dotted = close match")
    seen = set()
    for p_, style in ((RDFS.subClassOf, "solid"), (RDFS.subPropertyOf, "solid"), (SKOS.closeMatch, "dotted")):
        for s_, o_ in align.subject_objects(p_):
            if isinstance(s_, URIRef) and isinstance(o_, URIRef) and str(s_).startswith(IADO):
                for c in (s_, o_):
                    if c not in seen:
                        adot += idnode(c)
                        seen.add(c)
                adot += (f'  "{esc(short(s_))}" -> "{esc(short(o_))}" [style={style}, label="{short(p_)}", '
                         f'arrowhead={"onormal" if style == "solid" else "vee"}];\n')
    diagrams = [
        ("Core: documents and provisions", svg(props(objp(["core"]), CORE, "IADO core: classes and object properties"))),
        ("Core classes", svg(hier(cls(["core"]), "IADO core: class hierarchy"), 2)),
        ("Value lists", svg(vdot + "}\n", 3)),
        ("Field modules: classes", svg(hier(cls(fields), "IADO field modules: class hierarchy", clusters=True), 3)),
        ("Field modules: properties", svg(props(objp(fields), FIELD, "IADO field modules: object properties"))),
        ("Alignment", svg(adot + "}\n", 3)),
    ]

    meta = {"version": version, "made": datetime.date.today().isoformat(),
            "n": collections.Counter(d["kind"] for d in data.values()),
            "modules": [[m, FIELD_NAMES.get(m, "Core")] for m in MODULES],
            "cqs": len(cq_text), "tests": sum(len(v) for v in cq_bodies.values())}
    payload = json.dumps({"terms": data, "ext": ext, "meta": meta}, ensure_ascii=False).replace("</", "<\\/")
    tabs = "".join(f'<button class="tab" data-i="{i}">{html.escape(t)}</button>' for i, (t, _) in enumerate(diagrams))
    panes = "".join(f'<div class="pane" data-i="{i}"><div class="zoomwrap">{s}</div></div>'
                    for i, (_, s) in enumerate(diagrams))
    page = TEMPLATE.replace("%%TABS%%", tabs).replace("%%PANES%%", panes).replace("%%DATA%%", payload)
    page = page.replace("%%VERSION%%", html.escape(version))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {len(data)} terms)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IADO ontology explorer</title>
<style>
  :root { --core:#257de0; --field:#f47230; --conc:#00b894; --ext:#8a94a6; --ink:#1d2330; --muted:#5b6475; --line:#dfe3ea;
          --bg:#f6f7f9; --card:#ffffff; --accent:#257de0; }
  * { box-sizing:border-box; }
  body { margin:0; font:14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color:var(--ink);
         background:var(--bg); height:100vh; display:grid; grid-template-rows:auto 1fr;
         grid-template-columns:260px 1fr 340px; grid-template-areas:"head head head" "list main notes"; overflow:hidden; }
  #list, main, aside { min-height:0; }
  header { grid-area:head; padding:10px 16px; background:var(--card); border-bottom:1px solid var(--line);
           display:flex; align-items:baseline; gap:14px; flex-wrap:wrap; }
  header h1 { font-size:17px; margin:0; }
  header .sub { color:var(--muted); font-size:13px; }
  #list { grid-area:list; overflow:auto; background:var(--card); border-right:1px solid var(--line); padding:10px; }
  #list input { width:100%; padding:7px 9px; border:1px solid var(--line); border-radius:6px; font:inherit; }
  #list h3 { font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); margin:14px 0 4px; }
  #list button.term { display:flex; justify-content:space-between; width:100%; text-align:left; border:0;
           background:none; padding:3px 6px; border-radius:5px; font:inherit; color:var(--ink); cursor:pointer; }
  #list button.term:hover, #list button.term:focus-visible { background:#eef3fb; outline:none; }
  .dot { display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:6px; vertical-align:middle; }
  .badge { font-size:11px; background:#fff3c4; color:#6b5200; border-radius:9px; padding:0 6px; }
  main { grid-area:main; display:flex; flex-direction:column; min-width:0; }
  .tabs { display:flex; gap:4px; padding:8px 10px 0; flex-wrap:wrap; align-items:center; }
  .tab { border:1px solid var(--line); border-bottom:0; background:#eceff4; padding:6px 12px; border-radius:7px 7px 0 0;
         cursor:pointer; font:inherit; color:var(--ink); }
  .tab.on { background:var(--card); font-weight:600; }
  .zoom { margin-left:auto; display:flex; gap:4px; }
  .zoom button { border:1px solid var(--line); background:var(--card); border-radius:6px; padding:3px 9px; cursor:pointer; font:inherit; }
  .stage { flex:1; background:var(--card); border-top:1px solid var(--line); overflow:auto; position:relative; }
  .pane { display:none; padding:10px; }
  .pane.on { display:block; }
  .pane svg { display:block; height:auto; }
  .pane g.node, .pane g.edge { cursor:pointer; }
  .pane g.node:hover path, .pane g.node:hover polygon { stroke:#1d2330; stroke-width:2.5; }
  .pane g.edge:hover text { font-weight:700; fill:#000; }
  .pane g.hit path, .pane g.hit polygon { stroke:#ffbf00 !important; stroke-width:4 !important; }
  aside { grid-area:notes; background:var(--card); border-left:1px solid var(--line); display:flex; flex-direction:column; min-height:0; }
  aside .form { padding:12px; border-bottom:1px solid var(--line); }
  aside h2 { font-size:15px; margin:0 0 8px; }
  aside label { display:block; font-size:12px; color:var(--muted); margin:6px 0 2px; }
  aside input, aside select, aside textarea { width:100%; font:inherit; padding:6px 8px; border:1px solid var(--line); border-radius:6px; }
  aside textarea { min-height:90px; resize:vertical; }
  .row { display:flex; gap:6px; margin-top:8px; flex-wrap:wrap; }
  .btn { border:1px solid var(--line); background:#f3f5f8; border-radius:6px; padding:6px 10px; cursor:pointer; font:inherit; }
  .btn.primary { background:var(--accent); border-color:var(--accent); color:#fff; }
  .notes { overflow:auto; padding:10px 12px; flex:1; }
  .note { border:1px solid var(--line); border-radius:8px; padding:8px 10px; margin-bottom:8px; }
  .note.done { opacity:.55; }
  .note .h { display:flex; justify-content:space-between; gap:6px; font-size:12px; color:var(--muted); }
  .note .t { white-space:pre-wrap; margin:4px 0; }
  .note a { color:var(--accent); cursor:pointer; text-decoration:underline; }
  .kindtag { font-size:11px; border-radius:9px; padding:0 7px; color:#fff; }
  .k-change { background:#c2410c; } .k-question { background:#257de0; } .k-note { background:#5b6475; }
  dialog { border:0; border-radius:12px; padding:0; width:min(760px, 94vw); max-height:88vh; box-shadow:0 20px 60px rgba(0,0,0,.25); }
  dialog::backdrop { background:rgba(20,25,35,.35); }
  .dlg { padding:18px 22px; overflow:auto; max-height:88vh; }
  .dlg h2 { margin:0; font-size:20px; display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
  .pill { font-size:12px; font-weight:500; border-radius:10px; padding:1px 9px; color:#fff; }
  .iri { font:12px ui-monospace, Menlo, Consolas, monospace; color:var(--muted); margin:4px 0 10px; word-break:break-all; }
  .def { font-size:15px; margin:6px 0; }
  .dlg h4 { margin:14px 0 4px; font-size:13px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); }
  .chip { display:inline-block; border:1px solid var(--line); border-radius:12px; padding:1px 9px; margin:2px 3px 2px 0;
          font-size:13px; background:#f7f9fc; }
  button.chip { cursor:pointer; font:inherit; font-size:13px; color:var(--ink); }
  button.chip:hover { border-color:var(--accent); }
  pre { background:#f5f7fa; border:1px solid var(--line); border-radius:8px; padding:9px 11px; overflow:auto;
        font:12.5px/1.45 ui-monospace, Menlo, Consolas, monospace; margin:6px 0; white-space:pre; }
  table.mini { border-collapse:collapse; width:100%; }
  table.mini td { padding:3px 6px; border-bottom:1px solid var(--line); vertical-align:top; }
  .tabinfo { padding:8px 12px 2px; background:var(--card); border-top:1px solid var(--line); font-size:13.5px; }
  .tabinfo b { color:var(--ink); }
  .legend { display:flex; flex-wrap:wrap; gap:6px 16px; align-items:center; padding:7px 12px; font-size:12.5px;
            color:var(--muted); background:var(--card); border-top:1px solid var(--line); }
  .legend .li { display:inline-flex; align-items:center; gap:6px; }
  .legend svg { flex:none; }
  header .help { margin-left:auto; }
  .guide ol { padding-left:20px; margin:6px 0; } .guide li { margin:4px 0; }
  .guide table.mini td:first-child { width:56px; }
  .x { position:sticky; top:0; float:right; border:0; background:none; font-size:22px; cursor:pointer; color:var(--muted); }
  .muted { color:var(--muted); }
  @media (max-width: 1100px) { body { grid-template-columns:220px 1fr; grid-template-areas:"head head" "list main" "notes notes"; grid-template-rows:auto 1fr 40vh; } }
</style>
</head>
<body>
<header>
  <h1>IADO ontology explorer</h1>
  <span class="sub">version %%VERSION%% &middot; click a class box, an arrow label or a name in the list. Comments stay in this browser until you export them.</span>
  <button class="btn help" id="helpbtn">How to use and colours</button>
</header>

<nav id="list" aria-label="Terms">
  <input id="q" type="search" placeholder="Search terms and definitions" aria-label="Search terms">
  <div id="groups"></div>
</nav>

<main>
  <div class="tabs" role="tablist">%%TABS%%
    <span class="zoom"><button id="zout" title="Zoom out">&minus;</button><button id="zfit" title="Fit width">fit</button><button id="zin" title="Zoom in">+</button></span>
  </div>
  <div class="tabinfo" id="tabinfo" aria-live="polite"></div>
  <div class="legend" id="legend" aria-label="Colour legend"></div>
  <div class="stage" id="stage">%%PANES%%</div>
</main>

<aside aria-label="Comments">
  <div class="form">
    <h2>Comments and change requests</h2>
    <label for="cterm">About</label>
    <input id="cterm" list="termnames" placeholder="a term, or leave empty for a general comment">
    <datalist id="termnames"></datalist>
    <label for="ckind">Kind</label>
    <select id="ckind"><option value="change">Change request</option><option value="question">Question</option><option value="note">Note</option></select>
    <label for="ctext">Comment</label>
    <textarea id="ctext" placeholder="What should change, and why?"></textarea>
    <label for="cname">Your name</label>
    <input id="cname" placeholder="remembered in this browser">
    <div class="row">
      <button class="btn primary" id="cadd">Add comment</button>
      <button class="btn" id="cmd">Export (Markdown)</button>
      <button class="btn" id="cjson">Export (JSON)</button>
      <label class="btn" style="margin:0">Import<input id="cimp" type="file" accept=".json" hidden></label>
    </div>
    <div class="row"><label style="margin:0"><input type="checkbox" id="conly" style="width:auto"> only the term shown above</label></div>
  </div>
  <div class="notes" id="notes"></div>
</aside>

<dialog id="dlg"><div class="dlg" id="dlgbody"></div></dialog>

<script type="application/json" id="data">%%DATA%%</script>
<script>
(() => {
  const D = JSON.parse(document.getElementById('data').textContent);
  const T = D.terms, X = D.ext;
  const KEY = 'iado-explorer-comments-v1';
  const colour = t => t.kind === 'concept' ? 'var(--conc)' : t.module === 'core' ? 'var(--core)' : 'var(--field)';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch { return []; } };
  const save = c => localStorage.setItem(KEY, JSON.stringify(c));

  // ---------- term list
  const groups = [['Core classes', t => t.module==='core' && t.kind==='class'],
                  ['Core object properties', t => t.module==='core' && t.kind==='object property'],
                  ['Core datatype properties', t => t.module==='core' && t.kind==='datatype property'],
                  ['Core annotation properties', t => t.module==='core' && t.kind==='annotation property'],
                  ['Value lists', t => t.kind==='concept'],
                  ...D.meta.modules.slice(1).map(([m, name]) => [name, t => t.module===m && t.kind!=='concept'])];
  function renderList() {
    const q = document.getElementById('q').value.trim().toLowerCase();
    const counts = {}; load().forEach(c => { if (c.term) counts[c.term] = (counts[c.term]||0) + 1; });
    let h = '';
    for (const [name, f] of groups) {
      const xs = Object.values(T).filter(f).filter(t => !q || t.id.toLowerCase().includes(q) || (t.definition||'').toLowerCase().includes(q) || (t.label||'').toLowerCase().includes(q));
      if (!xs.length) continue;
      h += `<h3>${name} (${xs.length})</h3>`;
      for (const t of xs) h += `<button class="term" data-t="${esc(t.id)}"><span><span class="dot" style="background:${colour(t)}"></span>${esc(t.id)}</span>${counts[t.id] ? `<span class="badge" title="comments">${counts[t.id]}</span>` : ''}</button>`;
    }
    document.getElementById('groups').innerHTML = h || '<p class="muted">No term matches.</p>';
  }
  document.getElementById('q').addEventListener('input', renderList);
  document.getElementById('groups').addEventListener('click', e => { const b = e.target.closest('[data-t]'); if (b) open(b.dataset.t); });
  document.getElementById('termnames').innerHTML = Object.keys(T).map(k => `<option value="${esc(k)}">`).join('');

  // ---------- diagrams
  const tabs = [...document.querySelectorAll('.tab')], panes = [...document.querySelectorAll('.pane')];
  const zoom = panes.map(() => 1);
  let cur = 0;
  function show(i) { cur = i; tabs.forEach((t, j) => t.classList.toggle('on', i===j)); panes.forEach((p, j) => p.classList.toggle('on', i===j)); if (!panes[i].dataset.sized) fit(); }
  function applyZoom() { const s = panes[cur].querySelector('svg'); const w = +s.dataset.w; s.style.width = (w*zoom[cur]) + 'px'; }
  function fit() { const s = panes[cur].querySelector('svg'); const w = +s.dataset.w; const avail = document.getElementById('stage').clientWidth - 24; zoom[cur] = Math.min(1.2, avail / w); panes[cur].dataset.sized = 1; applyZoom(); }
  panes.forEach(p => { const s = p.querySelector('svg'); s.dataset.w = parseFloat(s.getAttribute('width')); s.removeAttribute('height'); });
  tabs.forEach((t, i) => t.addEventListener('click', () => show(i)));
  document.getElementById('zin').onclick = () => { zoom[cur] *= 1.25; applyZoom(); };
  document.getElementById('zout').onclick = () => { zoom[cur] /= 1.25; applyZoom(); };
  document.getElementById('zfit').onclick = fit;
  document.getElementById('stage').addEventListener('click', e => {
    const g = e.target.closest('g.node, g.edge'); if (!g) return;
    const id = g.id || '';
    if (id.startsWith('t-')) open(id.slice(2));
    else if (id.startsWith('p-')) open(id.slice(2).replace(/-\d+$/, ''));
  });
  window.addEventListener('resize', () => { panes.forEach(p => delete p.dataset.sized); fit(); });

  function highlight(id) {
    document.querySelectorAll('g.hit').forEach(g => g.classList.remove('hit'));
    const g = panes[cur].querySelector(`[id="t-${CSS.escape(id)}"]`);
    if (g) g.classList.add('hit');
  }

  // ---------- term pop-up
  const dlg = document.getElementById('dlg'), body = document.getElementById('dlgbody');
  const chip = r => r && r.own ? `<button class="chip" data-t="${esc(r.id)}">${esc(r.id)}</button>` : (r && X[r.id] ? `<button class="chip" data-x="${esc(r.id)}">${esc(r.id)}</button>` : `<span class="chip">${esc(r ? r.id : '')}</span>`);
  const chips = rs => (rs && rs.length) ? rs.filter(r => r && r.id).map(chip).join('') : '<span class="muted">none</span>';
  function section(title, inner) { return inner ? `<h4>${title}</h4>${inner}` : ''; }
  function open(id) {
    const t = T[id];
    if (!t) { if (X[id]) return openExt(id); return; }
    highlight(id);
    const n = load().filter(c => c.term === id).length;
    let h = `<button class="x" aria-label="Close" data-close>&times;</button>
      <h2>${esc(t.id)} <span class="pill" style="background:${colour(t)}">${esc(t.module)} ${esc(t.kind)}</span></h2>
      <div class="iri">${esc(t.iri)}</div>
      ${(t.label && t.label !== t.id) || t.hindi || t.alt.length ? `<div class="muted">label: ${esc(t.label)}${t.alt.length ? ' (also ' + t.alt.map(esc).join(', ') + ')' : ''}${t.hindi ? ' &middot; Hindi: ' + esc(t.hindi) : ''}</div>` : ''}
      <div class="def">${esc(t.definition) || '<span class="muted">No definition.</span>'}</div>`;
    if (t.comment) h += `<p class="muted">${esc(t.comment)}</p>`;
    if (t.note) h += `<p class="muted">${esc(t.note)}</p>`;
    if (t.examples_text.length) h += section('Example from the definition', t.examples_text.map(s => `<p>&ldquo;${esc(s)}&rdquo;</p>`).join(''));
    if (t.kind === 'class') {
      h += section('Place in the hierarchy', `<table class="mini"><tr><td>subclass of</td><td>${chips(t.super)}</td></tr><tr><td>subclasses</td><td>${chips(t.sub)}</td></tr>${t.disjoint.length ? `<tr><td>disjoint with</td><td>${chips(t.disjoint)}</td></tr>` : ''}${t.disjoint_union ? `<tr><td>split into</td><td>${chips(t.disjoint_union)}</td></tr>` : ''}</table>`);
      if (t.values && t.values.length) h += section('Values of this list', chips(t.values));
      const outs = t.out.map(o => `<tr><td><button class="chip" data-t="${esc(o.p)}">${esc(o.p)}</button></td><td>${o.to.length ? '&rarr; ' + o.to.map(chip).join('') : '<span class="muted">&rarr; an IADO class (annotation)</span>'}</td></tr>`).join('');
      const ins = t.in.map(o => `<tr><td>${o.from.map(chip).join('') || '<span class="muted">any</span>'} &rarr;</td><td><button class="chip" data-t="${esc(o.p)}">${esc(o.p)}</button></td></tr>`).join('');
      h += section('Properties from this class', outs ? `<table class="mini">${outs}</table>` : '');
      h += section('Properties pointing to this class', ins ? `<table class="mini">${ins}</table>` : '');
      h += section('In the example graphs' + esc(t.ex_via || ''), t.ex_blocks.length ? t.ex_blocks.map(b => `<pre>${esc(b)}</pre>`).join('') : '<p class="muted">Not used in the examples.</p>');
    } else if (t.kind === 'concept') {
      h += section('Value list', `<table class="mini"><tr><td>a value of</td><td>${chips(t.of)}</td></tr><tr><td>list</td><td>${chips(t.scheme)}</td></tr></table>`);
      h += section(`In the example graphs${t.ex_n ? ` (${t.ex_n} uses)` : ''}`, t.ex_blocks.length ? t.ex_blocks.map(b => `<pre>${esc(b)}</pre>`).join('') : '<p class="muted">Not used in the examples.</p>');
    } else {
      h += section('Use', `<table class="mini"><tr><td>domain (from)</td><td>${chips(t.domain)}</td></tr><tr><td>range (to)</td><td>${chips(t.range)}</td></tr>${t.super.length ? `<tr><td>subproperty of</td><td>${chips(t.super)}</td></tr>` : ''}${t.sub.length ? `<tr><td>subproperties</td><td>${chips(t.sub)}</td></tr>` : ''}${t.inverse.length ? `<tr><td>inverse</td><td>${chips(t.inverse)}</td></tr>` : ''}${t.traits.length ? `<tr><td>characteristics</td><td>${t.traits.map(x => `<span class="chip">${esc(x)}</span>`).join('')}</td></tr>` : ''}${t.chains.length ? `<tr><td>property chain</td><td>${t.chains.map(x => `<span class="chip">${esc(x)}</span>`).join('')}</td></tr>` : ''}</table>`);
      h += section(`In the example graphs${t.ex_n ? ` (${t.ex_n} uses)` : ''}`, t.ex_blocks.length ? t.ex_blocks.map(b => `<pre>${esc(b)}</pre>`).join('') : '<p class="muted">Not used in the examples.</p>');
    }
    if (t.align.length) h += section('Alignment to other vocabularies', `<table class="mini">${t.align.map(a => `<tr><td>${esc(a.rel)}</td><td>${chip({id: a.to.replace(/^<|>$/g,''), own:false})}</td></tr>`).join('')}</table>`);
    h += section('Competency questions that name it', t.cqs.length ? `<table class="mini">${t.cqs.map(c => `<tr><td><b>${esc(c.id)}</b></td><td>${esc(c.text)}${c.tests > 1 ? ` <span class="muted">(${c.tests} tests)</span>` : ''}</td></tr>`).join('')}</table>` : '<p class="muted">None.</p>');
    if (t.kind === 'class') h += section(`Competency questions that use it through its properties${t.cqs_via.length ? ` (${t.cqs_via.length})` : ''}`, t.cqs_via.length ? `<p class="muted">The query does not name the class, but uses a property whose domain or range is this class or one of its subclasses.</p><table class="mini">${t.cqs_via.map(c => `<tr><td><b>${esc(c.id)}</b></td><td>${esc(c.text)}<br>${c.props.map(x => chip({id: x, own: true})).join('')}</td></tr>`).join('')}</table>` : '<p class="muted">None.</p>');
    if (t.rules.length || t.shapes.length) h += section('Rules and checks that use it', `<table class="mini">${t.rules.map(r => `<tr><td><b>${esc(r.id)}</b></td><td>${esc(r.text)}</td></tr>`).join('')}${t.shapes.map(r => `<tr><td><b>${esc(r.id)}</b></td><td>${esc(r.text)}</td></tr>`).join('')}</table>`);
    h += `<div class="row"><button class="btn primary" data-comment="${esc(t.id)}">Comment on ${esc(t.id)}</button>${n ? `<span class="muted" style="align-self:center">${n} comment${n>1?'s':''} already</span>` : ''}</div>`;
    body.innerHTML = h; if (!dlg.open) dlg.showModal(); body.scrollTop = 0;
  }
  function openExt(id) {
    const x = X[id];
    let h = `<button class="x" aria-label="Close" data-close>&times;</button><h2>${esc(id)} <span class="pill" style="background:var(--ext)">reused vocabulary</span></h2><div class="iri">${esc(x.iri)}</div>
      <p>This term belongs to another vocabulary. IADO reuses it or maps its own terms to it.</p>`;
    if (x.mapped_from.length) h += section('IADO terms mapped to it', `<table class="mini">${x.mapped_from.map(m => `<tr><td><button class="chip" data-t="${esc(m.from)}">${esc(m.from)}</button></td><td>${esc(m.rel)}</td></tr>`).join('')}</table>`);
    if (x.used_in.length) h += section('IADO terms that refer to it', x.used_in.map(u => `<button class="chip" data-t="${esc(u)}">${esc(u)}</button>`).join(''));
    h += `<div class="row"><button class="btn primary" data-comment="${esc(id)}">Comment on ${esc(id)}</button></div>`;
    body.innerHTML = h; if (!dlg.open) dlg.showModal();
  }
  body.addEventListener('click', e => {
    const b = e.target.closest('[data-t],[data-x],[data-close],[data-comment]'); if (!b) return;
    if (b.dataset.close !== undefined) return dlg.close();
    if (b.dataset.comment) { dlg.close(); const f = document.getElementById('cterm'); f.value = b.dataset.comment; renderNotes(); document.getElementById('ctext').focus(); return; }
    open(b.dataset.t || b.dataset.x);
  });
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });

  // ---------- comments
  const nameBox = document.getElementById('cname');
  nameBox.value = localStorage.getItem(KEY + '-name') || '';
  nameBox.addEventListener('change', () => localStorage.setItem(KEY + '-name', nameBox.value));
  function renderNotes() {
    const only = document.getElementById('conly').checked, term = document.getElementById('cterm').value.trim();
    const cs = load().filter(c => !only || c.term === term).sort((a, b) => b.time.localeCompare(a.time));
    document.getElementById('notes').innerHTML = cs.length ? cs.map(c => `
      <div class="note ${c.done ? 'done' : ''}" data-id="${esc(c.id)}">
        <div class="h"><span><span class="kindtag k-${esc(c.kind)}">${esc({change:'change request',question:'question',note:'note'}[c.kind])}</span>
          ${c.term ? `<a data-open="${esc(c.term)}">${esc(c.term)}</a>` : 'general'}</span><span>${esc(c.time.slice(0,16).replace('T',' '))}</span></div>
        <div class="t">${esc(c.text)}</div>
        <div class="h"><span>${esc(c.name || '')}</span><span><a data-done>${c.done ? 'reopen' : 'mark done'}</a> &middot; <a data-del>delete</a></span></div>
      </div>`).join('') : '<p class="muted">No comments yet. Click a term, then "Comment on ...", or write one above.</p>';
    renderList();
  }
  document.getElementById('cadd').onclick = () => {
    const text = document.getElementById('ctext').value.trim(); if (!text) return document.getElementById('ctext').focus();
    const cs = load();
    cs.push({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), term: document.getElementById('cterm').value.trim(),
              kind: document.getElementById('ckind').value, text, name: nameBox.value.trim(), time: new Date().toISOString(), done: false });
    save(cs); document.getElementById('ctext').value = ''; renderNotes();
  };
  document.getElementById('conly').onchange = renderNotes;
  document.getElementById('cterm').addEventListener('input', () => { if (document.getElementById('conly').checked) renderNotes(); });
  document.getElementById('notes').addEventListener('click', e => {
    const n = e.target.closest('.note'); if (!n) return;
    if (e.target.dataset.open) return open(e.target.dataset.open);
    const cs = load(), i = cs.findIndex(c => c.id === n.dataset.id); if (i < 0) return;
    if (e.target.hasAttribute('data-del')) { if (confirm('Delete this comment?')) cs.splice(i, 1); }
    else if (e.target.hasAttribute('data-done')) cs[i].done = !cs[i].done;
    else return;
    save(cs); renderNotes();
  });
  function download(name, text, type) { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type})); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); }
  const stamp = () => new Date().toISOString().slice(0, 10);
  document.getElementById('cjson').onclick = () => download(`iado-comments-${stamp()}.json`, JSON.stringify({ontology: 'IADO', version: D.meta.version, comments: load()}, null, 1), 'application/json');
  document.getElementById('cmd').onclick = () => {
    const cs = load().sort((a, b) => (a.term || '~').localeCompare(b.term || '~') || a.time.localeCompare(b.time));
    let md = `# Comments on IADO ${D.meta.version} (${stamp()})\n\n`;
    let last = null;
    for (const c of cs) {
      const t = c.term || 'General';
      if (t !== last) { md += `\n## ${t}\n\n`; last = t; }
      md += `- **${({change:'Change request',question:'Question',note:'Note'})[c.kind]}**${c.done ? ' (done)' : ''}, ${c.name || 'anonymous'}, ${c.time.slice(0,10)}: ${c.text.replace(/\n/g, '\n  ')}\n`;
    }
    download(`iado-comments-${stamp()}.md`, md, 'text/markdown');
  };
  document.getElementById('cimp').onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    try {
      const inc = JSON.parse(await f.text()).comments || [];
      const cs = load(), ids = new Set(cs.map(c => c.id));
      let n = 0; for (const c of inc) if (c && c.id && !ids.has(c.id)) { cs.push(c); n++; }
      save(cs); renderNotes(); alert(`${n} comment(s) imported.`);
    } catch { alert('This file is not a comments export.'); }
    e.target.value = '';
  };

  // ---------- legends
  const box = (fill, dashed) => `<svg width="30" height="16" aria-hidden="true"><rect x="1" y="1" width="28" height="14" rx="5" fill="${fill}" stroke="${dashed ? '#333' : fill}" stroke-width="1.2" ${dashed ? 'stroke-dasharray="3 2"' : ''}/></svg>`;
  const arrow = (colour, kind) => `<svg width="40" height="16" aria-hidden="true"><line x1="2" y1="8" x2="${kind === 'sub' ? 29 : 31}" y2="8" stroke="${colour}" stroke-width="1.6" ${kind === 'dot' ? 'stroke-dasharray="2 3"' : ''}/>${kind === 'sub' ? `<polygon points="29,3 38,8 29,13" fill="white" stroke="${colour}" stroke-width="1.3"/>` : `<polygon points="31,4 38,8 31,12" fill="${colour}"/>`}</svg>`;
  const item = (sw, text) => `<span class="li">${sw}${text}</span>`;
  const C = {core: '#257de0', field: '#f47230', conc: '#00b894', ext: '#8a94a6', grey: '#666666'};
  const LEGENDS = [
    [item(box(C.core), 'IADO core class'), item(box(C.ext), 'class from a reused vocabulary (ORG, PROV-O, QUDT)'),
     item(arrow(C.core, 'prop'), 'object property, from domain to range (click its label)')],
    [item(box(C.core), 'IADO core class'), item(box(C.ext, true), 'class from a reused vocabulary'),
     item(arrow(C.grey, 'sub'), 'subclass of (points to the more general class)')],
    [item(box(C.conc), 'a value of a list'), item(box(C.core), 'the list (a class of SKOS concepts)'),
     item(box(C.core, true), 'class that uses the list'), item(arrow(C.core, 'prop'), 'property whose values come from the list')],
    [item(box(C.field), 'field module class'), item(box(C.core, true), 'core class it specialises'),
     item(box(C.ext, true), 'class from a reused vocabulary'), item(arrow(C.grey, 'sub'), 'subclass of')],
    [item(box(C.field), 'field module class'), item(box(C.core), 'IADO core class'), item(box(C.ext), 'reused vocabulary'),
     item(arrow(C.field, 'prop'), 'field module object property, from domain to range')],
    [item(box(C.core), 'IADO class or property'), item(box(C.ext), 'term of the reused vocabulary'),
     item(arrow(C.grey, 'sub'), 'subclass / subproperty of (a logical link)'), item(arrow(C.grey, 'dot'), 'close match (similar meaning, no logical effect)')],
  ];
  const COMMON = item('<svg width="30" height="16" aria-hidden="true"><rect x="2" y="2" width="26" height="12" rx="5" fill="none" stroke="#ffbf00" stroke-width="3"/></svg>', 'the term you opened last');
  const TABINFO = [
    '<b>Core: documents and provisions.</b> The heart of IADO. An <i>AdministrativeDocument</i> holds <i>Provisions</i>; a provision <i>has an item</i> (an allowance, a fee, an export benefit) and is <i>applicable to</i> a <i>Group</i>, and its <i>Values</i> carry the amounts, units and conditions. Documents have numbered parts; a <i>TextAmendment</i> changes the words of a part. Each fact can carry an <i>EvidenceSpan</i> of source text in a <i>SourceCopy</i>. Each arrow is an object property from its domain to its range. The arrows that loop on AdministrativeDocument, Provision and Value are the change relations (revises, supersedes, replaces, modifies, revisesValue, ...).',
    '<b>Core classes.</b> The class hierarchy of the core: administrative documents and their forms (office memorandum, circular, ...), document parts, provisions, values and conditions, items (Entitlement, Charge), groups, bodies (central authorities, statutory bodies, institutions), events, and the provenance classes (source document, source copy, evidence span, activities). These hold for any field of government work.',
    '<b>Value lists.</b> The closed lists of the core, as SKOS concepts: the subject domains and characteristics (corrigendum, addendum) of a document, the kind and modality of a provision, the kind of a part, the operation of a text amendment, the type of a condition, and the status of a document. Each list is a class; its values are fixed individuals. Document forms are classes, not list values.',
    '<b>Field modules: classes.</b> One frame per domain module (service, pay, finance, trade, insurance, education, committees, events, and the optional legal module with acts, rules, regulations and their parts). Every class specialises a core class (Group, Item, Event, a kind of body) or a legal instrument, so a document of any field is described the same way: a vacancy or a course is an item whose terms provisions set, an appointment or a transfer is an event that a provision makes.',
    '<b>Field modules: properties.</b> The object properties the field modules add: who holds which post, what a vacancy is for, which body offers a course, who insures, and the details of events and committees.',
    '<b>Alignment.</b> How IADO relates to the vocabularies it reuses (ELI, PROV-O, DOLCE/DUL, W3C ORG, QUDT, SKOS). Solid arrows are logical links (subclass or subproperty), so a tool that knows the other vocabulary can use IADO data. Dotted arrows are close matches that carry no logical weight.',
  ];
  const showLegend = i => { document.getElementById('tabinfo').innerHTML = TABINFO[i]; document.getElementById('legend').innerHTML = '<b style="color:var(--ink)">Colours:</b> ' + LEGENDS[i].join('') + COMMON; };
  tabs.forEach((t, i) => t.addEventListener('click', () => showLegend(i)));

  // ---------- guide
  const GUIDE = `<button class="x" aria-label="Close" data-close>&times;</button>
    <div class="guide">
    <h2>How to use this page</h2>
    <p class="muted">IADO models the administrative documents of Indian public bodies (office memoranda, circulars, notifications, office orders, public and trade notices, ...), the provisions inside them, the values they set, how later documents change earlier ones, and the source text behind each fact. This page shows every class, property and list value of version ${esc(D.meta.version)}, with ${D.meta.cqs} competency questions (${D.meta.tests} tests), and lets you comment on them.</p>
    <h4>Look around</h4>
    <ol>
      <li><b>Tabs above the diagram.</b> A short text under the tabs says what the open tab shows. Start with <i>Core: documents and provisions</i>, the heart of the model. <i>Core classes</i> and <i>Field modules: classes</i> show the class hierarchies, <i>Value lists</i> the fixed lists (subject domains, kinds, modalities, ...), <i>Field modules: properties</i> the links the field modules add, <i>Alignment</i> how IADO maps to ELI, PROV-O, DOLCE, ORG and QUDT.</li>
      <li><b>Zoom</b> with &minus;, <i>fit</i> and + at the right of the tabs. Scroll to move around a large diagram.</li>
      <li><b>Click a box</b> for a class, or <b>the label on an arrow</b> for a property. A box opens with the definition, its place in the hierarchy, what it links to, real examples from the example graphs, and the competency questions, rules and checks that use it.</li>
      <li>Inside that box, <b>every grey name is a link</b> to that term. Press Esc or &times; to close.</li>
      <li><b>The list on the left</b> holds all terms. Type in the search field to filter by name or by words in the definition.</li>
    </ol>
    <h4>Comment</h4>
    <ol>
      <li>Open a term and press <b>Comment on ...</b>, or type a term name in <i>About</i> (leave it empty for a general comment).</li>
      <li>Choose the kind: <b>change request</b> (something should change), <b>question</b>, or <b>note</b>. Write the comment and your name, then press <b>Add comment</b>.</li>
      <li>Comments are listed on the right, newest first. Tick <i>only the term shown above</i> to see the comments on one term. Use <i>mark done</i> when a point is settled.</li>
      <li><b>Comments are kept only in this browser on this computer.</b> To send them, press <b>Export (Markdown)</b> for a readable list, or <b>Export (JSON)</b> for a file that can be imported again with <b>Import</b>.</li>
    </ol>
    <h4>Colours and shapes</h4>
    <table class="mini">
      <tr><td>${box(C.core)}</td><td>IADO core: documents, forms, provisions, values, items, groups, bodies, provenance and the change relations</td></tr>
      <tr><td>${box(C.field)}</td><td>IADO field modules: service, pay, finance, trade, insurance, education, committees, events</td></tr>
      <tr><td>${box(C.conc)}</td><td>a value of a fixed list (a form, a kind, a modality, ...)</td></tr>
      <tr><td>${box(C.ext)}</td><td>term of another vocabulary that IADO reuses or maps to</td></tr>
      <tr><td>${box(C.core, true)}</td><td>dashed border: a class from another module or vocabulary, shown for context</td></tr>
      <tr><td>${arrow(C.grey, 'sub')}</td><td>hollow arrow head: subclass of (or subproperty of), pointing to the more general term</td></tr>
      <tr><td>${arrow(C.core, 'prop')}</td><td>filled arrow head with a label: an object property, from its domain to its range. Blue for core, orange for field module properties.</td></tr>
      <tr><td>${arrow(C.grey, 'dot')}</td><td>dotted: close match to another vocabulary, similar meaning without logical effect</td></tr>
      <tr><td><span class="kindtag k-change">change request</span></td><td>comment kinds: <span class="kindtag k-change">change request</span> <span class="kindtag k-question">question</span> <span class="kindtag k-note">note</span></td></tr>
      <tr><td><span class="badge">2</span></td><td>in the list on the left: the number of comments on a term</td></tr>
    </table>
    <h4>Good to know</h4>
    <p>Lines marked <code># derived by the rules</code> in the examples are not written by hand. The SPARQL rules (R0 to R9) add them, for example the silent replacement of the 28% DA rate by the 31% rate, value by value. A competency question is general (document N, group G, ...); its tests fix the parameters on the example graphs.</p>
    <div class="row"><button class="btn primary" data-close>Start exploring</button></div>
    </div>`;
  function openGuide() { body.innerHTML = GUIDE; if (!dlg.open) dlg.showModal(); body.scrollTop = 0; localStorage.setItem(KEY + '-guide-seen', '1'); }
  document.getElementById('helpbtn').onclick = openGuide;

  show(0); showLegend(0); renderNotes();
  if (!localStorage.getItem(KEY + '-guide-seen')) openGuide();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
