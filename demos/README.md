# Measured ML Demos

Self-built demonstration work on the public 20 Newsgroups dataset
(headers/footers/quotes removed), 4 categories: Technology, Sports, Medical,
Politics. Held-out test sets were never used in training. Every number is in
the linked `results.json`, produced by the linked `train.py`.

| Demo | Method | Train / Test | Baseline | Held-out accuracy | Macro F1 |
|---|---|---|---|---|---|
| [Demo 1 — Document routing](demo1-document-routing/) | TF-IDF (1–2 grams) + logistic regression | 2,240 / 1,492 | 26.6% majority class | **86.6%** | 0.864 |
| [Demo 2 — LoRA fine-tune](demo2-lora-distilbert/) | LoRA r=8 on DistilBERT; 741,124 / 66,956,548 params trainable (1.107%) | 2,000 / 500 | 26.6% untrained head | **88.0%** | 0.877 |

Each demo folder contains `train.py`, `results.json` (full per-class metrics
and confusion matrix), and `report.html`. Model weights and virtualenvs are
not committed; rerun `train.py` to reproduce.

```bash
pip install scikit-learn
python3 demos/demo1-document-routing/train.py

pip install torch transformers peft scikit-learn
python3 demos/demo2-lora-distilbert/train.py
```
