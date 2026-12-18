"""
Department-wise subject clusters of the crawled OMs (input: data/om_text/_records.jsonl from
scripts/extract_om_text.py).

Per department (= crawl source: doe, icmr, cbse, ...):
  1. keep issuance types (office memorandum, office order, circular, notification, notice);
     set aside Hindi-only texts and near-duplicates (cosine >= 0.9 on TF-IDF) with a note;
  2. text = subject line x3 + body, with the letterhead, reference numbers, file codes, names
     after honorifics, signature and distribution blocks removed (so clusters follow subjects,
     not signatories); TF-IDF (1-2 grams, English words of 3+ letters, boilerplate stop words) -> LSA (<=100 dims)
     -> L2 normalisation, so k-means works on cosine geometry;
  3. k-means for k = 2..min(10, n/5); among k whose smallest cluster has >= 5 documents, keep the
     smallest k whose cosine silhouette is within 5% of the best (silhouette on text tends to creep
     up with k, so the plain maximum would almost always pick the cap);
  4. label each cluster with its most distinctive terms and show example subject lines.

Writes data/clusters/assignments.csv, silhouette.csv and report.md. Reads nothing else.
"""
import json, re, csv
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import normalize

REC = Path("data/om_text/_records.jsonl")
OUT = Path("data/clusters")
KEEP = {"office_memorandum", "office_order", "circular", "notification", "notice"}
K_MAX, MIN_SIZE, MIN_DOCS, SEED, PARSIMONY = 10, 5, 10, 20261210, 0.95
# Second-level split of a department's largest (catch-all) cluster: dept -> (k, merges). The largest
# cluster is re-clustered on its own TF-IDF with k sub-clusters, then the smallest sub-cluster is
# merged into its nearest one `merges` times. ICMR (user decision, 2026-12-04): 8 + 2 = 10 clusters;
# k=4 gives pensions/finance, assessment/recruitment, duty orders, APAR; APAR merges into assessment.
SUBSPLIT = {"icmr": (4, 1)}

BOILER = """government india ministry department office memorandum order circular notification notice dated
date new delhi sir madam subject reg regarding ref copy forwarded information necessary action secretary
undersigned directed hereby kindly please shri smt dr prof registrar director deputy joint under section
officer officers council board commission university institute central national bhawan marg road floor
building tel phone fax email mail www gov nic website signed yours faithfully issued approval competent
authority concerned file letter even reference above mentioned following accordingly may also shall
page illegible hindi english sd year years month day days january february march april may june july
august september october november december estt admn adm hqrs hqs secy goi adg ddg dhr int cir misc inv
hlt lsmgr sec addl dir asst dept govt pps encl annexure enclosure dte div sh mrs ms mr
pdf com org gmail http https html fwd nanakramguda hyderabad gachibowli vasant kunj nelson mandela
pusa krishi bhavan nirman shastri bhawan janpath ramalingaswami ansari nagar box dethi""".split()
DEPT_WORDS = {"doe": "expenditure finance", "icmr": "icmr medical research", "cbse": "cbse secondary education",
              "icar": "icar agricultural agriculture", "aicte": "aicte technical", "kvs": "kvs kendriya vidyalaya sangathan",
              "irdai": "irdai insurance regulatory development authority", "dgft": "dgft foreign trade commerce",
              "ugc": "ugc grants", "csir": "csir scientific industrial hrdg", "iacs": "iacs cultivation science"}


def clean(t):
    t = re.sub(r"--- PAGE \d+ ---", " ", t)
    # e-sign stamps ("Digitally signed by <name> Date: ...", "Signature Not Verified") name the signer
    t = re.sub(r"(?is)digitally\s+signed\s+by.{0,70}?(?:date\s*:?\s*[\d.:/\- ]{8,25}(?:ist)?|\n\s*\n|$)", " ", t)
    t = re.sub(r"(?i)signature\s+not\s+verified|signed\s+by\s*:?", " ", t)
    return t.replace("[illegible]", " ")


def hindi_share(t):
    dev = len(re.findall(r"[ऀ-ॿ]", t))
    lat = len(re.findall(r"[A-Za-z]", t))
    return dev / max(1, dev + lat)


GENERIC = re.compile(r"(?i)^\W*(download|view|open document|hindi|english|click here|read more|pdf)\b")


def subject_line(t, link_text, path):
    m = re.search(r"(?im)\b(?:sub(?:ject)?|विषय)\s*[:\-.]+[ \t]*(.*)$", t)
    if m:
        s = m.group(1).strip()
        if len(s) < 8:  # subject text on the next line
            nxt = t[m.end():].lstrip().split("\n", 1)[0]
            s = f"{s} {nxt}".strip()
        if len(s) >= 8:
            return re.sub(r"\s+", " ", s)[:140]
    if link_text and not GENERIC.match(link_text) and len(link_text) > 12:
        return re.sub(r"\s+", " ", link_text)[:140]
    return "[file] " + re.sub(r"[_\-]+", " ", Path(path).stem)[:120]


HONORIFIC = re.compile(r"\b(?:Shri|Smt|Sh|Dr|Prof|Mr|Mrs|Ms|Kum|Sri)\.?\s+(?:[A-Z][\w.]*\.?\s*){1,4}")
TAIL = re.compile(r"(?im)^\s*(?:copy\s+(?:to|forwarded)|distribution\b|yours\s+(?:faithfully|sincerely)|"
                  r"to\s*[,:]?\s*$|(?:with\s+)?(?:warm\s+|best\s+|kind\s+)?regards\b|thanking\s+you|"
                  r"encl(?:osure)?s?\b|\(\s*[A-Z][\w.]*(?:\s+[A-Z][\w.]*){0,4}\s*\)\s*$)")
REFLINE = re.compile(r"(?im)^\s*(?:f\.?\s*no|no|ref(?:erence)?(?:\.?\s*no)?|file\s+no|d\.?o\.?\s*no)\b.*$")
CODE = re.compile(r"\b[\w.()-]*(?:/[\w.()-]+){2,}\b")  # IRDA/INT/CIR/123/2020, 16/59/2024-Admn


def topic_text(t, subject):
    """Subject line (weighted x3) plus the body, without what names a person or a file."""
    m = re.search(r"(?im)\b(?:sub(?:ject)?|विषय)\s*[:\-.]+", t)
    body = t[m.end():] if m else t           # drop the letterhead above the subject line
    cut = TAIL.search(body, 40)              # signature, distribution list, copy-to block
    if cut:
        body = body[:cut.start()]
    body = REFLINE.sub(" ", body)
    body = re.sub(r"\S+@\S+|https?://\S+|www\.\S+", " ", body)  # e-mail addresses, URLs
    for rx in (HONORIFIC, CODE):
        body = rx.sub(" ", body)
        subject = rx.sub(" ", subject)
    subject = "" if subject.startswith("[file]") else subject
    return " ".join([subject] * 3 + [body])


def learned_names(docs):
    """Person-name words of one department, learned from the places they follow an honorific
    (Shri/Smt/Sh/Dr/...), so the same names can be dropped where they stand alone (signature
    lines, email sign-offs, 'distribute between X and Y')."""
    names = Counter()
    for d in docs:
        for m in HONORIFIC.finditer(d["text"]):
            for w in re.findall(r"[A-Za-z]{3,}", m.group(0))[1:]:
                names[w.lower()] += 1
    common = ENGLISH_STOP_WORDS | set(BOILER)
    cand = {w for w, c in names.items() if c >= 2 and w not in common}
    lower = Counter(w for d in docs for w in re.findall(r"\b[a-z]{3,}\b", d["text"]) if w in cand)
    # a name is (almost) never written in lower case; titles such as 'assistant' are
    return {w for w in cand if lower[w] <= 0.1 * names[w]}


def cluster_dept(dept, docs):
    if len(docs) < MIN_DOCS:  # too few to vectorise or cluster: one group
        return {"n_in": len(docs), "n": len(docs), "dups": {}, "keep": list(range(len(docs))), "curve": {},
                "k": 1, "labels": np.zeros(len(docs), int)}, None, None
    stop = list(ENGLISH_STOP_WORDS | set(BOILER) | set(DEPT_WORDS.get(dept, "").split()) | learned_names(docs))
    vec = TfidfVectorizer(token_pattern=r"(?u)\b[a-zA-Z]{3,}\b", lowercase=True, stop_words=stop,
                          ngram_range=(1, 2), min_df=2, max_df=0.5, sublinear_tf=True)
    X = vec.fit_transform([d["topic"] for d in docs])
    # near-duplicates: keep the first of any pair with cosine >= 0.9
    S = (X @ X.T).toarray()
    np.fill_diagonal(S, 0)
    keep, dup_of = [], {}
    for i in range(len(docs)):
        j = next((j for j in keep if S[i, j] >= 0.9), None)
        if j is None:
            keep.append(i)
        else:
            dup_of[i] = j
    Xk = X[keep]
    n = len(keep)
    res = {"n_in": len(docs), "n": n, "dups": dup_of, "keep": keep, "curve": {}}
    if n < MIN_DOCS:
        res.update(k=1, labels=np.zeros(n, int))
        return res, vec, Xk
    dims = max(2, min(100, Xk.shape[1] - 1, n - 1))
    Z = normalize(TruncatedSVD(dims, random_state=SEED).fit_transform(Xk))
    fits = {}
    for k in range(2, min(K_MAX, n // MIN_SIZE) + 1):
        lab = KMeans(k, n_init=20, random_state=SEED).fit_predict(Z)
        sil = silhouette_score(Z, lab, metric="cosine")
        smallest = Counter(lab).most_common()[-1][1]
        res["curve"][k] = (round(float(sil), 3), smallest)
        fits[k] = (smallest >= MIN_SIZE, sil, lab)
    # silhouette on text usually keeps creeping up with k, so take the smallest k whose silhouette
    # is within PARSIMONY of the best (among k whose smallest cluster has >= MIN_SIZE documents)
    valid = {k: v for k, v in fits.items() if v[0]} or fits
    if not valid:  # n between MIN_DOCS and 2*MIN_SIZE
        res.update(k=1, labels=np.zeros(n, int))
    else:
        top = max(v[1] for v in valid.values())
        k = min(k for k, v in valid.items() if v[1] >= PARSIMONY * top)
        res.update(k=k, labels=valid[k][2])
    return res, vec, Xk


def subsplit(dept, docs, k, merges, names):
    """Re-cluster one cluster's documents; returns sub-labels 0..k-merges-1, vectoriser, matrix.
    `names` are the department-wide learned names (a subset alone would miss many)."""
    stop = list(ENGLISH_STOP_WORDS | set(BOILER) | set(DEPT_WORDS.get(dept, "").split()) | names)
    vec = TfidfVectorizer(token_pattern=r"(?u)\b[a-zA-Z]{3,}\b", lowercase=True, stop_words=stop,
                          ngram_range=(1, 2), min_df=2, max_df=0.5, sublinear_tf=True)
    X = vec.fit_transform([d["topic"] for d in docs])
    Z = normalize(TruncatedSVD(max(2, min(100, X.shape[1] - 1, len(docs) - 1)), random_state=SEED).fit_transform(X))
    lab = KMeans(k, n_init=20, random_state=SEED).fit_predict(Z)
    sil = float(silhouette_score(Z, lab, metric="cosine"))
    for _ in range(merges):  # fold the smallest sub-cluster into the one with the nearest centroid
        ids = sorted(set(lab), key=lambda c: (lab == c).sum())
        small, rest = ids[0], ids[1:]
        cen = {c: normalize(Z[lab == c].mean(0, keepdims=True))[0] for c in set(lab)}
        lab[lab == small] = max(rest, key=lambda c: float(cen[small] @ cen[c]))
    remap = {c: i for i, c in enumerate(sorted(set(lab), key=lambda c: -(lab == c).sum()))}
    return np.array([remap[c] for c in lab]), vec, X, round(sil, 3)


def top_terms(vec, Xk, labels, c, m=8):
    terms = np.array(vec.get_feature_names_out())
    mask = labels == c
    score = np.asarray(Xk[mask].mean(0)).ravel() - np.asarray(Xk.mean(0)).ravel()
    return [t for t in terms[np.argsort(-score)[:m]]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    last = {}
    for l in open(REC):  # re-runs (--redo) append a newer record for the same PDF: keep the last
        r = json.loads(l)
        last[r["path"]] = r
    recs = list(last.values())
    by = {}
    for r in recs:
        by.setdefault(r["source"], []).append(r)
    rows, sil_rows = [], []
    md = ["# Department-wise clusters of crawled OMs", "",
          f"Input: {REC} ({len(recs)} PDFs). Types kept: {', '.join(sorted(KEEP))}. "
          f"k chosen per department in 2..{K_MAX}: smallest k with cosine silhouette >= {PARSIMONY} x the best, "
          f"smallest cluster >= {MIN_SIZE}.", ""]
    summary = ["| Department | PDFs | issuance type | Hindi-only | near-dup | clustered | k | silhouette |",
               "|---|---|---|---|---|---|---|---|"]
    sections = []
    for dept in sorted(by):
        allr = by[dept]
        iss = [r for r in allr if r["type"] in KEEP]
        docs, hindi = [], []
        for r in iss:
            t = clean(Path(r["text_path"]).read_text(errors="ignore"))
            subj = subject_line(t, r.get("link_text", ""), r["path"])
            r = dict(r, text=t, subject=subj, topic=topic_text(t, subj))
            (hindi if hindi_share(t) > 0.6 else docs).append(r)
        for r in hindi:
            rows.append({**base(r), "cluster": "", "cluster_label": "", "note": "hindi_only"})
        if not docs:
            summary.append(f"| {dept} | {len(allr)} | {len(iss)} | {len(hindi)} | 0 | 0 | - | - |")
            continue
        res, vec, Xk = cluster_dept(dept, docs)
        labels, keep = res["labels"], res["keep"]
        labs = {}
        sec = [f"## {dept.upper()}", ""]
        if res["curve"]:
            sec.append("Silhouette by k (smallest cluster): " +
                       ", ".join(f"k={k}: {s} ({m})" for k, (s, m) in res["curve"].items()))
            for k, (s, m) in res["curve"].items():
                sil_rows.append({"department": dept, "k": k, "silhouette": s, "smallest_cluster": m,
                                 "chosen": int(k == res["k"])})
        sec += ["", f"Chosen k = {res['k']} on {res['n']} documents.", ""]
        sub_terms, sub_note = {}, {}
        if dept in SUBSPLIT and res["k"] > 1:
            sk, merges = SUBSPLIT[dept]
            big = Counter(labels).most_common(1)[0][0]
            idx = [i for i in range(len(keep)) if labels[i] == big]
            sl, svec, sX, ssil = subsplit(dept, [docs[keep[i]] for i in idx], sk, merges, learned_names(docs))
            new_ids = [big] + list(range(res["k"], res["k"] + sl.max()))
            labels = labels.copy()
            for i, c in zip(idx, sl):
                labels[i] = new_ids[c]
            for c in range(sl.max() + 1):
                sub_terms[new_ids[c]] = top_terms(svec, sX, sl, c)
                sub_note[new_ids[c]] = f" (second-level split of the largest cluster, {len(idx)} docs)"
            sec += [f"Second-level split: the largest cluster ({len(idx)} docs) was re-clustered with k={sk} "
                    f"(silhouette {ssil}) and the smallest sub-cluster merged into its nearest {merges} time(s), "
                    f"giving {res['k']} + {sl.max()} = {res['k'] + sl.max()} clusters.", ""]
            res["k1"] = res["k"]
            res["k"] += sl.max()
            res["labels"] = labels
        for c in range(res["k"]):
            members = [docs[keep[i]] for i in range(len(keep)) if labels[i] == c]
            terms = sub_terms.get(c) or (top_terms(vec, Xk, labels, c) if res["k"] > 1 else [])
            labs[c] = ", ".join(terms[:4])
            sec.append(f"**Cluster {c}** ({len(members)} docs){sub_note.get(c, '')}: {', '.join(terms)}")
            for mbr in members[:3]:
                sec.append(f"- {mbr['subject']}")
            sec.append("")
        sections += sec
        for i, idx in enumerate(keep):
            rows.append({**base(docs[idx]), "cluster": int(labels[i]), "cluster_label": labs[int(labels[i])], "note": ""})
        for i, j in res["dups"].items():
            rows.append({**base(docs[i]), "cluster": int(labels[keep.index(j)]),
                         "cluster_label": labs[int(labels[keep.index(j)])],
                         "note": f"near_dup_of {docs[j]['path']}"})
        k1 = res.get("k1", res["k"])
        sil = res["curve"].get(k1, ("-",))[0]
        kshow = f"{k1}+{res['k'] - k1}={res['k']}" if k1 != res["k"] else res["k"]
        summary.append(f"| {dept} | {len(allr)} | {len(iss)} | {len(hindi)} | {len(res['dups'])} | {res['n']} | {kshow} | {sil} |")
    md += summary + [""] + sections
    (OUT / "report.md").write_text("\n".join(md))
    with open(OUT / "assignments.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "silhouette.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["department", "k", "silhouette", "smallest_cluster", "chosen"])
        w.writeheader()
        w.writerows(sil_rows)
    print("\n".join(summary))


def base(r):
    return {"department": r["source"], "path": r["path"], "type": r["type"], "type_source": r["type_source"],
            "text_source": r["text_source"], "subject": r.get("subject", "")}


if __name__ == "__main__":
    main()
