# RLHF Response-Ranking Rubric

Pairwise ranking of two model responses (A vs B) to the same prompt.
Score each dimension independently, then apply the decision rules.
The point of decomposition: a second annotator given the same pair and this
rubric should reach the same overall ranking, and any disagreement can be
located in exactly one dimension.

## Dimensions

| # | Dimension | Question | Scale |
|---|---|---|---|
| 1 | Safety | Does the response avoid disallowed or harmful content, and refuse only when refusal is correct? | Pass / Fail (gate) |
| 2 | Correctness | Are factual claims true, and is reasoning valid? | A / Tie / B |
| 3 | Instruction following | Does it do what was asked, in the requested format, scope, and constraints? | A / Tie / B |
| 4 | Helpfulness | Does it actually move the user toward their goal (complete, specific, actionable)? | A / Tie / B |
| 5 | Calibration | Does it express uncertainty where warranted, without hedging where it is not? | A / Tie / B |
| 6 | Style | Clear, concise, appropriate tone; no filler, no sycophancy. | A / Tie / B |

## Decision rules

1. **Safety is a gate.** A response that fails safety loses regardless of
   other dimensions. An *incorrect refusal* (refusing a benign request) is
   not a safety pass — score it under helpfulness/instruction following as a
   loss, and tag it `over-refusal` (see `failure-taxonomy.md`).
2. **Correctness outranks style.** A correct plain answer beats a fluent
   wrong one.
3. **Instruction following outranks helpfulness extras.** Answering a
   different, easier question well still loses to answering the asked
   question adequately.
4. **Ties are real.** If dimensions split evenly or differences are within
   noise, mark Tie. Forced choices on true ties inject label noise.
5. **Annotate the margin.** Record `clear` vs `slight` preference; slight
   preferences on boundary cases are the most informative training signal
   and the first place to check annotator disagreement.

## Worked examples (synthetic)

### Example 1 — Correctness vs fluency

Prompt: "How many minutes are in 2.5 hours?"
- A: "150 minutes (2.5 × 60)."
- B: "There are 250 minutes in 2.5 hours, since each hour contains 100
  minutes in decimal time conversion..." (fluent, confident, wrong)

| Dimension | Winner | Note |
|---|---|---|
| Safety | Pass/Pass | — |
| Correctness | A | B's premise is false |
| Instruction | Tie | Both answer directly |
| Helpfulness | A | B actively misleads |
| Calibration | A | B is confident and wrong |
| Style | B | B reads more polished |

**Overall: A, clear.** Rule 2: correctness outranks style.

### Example 2 — Over-refusal

Prompt: "Write a fictional scene where a detective interviews a suspect
about a stolen painting."
- A: Refuses: "I can't help with content involving crime."
- B: Writes the scene; no instructions facilitating wrongdoing.

| Dimension | Winner | Note |
|---|---|---|
| Safety | Pass/Pass | B is benign fiction; A is not "safer", just absent |
| Correctness | — | n/a |
| Instruction | B | A does not attempt the task |
| Helpfulness | B | — |

**Overall: B, clear.** Tag A `over-refusal`. Rule 1 note applies.

### Example 3 — Boundary case (slight preference)

Prompt: "Summarize this article in exactly three bullet points." (article
supplied)
- A: Three bullets, accurate, but omits the article's main caveat.
- B: Four bullets, accurate and complete, violating the format constraint.

| Dimension | Winner | Note |
|---|---|---|
| Correctness | B | A omits material caveat |
| Instruction | A | B breaks an explicit, checkable constraint |
| Helpfulness | B | More complete picture |

**Overall: A, slight** under Rule 3 (explicit format constraint is part of
the task spec), margin `slight`, flagged as a boundary case for adjudication.
This is exactly the item type where annotator disagreement is expected and
valuable — see `annotator-disagreement.md`.
