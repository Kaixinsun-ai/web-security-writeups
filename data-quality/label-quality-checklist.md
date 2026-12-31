# Label-Quality Checklist

## Before annotation

- [ ] Rubric has named dimensions, decision rules, and worked examples
      (including at least one boundary case and one over-refusal case).
- [ ] Dataset deduplicated (exact + near-duplicate) — see
      [`semantic_dedup.py`](semantic_dedup.py).
- [ ] Train/test leakage checked: no near-duplicate clusters split across
      train and test.
- [ ] Category balance reviewed against the failure taxonomy; rare but
      severe categories (S1) deliberately represented, not left to chance.
- [ ] Annotators calibrated on a gold set with known labels; agreement with
      gold measured before production labeling.
- [ ] Tie / "cannot decide" is an allowed label with a reason code, so
      forced choices do not inject noise.

## During annotation

- [ ] Per-dimension agreement tracked, not just overall agreement.
- [ ] Disagreements sampled and triaged (ambiguous rubric / real boundary /
      missed detail) — see
      [`../ai-evaluation/annotator-disagreement.md`](../ai-evaluation/annotator-disagreement.md).
- [ ] Gold items injected blind at a steady rate to detect drift.
- [ ] Margin recorded (`clear` vs `slight`) on pairwise rankings.
- [ ] Annotator workload and speed monitored; sudden speed-ups correlate
      with label collapse.

## After annotation

- [ ] Label distribution compared with expectation; unexplained shifts
      investigated before training.
- [ ] Disagreed and adjudicated items retained with rationale, not deleted.
- [ ] Failure labels counted with denominators and severities; S1 reported
      separately, never averaged away.
- [ ] A held-out slice re-labeled by a second annotator to estimate label
      error rate; reported alongside any model metric trained on the data.
- [ ] Dataset versioned: rubric version, dedup threshold, and adjudication
      log recorded with the data.
