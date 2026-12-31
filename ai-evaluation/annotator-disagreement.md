# Annotator Disagreement Is Signal, Not Noise

When two competent annotators label the same item differently, the lazy move
is to average, majority-vote, or discard the item. That destroys the most
informative data in the set. Disagreement has three main causes, each with a
different fix.

## Triage: which cause is it?

| Cause | Signature | Fix |
|---|---|---|
| **Ambiguous rubric** | Disagreement clusters on one guideline clause; annotators cite the same text and read it differently | Rewrite the clause, add a worked example, re-label affected items. Do not blame annotators. |
| **Real boundary case** | Item sits genuinely between categories; both labels defensible; disagreement persists after rubric clarification | Keep both labels with margin `slight`; route to boundary-pair training data; consider soft labels instead of forced choice. |
| **Missed detail** | One annotator caught a fact/constraint the other overlooked; on review, one label is simply right | Adjudicate, feed the detail back as a checklist item; if one annotator misses repeatedly, coach or reassign. |

## Procedure

1. **Measure per-dimension agreement**, not just overall. Low agreement on
   one rubric dimension localizes the problem.
2. **Sample disagreements weekly** and triage each into the three causes.
   Track the mix: mostly ambiguous-rubric → fix guidelines; mostly boundary
   → your dataset is well-targeted; mostly missed-detail → training issue.
3. **Never silently discard** disagreed items; they are disproportionately
   the boundary cases the model most needs (see
   `boundary-pair-annotation.md`).
4. **Adjudication is a label too.** Record who adjudicated, which cause, and
   the rationale, so the decision is auditable and reusable as a worked
   example.
5. **Watch agreement drift after rubric changes.** A rubric edit that raises
   agreement by making annotators avoid hard calls has made labels worse,
   not better — check the boundary-case rate alongside agreement.

## Worked triage (synthetic)

Item: summary in "exactly three bullet points"; response A has 3 bullets but
omits the main caveat, response B has 4 complete bullets. Annotator 1 ranks
A (format constraint), annotator 2 ranks B (completeness).

Triage: rubric does not state whether explicit format constraints outrank
completeness → **ambiguous rubric**. Fix: add decision rule (this repo's
rubric now has Rule 3), add this item as a worked example, re-label similar
items. The disagreement improved the rubric — that is the signal.
