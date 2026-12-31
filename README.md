# AI Model Evaluation & Red Teaming — Portfolio

Public work by **[@adreanbrera-cmyk](https://github.com/adreanbrera-cmyk)**:
AI model evaluation, RLHF response ranking, adversarial (red team) testing of
LLMs, data-quality review, and hands-on web security research.

Everything here is **self-built demonstration work** — methods, rubrics,
runnable code, and measured results from public datasets. No client work, no
invented metrics: every number below links to the code and results file that
produced it, so anyone can rerun and check.

## What's inside

| Section | What it shows |
|---|---|
| [`ai-evaluation/`](ai-evaluation/) | RLHF response-ranking rubric with worked examples, failure taxonomy, annotator-disagreement analysis, boundary-pair annotation method |
| [`red-teaming/`](red-teaming/) | Defensive LLM test methodology: jailbreak, instruction-hierarchy, indirect prompt injection, and over-refusal test categories with safe test prompts and a scoring sheet |
| [`data-quality/`](data-quality/) | Semantic deduplication + label-quality checklist, with a runnable, tested Python script |
| [`demos/`](demos/) | Two measured ML demos (below) with code, results, and HTML reports |
| [`writeups/`](writeups/) | Web security writeups (web cache deception, self-built attack-chain lab) |
| [`tools/`](tools/), [`lab/`](lab/), [`tests/`](tests/) | Cache-header tool, local labs, automated tests |
| [`methodology/`](methodology/) | Authorized-testing checklist |

## Measured demo results

Both demos use the public 20 Newsgroups dataset (headers/footers/quotes
removed), 4 categories (Technology, Sports, Medical, Politics), held-out test
sets never seen in training.

| Demo | Method | Baseline | Held-out accuracy | Macro F1 | Evidence |
|---|---|---|---|---|---|
| [Demo 1 — Document routing](demos/demo1-document-routing/) | TF-IDF (1–2 grams) + logistic regression | 26.6% (majority class) | **86.6%** (1,492 docs) | 0.864 | [`results.json`](demos/demo1-document-routing/results.json) · [`train.py`](demos/demo1-document-routing/train.py) · [`report.html`](demos/demo1-document-routing/report.html) |
| [Demo 2 — LoRA fine-tune](demos/demo2-lora-distilbert/) | LoRA (r=8) on DistilBERT, 1.107% of parameters trainable (741,124 / 66,956,548) | 26.6% (untrained head) | **88.0%** (500 docs) | 0.877 | [`results.json`](demos/demo2-lora-distilbert/results.json) · [`train.py`](demos/demo2-lora-distilbert/train.py) · [`report.html`](demos/demo2-lora-distilbert/report.html) |

## How to run

```bash
# Data-quality deduplication tool + tests (pure Python 3, no dependencies)
python3 data-quality/semantic_dedup.py --help
python3 -m unittest discover -s data-quality -p 'test_*.py' -v

# Web security tool/lab tests (pure Python 3)
python3 -m unittest discover -s tests -v

# Demo 1 (needs scikit-learn)
pip install scikit-learn
python3 demos/demo1-document-routing/train.py

# Demo 2 (needs torch, transformers, peft, scikit-learn; downloads base model)
pip install torch transformers peft scikit-learn
python3 demos/demo2-lora-distilbert/train.py
```

## Web security writeups

| # | Title | Topic | Status |
|---|-------|-------|--------|
| 1 | [Web cache deception via path mapping](writeups/01-web-cache-deception-path-mapping.md) | Web cache deception | Lab solved |
| 2 | [Reading cache behaviour before exploiting it](writeups/02-cache-behaviour-investigation-notes.md) | Web cache deception, investigation notes | In progress |
| 3 | [Reproducing cache deception locally, and proving the fix](writeups/03-reproducing-cache-deception-locally.md) | Local simulator, remediation verification | Complete, tested |
| 4 | [Building an OSCP-style attack chain, stage by stage](writeups/04-oscp-style-attack-chain-lab.md) | Self-built multi-stage lab | Complete, tested |

## Rules I work by

1. **Authorization first.** I only test systems I own, lab environments built
   for testing, or targets covered by a written scope.
2. **Evidence over claims.** A finding or a metric is only published with the
   request/response or the code/results that prove it.
3. **Honest status.** Solved is marked solved; unfinished is marked in
   progress, with what is still unknown stated plainly.
4. **No real user data.** Lab accounts and synthetic/public data only.
5. **Defensive red teaming.** LLM tests here measure and label failure modes
   so they can be fixed; test prompts are safe, non-operational probes.

## Certifications

- **Certified Network Security Fundamentals (CNSF)** — Red Team Leaders, issued December 31, 2026. [Certificate PDF](certifications/certified_certificate.pdf) · [Verify](https://courses.redteamleaders.com/exam-completion/afcdd77e64f1d62d)

## Contact

Through this GitHub account: [@adreanbrera-cmyk](https://github.com/adreanbrera-cmyk)
