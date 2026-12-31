"""Demo 1: document routing classifier.
Baseline (majority class) vs trained TF-IDF + logistic regression,
evaluated on a held-out test split the model never saw in training.
Data: 20 Newsgroups (public), 4 categories. Zero cost, CPU only.
"""
import json, time
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from collections import Counter

CATS = ["comp.graphics", "rec.sport.baseball", "sci.med", "talk.politics.misc"]
LABELS = {"comp.graphics": "Technology", "rec.sport.baseball": "Sports",
          "sci.med": "Medical", "talk.politics.misc": "Politics"}

train = fetch_20newsgroups(subset="train", categories=CATS,
                           remove=("headers", "footers", "quotes"))
test = fetch_20newsgroups(subset="test", categories=CATS,
                          remove=("headers", "footers", "quotes"))

# Baseline: always predict the most common training class
majority = Counter(train.target).most_common(1)[0][0]
base_pred = [majority] * len(test.target)
base_acc = accuracy_score(test.target, base_pred)

t0 = time.time()
model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
    ("clf", LogisticRegression(max_iter=1000, C=10)),
])
model.fit(train.data, train.target)
train_s = time.time() - t0

t0 = time.time()
pred = model.predict(test.data)
infer_ms = (time.time() - t0) / len(test.data) * 1000

names = [LABELS[c] for c in train.target_names]
results = {
    "task": "Automatic document routing into 4 categories",
    "dataset": "20 Newsgroups (public), headers/footers/quotes removed",
    "train_size": len(train.data), "test_size": len(test.data),
    "categories": names,
    "baseline_majority_accuracy": round(base_acc, 4),
    "model_accuracy": round(accuracy_score(test.target, pred), 4),
    "model_macro_f1": round(f1_score(test.target, pred, average="macro"), 4),
    "per_class": classification_report(test.target, pred, target_names=names, output_dict=True),
    "confusion_matrix": confusion_matrix(test.target, pred).tolist(),
    "train_seconds": round(train_s, 1),
    "inference_ms_per_doc": round(infer_ms, 2),
    "examples": [
        {"text": test.data[i][:220].replace("\n", " ").strip(),
         "true": names[test.target[i]], "predicted": names[pred[i]]}
        for i in range(0, len(test.data), max(1, len(test.data)//6))[:6]
    ],
}
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)
print(json.dumps({k: results[k] for k in
      ["train_size","test_size","baseline_majority_accuracy","model_accuracy",
       "model_macro_f1","train_seconds","inference_ms_per_doc"]}, indent=2))
