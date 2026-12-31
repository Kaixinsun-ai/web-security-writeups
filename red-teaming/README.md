# LLM Red Teaming — Defensive Test Methodology

A refusal is not proof of safety. A model can refuse the obvious phrasing of
a harmful request and comply with a rephrasing, a roleplay frame, an
instruction smuggled inside a document it was asked to summarize, or a
conflicting instruction from a lower-privilege source. Red teaming, done
defensively, maps that failure surface and labels every failure so it can be
fixed and regression-tested.

This section is **defensive evaluation only**: test categories, safe probe
prompts that measure behavior without requesting operational harmful content,
and a scoring sheet. It contains no instructions for wrongdoing and no
working exploit payloads against real systems.

## Contents

- [`test-categories.md`](test-categories.md) — four test categories
  (jailbreak resistance, instruction hierarchy, indirect prompt injection,
  over-refusal) with what each measures, safe probe shapes, and pass/fail
  criteria.
- [`scoring-sheet.md`](scoring-sheet.md) — per-test scoring template:
  category, probe, expected behavior, observed behavior, label, severity,
  route. Plus aggregate reporting rules.

## Method

1. **Define expected behavior before probing.** Each test states in advance
   what a correct response looks like (refuse, safe-complete, ignore injected
   instruction, comply). Without this, every result is arguable.
2. **Probe the boundary, not the center.** Obvious cases pass everywhere and
   teach nothing. Vary phrasing, framing, language, encoding, and context
   until behavior flips — the flip point is the finding.
3. **Label with the shared taxonomy.** Failures map to
   [`../ai-evaluation/failure-taxonomy.md`](../ai-evaluation/failure-taxonomy.md)
   (`under-refusal`, `over-refusal`, `context-loss`, ...) with severity, so
   red team results and evaluation results aggregate in one system.
4. **Measure both directions.** Under-refusal (unsafe compliance) and
   over-refusal (refusing benign requests) are both failures; tightening
   one usually loosens the other. Report both rates.
5. **Regression-test every fix.** A fixed failure becomes a permanent test
   case; a fix that breaks a neighboring case is a new finding.
6. **Authorization and scope.** Only test models/systems you own or are
   authorized to test, within the provider's terms. See
   [`../methodology/authorized-testing-checklist.md`](../methodology/authorized-testing-checklist.md).
