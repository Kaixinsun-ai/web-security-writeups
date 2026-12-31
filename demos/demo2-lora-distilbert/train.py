"""Demo 2: LoRA fine-tuning of DistilBERT for news topic classification.

Before: base distilbert-base-uncased with a randomly initialized,
untrained classification head (plus a majority-class baseline).
After: the same model LoRA-fine-tuned (peft, r=8) on 2,000 public
documents, evaluated on 500 held-out documents never seen in training.
Data: 20 Newsgroups (public), 4 categories, headers/footers/quotes removed.
Zero cost, CPU only. Run: python train.py
"""
import json, random, time
from collections import Counter

import torch
from peft import LoraConfig, TaskType, get_peft_model
from sklearn.datasets import fetch_20newsgroups
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

SEED = 42
random.seed(SEED); torch.manual_seed(SEED)
torch.set_num_threads(4)

CATS = ["comp.graphics", "rec.sport.baseball", "sci.med", "talk.politics.misc"]
LABELS = {"comp.graphics": "Technology", "rec.sport.baseball": "Sports",
          "sci.med": "Medical", "talk.politics.misc": "Politics"}
import os
MODEL = "./model" if os.path.isdir("./model") else "distilbert-base-uncased"
MODEL_NAME = "distilbert-base-uncased"
MAX_LEN, BATCH, EPOCHS, LR = 128, 16, 1, 2e-4
N_TRAIN, N_TEST = 2000, 500

train_all = fetch_20newsgroups(subset="train", categories=CATS,
                               remove=("headers", "footers", "quotes"))
test_all = fetch_20newsgroups(subset="test", categories=CATS,
                              remove=("headers", "footers", "quotes"))
names = [LABELS[c] for c in train_all.target_names]

def subset(ds, n):
    idx = list(range(len(ds.data))); random.Random(SEED).shuffle(idx)
    idx = sorted(idx[:n])
    return [ds.data[i] for i in idx], [int(ds.target[i]) for i in idx]

train_texts, train_y = subset(train_all, N_TRAIN)
test_texts, test_y = subset(test_all, N_TEST)

tok = AutoTokenizer.from_pretrained(MODEL)
def encode(texts):
    enc = tok(texts, truncation=True, max_length=MAX_LEN)
    return enc["input_ids"]

def pad_batch(seqs):
    m = max(len(x) for x in seqs)
    ids = torch.tensor([x + [0]*(m-len(x)) for x in seqs])
    mask = torch.tensor([[1]*len(x) + [0]*(m-len(x)) for x in seqs])
    return ids, mask

test_enc = encode(test_texts)
train_enc = encode(train_texts)

def evaluate(model):
    model.eval(); preds = []
    with torch.no_grad():
        for i in range(0, len(test_y), 32):
            ids, mask = pad_batch(test_enc[i:i+32])
            logits = model(input_ids=ids, attention_mask=mask).logits
            preds += logits.argmax(-1).tolist()
    return preds

# ---- Before: base model, untrained classification head ----
base = AutoModelForSequenceClassification.from_pretrained(
    MODEL, num_labels=4, id2label=dict(enumerate(names)),
    label2id={n: i for i, n in enumerate(names)})
base_pred = evaluate(base)
base_acc = accuracy_score(test_y, base_pred)
majority = Counter(train_y).most_common(1)[0][0]
majority_acc = accuracy_score(test_y, [majority] * len(test_y))
total_params = sum(p.numel() for p in base.parameters())

# ---- LoRA fine-tune ----
lora_cfg = LoraConfig(task_type=TaskType.SEQ_CLS, r=8, lora_alpha=16,
                      lora_dropout=0.1, target_modules=["q_lin", "v_lin"],
                      modules_to_save=["pre_classifier", "classifier"])
model = get_peft_model(base, lora_cfg)
trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
model.print_trainable_parameters()

opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
order = list(range(len(train_y))); random.Random(SEED).shuffle(order)
t0 = time.time(); model.train(); losses = []
for ep in range(EPOCHS):
    for i in range(0, len(order), BATCH):
        b = order[i:i+BATCH]
        ids, mask = pad_batch([train_enc[j] for j in b])
        out = model(input_ids=ids, attention_mask=mask,
                    labels=torch.tensor([train_y[j] for j in b]))
        out.loss.backward(); opt.step(); opt.zero_grad()
        losses.append(float(out.loss))
        if len(losses) % 10 == 0:
            print(f"step {len(losses)}/{len(order)//BATCH+1} loss {losses[-1]:.4f} elapsed {time.time()-t0:.0f}s", flush=True)
train_s = time.time() - t0

t0 = time.time(); pred = evaluate(model)
infer_ms = (time.time() - t0) / len(test_y) * 1000

results = {
    "task": "News topic classification (4 categories) via LoRA fine-tuning",
    "base_model": MODEL_NAME, "method": "LoRA (peft) r=8, alpha=16, target q_lin/v_lin, classifier head trained",
    "dataset": "20 Newsgroups (public), headers/footers/quotes removed",
    "train_size": len(train_y), "test_size": len(test_y), "categories": names,
    "majority_baseline_accuracy": round(majority_acc, 4),
    "before_base_model_untrained_head_accuracy": round(base_acc, 4),
    "after_lora_accuracy": round(accuracy_score(test_y, pred), 4),
    "after_lora_macro_f1": round(f1_score(test_y, pred, average="macro"), 4),
    "per_class": classification_report(test_y, pred, target_names=names, output_dict=True),
    "confusion_matrix": confusion_matrix(test_y, pred).tolist(),
    "total_params": total_params, "trainable_params": trainable,
    "trainable_pct": round(100 * trainable / total_params, 3),
    "epochs": EPOCHS, "batch_size": BATCH, "max_len": MAX_LEN, "lr": LR,
    "train_seconds": round(train_s, 1),
    "inference_ms_per_doc": round(infer_ms, 2),
    "final_train_loss": round(sum(losses[-10:]) / len(losses[-10:]), 4),
    "examples": [
        {"text": test_texts[i][:220].replace("\n", " ").strip(),
         "true": names[test_y[i]], "predicted": names[pred[i]]}
        for i in range(0, len(test_y), max(1, len(test_y)//6))[:6]
    ],
}
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)

# ---- report.html ----
r = results
rows = "".join(
    f"<tr><td>{k}</td><td>{v['precision']:.2f}</td><td>{v['recall']:.2f}</td>"
    f"<td>{v['f1-score']:.2f}</td><td>{int(v['support'])}</td></tr>"
    for k, v in r["per_class"].items() if k in r["categories"])
ex = "".join(
    f"<tr><td>{e['text'][:140]}…</td><td>{e['true']}</td><td>{e['predicted']}</td></tr>"
    for e in r["examples"])
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>LoRA Fine-Tuning — Case Study</title>
<style>body{{font-family:system-ui;max-width:860px;margin:40px auto;padding:0 20px;color:#1a1a1a;line-height:1.55}}table{{border-collapse:collapse;width:100%;margin:16px 0}}td,th{{border:1px solid #ddd;padding:8px;text-align:left}}.big{{font-size:2.2em;font-weight:700}}.cards{{display:flex;gap:16px;flex-wrap:wrap}}.card{{border:1px solid #ddd;border-radius:12px;padding:16px;flex:1;min-width:160px}}</style></head><body>
<h1>LoRA Fine-Tuning a Transformer</h1>
<p><b>Problem.</b> A general-purpose language model does not know a client's categories. Fine-tuning adapts it to the task; LoRA does it by training a small adapter instead of the whole model, so it is fast and cheap.</p>
<p><b>Method.</b> Base model <code>{MODEL_NAME}</code> ({r['total_params']/1e6:.0f}M parameters). LoRA adapter (r=8) on the attention projections plus a trained classification head: only {r['trainable_params']:,} trainable parameters ({r['trainable_pct']}% of the model). Trained {EPOCHS} epoch on {r['train_size']:,} public documents (20 Newsgroups, 4 categories: {', '.join(names)}), headers/footers/quotes removed. Evaluated on {r['test_size']:,} held-out documents never seen in training. CPU only, zero cost.</p>
<div class="cards">
<div class="card"><div class="big">{r['before_base_model_untrained_head_accuracy']*100:.1f}%</div>before: base model, untrained head</div>
<div class="card"><div class="big">{r['after_lora_accuracy']*100:.1f}%</div>after LoRA fine-tuning (held-out)</div>
<div class="card"><div class="big">{r['trainable_pct']}%</div>of parameters trained</div>
<div class="card"><div class="big">{r['train_seconds']/60:.1f} min</div>training time, CPU only</div></div>
<p>Majority-class baseline: {r['majority_baseline_accuracy']*100:.1f}%. Macro F1 after fine-tuning: {r['after_lora_macro_f1']:.3f}. Inference: {r['inference_ms_per_doc']} ms per document on CPU.</p>
<h2>Per-category results (after)</h2><table><tr><th>Category</th><th>Precision</th><th>Recall</th><th>F1</th><th>Test docs</th></tr>{rows}</table>
<h2>Sample predictions (held-out)</h2><table><tr><th>Document</th><th>True</th><th>Predicted</th></tr>{ex}</table>
<p><i>Self-built portfolio project on public data. The same recipe — held-out evaluation, baseline comparison, LoRA adapter, per-class metrics — is what a client fine-tuning job delivers, with the adapter file as the deliverable.</i></p>
</body></html>"""
with open("report.html", "w") as f:
    f.write(html)
print(json.dumps({k: r[k] for k in
      ["majority_baseline_accuracy", "before_base_model_untrained_head_accuracy",
       "after_lora_accuracy", "after_lora_macro_f1", "trainable_params",
       "total_params", "trainable_pct", "train_seconds",
       "inference_ms_per_doc"]}, indent=2))
