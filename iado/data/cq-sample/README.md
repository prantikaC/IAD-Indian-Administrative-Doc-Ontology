# Sample of notices for the competency questions

The notices of each portal were clustered separately, and two samples were drawn from the clusters.

| File | Content |
|---|---|
| `assignments.csv` | every retained notice with its corpus id (`doc_id`), form, subject and cluster |
| `report.md`, `silhouette.csv` | per portal: notices retained, the silhouette for each k, the chosen k and example subjects per cluster |
| `set1/samples.json` | first sample: the two notices nearest each cluster centre (ranks 1-2), 144 notices from 72 clusters |
| `set2/samples.json` | second sample: ranks 3-4, 143 notices (one cluster has only three notices) |
| `make_cq_sample.py`, `cluster_departments.py`, `select_cq_samples.py` | the scripts that produced these files |

Each sample entry gives the notice's `doc_id` and its text under the corpus folder (`corpus_text`, e.g.
`text/aicte/aicte-....txt`). The paper's Table 1 shows the first sample (72 clusters, 144 notices).

Method: subject line weighted three times, letterheads, reference numbers, names, signatures and distribution
lists removed; TF-IDF of one- and two-word terms; latent semantic analysis to at most 100 dimensions; k-means
for k from 2 to min(10, n/5) with seed 20261210; the smallest k whose cosine silhouette is within 5% of the best
among those whose smallest cluster has at least five notices (for KVS, with 11 notices, only k = 2 was possible,
and one of its clusters has three notices).

The document-specific questions from which the competency questions were derived were written by two annotators
on a sample drawn by the same procedure in an earlier run with a different random seed. Those questions are not
distributed.

To rerun, the project's text records (`data/om_text/_records.jsonl`) are needed; they are not part of this
package. The texts of the sampled notices are in `corpus/text/`.
