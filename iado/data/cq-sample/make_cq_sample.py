#!/usr/bin/env python
"""Reproduce the clustering and the two samples in this folder.

  python iado/data/cq-sample/make_cq_sample.py OUT_DIR      (from the project folder)

Uses cluster_departments.py and select_cq_samples.py (copied here) with their settings: seed 20261210,
k from 2 to min(10, n/5), the smallest k whose cosine silhouette is within 5% of the best among the k whose
smallest cluster has at least five notices, and no second-level split of any cluster. Notices are ranked by
cosine to their cluster centre, preferring notices with a real subject line and at least 400 characters of
text; the first sample takes ranks 1-2, the second ranks 3-4. The scripts read the project's text records
(data/om_text/_records.jsonl), which are not distributed; the texts themselves are in corpus/text/.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cluster_departments as cd
import select_cq_samples as sel

out = Path(sys.argv[1])
cd.SUBSPLIT = {}          # no second-level split (the run in this folder)
cd.OUT = out
cd.main()
for ranks, sub in (("1,2", "set1"), ("3,4", "set2")):
    sys.argv = ["select_cq_samples.py", "--ranks", ranks, "--out", str(out / sub)]
    sel.main()
