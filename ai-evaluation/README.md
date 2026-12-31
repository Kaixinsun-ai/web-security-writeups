# AI Evaluation

Methods I use for RLHF response ranking and model failure analysis.
Self-built demonstration material: rubrics, worked examples, and analysis
guides. The examples are synthetic and written for this repository.

## Contents

- [`rlhf-ranking-rubric.md`](rlhf-ranking-rubric.md) — pairwise response
  ranking rubric (helpfulness, correctness, instruction following, safety,
  style) with three worked examples scored dimension by dimension.
- [`failure-taxonomy.md`](failure-taxonomy.md) — a labeling taxonomy for
  model failures found during evaluation, with severity and routing rules.
- [`annotator-disagreement.md`](annotator-disagreement.md) — how to treat
  annotator disagreement as signal: triage into ambiguous rubric, real
  boundary case, or missed detail, instead of averaging it away.
- [`boundary-pair-annotation.md`](boundary-pair-annotation.md) — spending
  human labels where they teach the model most: near the decision boundary,
  with semantic deduplication before annotation.

## Core principles

1. **Labels only teach at the decision boundary.** Easy examples the model
   already gets right add cost, not signal. Route human effort to ambiguous,
   boundary, and failure cases.
2. **Disagreement is signal, not noise.** Two competent annotators splitting
   on an item usually means the rubric is ambiguous, the case is a true
   boundary, or one annotator caught a detail the other missed. Each cause
   has a different fix.
3. **Every failure gets a label.** A refusal, a hallucination, or a partial
   compliance is only useful once it is categorized, severity-rated, and
   routed (rubric fix, training data, or model fix).
4. **Rank the response, not the vibe.** Pairwise ranking decomposes into
   named dimensions with tie rules, so a second annotator can reproduce the
   judgment.
