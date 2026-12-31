# Boundary-Pair Annotation Method

Human labels are the expensive part of evaluation and RLHF data. This method
spends them where they change model behavior: near the decision boundary.

## Why

- Examples far from the boundary (obviously good vs obviously bad) confirm
  what the model already knows. Their labels carry little gradient and less
  information.
- Near-boundary pairs (both responses plausible, one better for a nameable
  reason) define where the boundary actually sits.
- Duplicate and near-duplicate items waste budget twice: once labeling, once
  overweighting one pattern in training.

## Pipeline

1. **Semantic deduplication first.** Cluster near-identical prompts/items
   before annotation; keep one representative per cluster plus deliberate
   variants. Runnable tool: [`../data-quality/semantic_dedup.py`](../data-quality/semantic_dedup.py).
2. **Score difficulty cheaply.** Use model confidence, response-pair
   similarity, or a small model's disagreement with the main model to rank
   items by expected boundary proximity.
3. **Annotate the boundary band.** Send the hardest slice to human
   annotators with the decomposed rubric
   ([`rlhf-ranking-rubric.md`](rlhf-ranking-rubric.md)); auto-label or skip
   the obvious tail, with spot checks.
4. **Construct pairs, not singles.** For each boundary prompt, pair responses
   that differ in exactly one rubric dimension where possible (correct but
   format-breaking vs format-perfect but incomplete). Single-dimension pairs
   teach clean preferences.
5. **Keep disagreement.** Boundary items will split annotators; triage per
   [`annotator-disagreement.md`](annotator-disagreement.md) instead of
   discarding.
6. **Verify coverage.** After annotation, check category balance against the
   failure taxonomy; a boundary set that only covers style teaches style.

## Budget sketch (illustrative, not a client metric)

Given 10,000 candidate items and budget for 1,000 human labels:
deduplicate first (often removes a large near-duplicate share), rank by
difficulty, label the top boundary band, spot-check 5% of the auto-labeled
tail. The same budget buys far more boundary signal than random sampling,
where most labels land on easy items.
