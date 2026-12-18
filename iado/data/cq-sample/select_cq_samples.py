"""
Pick the 2 most typical OMs of every department cluster (data/clusters/assignments.csv) for the
CQ elicitation tool: rank cluster members by cosine to the cluster centroid (same TF-IDF space as
scripts/cluster_departments.py), preferring OMs with a real subject line and enough text.

Writes <out>/samples.json (one entry per selected OM). Reads only.
--ranks picks which typicality ranks to take (default 1,2; the second set uses --ranks 3,4
--out data/cq_tool_set2). Clusters with fewer members give fewer OMs.
"""
import argparse, csv, json
from pathlib import Path

import numpy as np

import cluster_departments as cd

OUT = Path("data/cq_tool")
PER_CLUSTER = 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ranks", default="1,2", help="typicality ranks to take, e.g. 3,4")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    ranks = [int(x) for x in args.ranks.split(",")]
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    assign = [r for r in csv.DictReader(open(cd.OUT / "assignments.csv")) if r["cluster"] != "" and not r["note"]]
    lab_of = {r["path"]: int(r["cluster"]) for r in assign}
    label_txt = {(r["department"], int(r["cluster"])): r["cluster_label"] for r in assign}
    names_f = cd.OUT / "cluster_names.json"  # from scripts/name_clusters.py, if run
    cnames = json.load(open(names_f)) if names_f.exists() else {}
    last = {}
    for l in open(cd.REC):
        r = json.loads(l)
        last[r["path"]] = r
    out = []
    for dept in sorted({r["department"] for r in assign}):
        docs = []
        for r in last.values():
            if r["source"] != dept or r["path"] not in lab_of:
                continue
            t = cd.clean(Path(r["text_path"]).read_text(errors="ignore"))
            s = cd.subject_line(t, r.get("link_text", ""), r["path"])
            docs.append(dict(r, text=t, subject=s, topic=cd.topic_text(t, s)))
        if len(docs) >= cd.MIN_DOCS:
            _, vec, _ = cd.cluster_dept(dept, docs)
            X = vec.transform([d["topic"] for d in docs])
        else:
            X = None
        for c in sorted({lab_of[d["path"]] for d in docs}):
            idx = [i for i, d in enumerate(docs) if lab_of[d["path"]] == c]
            if X is not None:
                cen = np.asarray(X[idx].mean(0)).ravel()
                cen /= np.linalg.norm(cen) or 1
                sim = {i: float(X[i].toarray().ravel() @ cen) for i in idx}
            else:
                sim = {i: 0.0 for i in idx}

            def key(i):
                d = docs[i]
                good = (not d["subject"].startswith("[file]")) + (len(d["text"].strip()) >= 400)
                return (good, sim[i])
            ordered = sorted(idx, key=key, reverse=True)
            for rank in ranks:
                if rank > len(ordered):
                    continue
                i = ordered[rank - 1]
                d = docs[i]
                out.append({"id": f"{dept}-c{c}-{rank}", "department": dept, "cluster": c,
                            "cluster_label": label_txt.get((dept, c), ""), "cluster_size": len(idx),
                            "cluster_name": cnames.get(f"{dept}:{c}", {}).get("name", ""),
                            "rank": rank, "similarity": round(sim[i], 3), "path": d["path"],
                            "text_path": d["text_path"], "text_source": d["text_source"],
                            "type": d["type"], "subject": d["subject"]})
    json.dump(out, open(out_dir / "samples.json", "w"), indent=1, ensure_ascii=False)
    print(len(out), "OMs from", len({(o["department"], o["cluster"]) for o in out}), "clusters")


if __name__ == "__main__":
    main()
