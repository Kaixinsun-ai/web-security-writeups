# Data Quality

Label quality decides model quality. This section covers the two cheapest
high-leverage checks before annotation or training: semantic deduplication
and label-quality review.

## Contents

- [`semantic_dedup.py`](semantic_dedup.py) — dependency-free Python tool that
  finds exact and near-duplicate texts (normalized token shingles + Jaccard
  similarity) and reports duplicate clusters. Use it before annotation so
  budget is not spent labeling the same item five times, and before training
  so one pattern is not silently overweighted.
- [`test_semantic_dedup.py`](test_semantic_dedup.py) — unit tests.
- [`label-quality-checklist.md`](label-quality-checklist.md) — pre-annotation
  and post-annotation quality checklist.

## Run it

```bash
# Demo on built-in sample data
python3 data-quality/semantic_dedup.py --demo

# Your own file: one text per line
python3 data-quality/semantic_dedup.py --input items.txt --threshold 0.8

# Tests
python3 -m unittest discover -s data-quality -p 'test_*.py' -v
```

## Why deduplicate before labeling

1. **Budget:** near-duplicates consume annotation slots that boundary cases
   need (see [`../ai-evaluation/boundary-pair-annotation.md`](../ai-evaluation/boundary-pair-annotation.md)).
2. **Balance:** a duplicated pattern looks like a frequent pattern; training
   and evaluation both skew toward it.
3. **Leakage:** near-duplicates split across train/test inflate measured
   accuracy. Deduplicate before splitting, or cluster-aware split.
