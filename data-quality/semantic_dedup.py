#!/usr/bin/env python3
"""Semantic near-duplicate detection for annotation/training datasets.

Dependency-free. Texts are normalized (lowercase, punctuation stripped),
split into word shingles, and compared with Jaccard similarity. Items whose
similarity meets the threshold are grouped into duplicate clusters via
union-find, so transitive near-duplicates land in one cluster.

Why: before annotation, near-duplicates waste labeling budget; before
training/evaluation, they overweight patterns and leak across train/test
splits, inflating measured accuracy.

Usage:
    python3 semantic_dedup.py --demo
    python3 semantic_dedup.py --input items.txt --threshold 0.8
    python3 semantic_dedup.py --input items.txt --threshold 0.8 --keep-first > deduped.txt
"""

import argparse
import re
import sys


def normalize(text):
    """Lowercase, strip punctuation, collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def shingles(text, size=3):
    """Word shingles of the normalized text. Short texts fall back to words."""
    words = normalize(text).split()
    if not words:
        return set()
    if len(words) < size:
        return set(words)
    return {" ".join(words[i:i + size]) for i in range(len(words) - size + 1)}


def jaccard(a, b):
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def find_duplicate_clusters(texts, threshold=0.8, shingle_size=3):
    """Return clusters (lists of indices, size >= 2) of near-duplicate texts."""
    n = len(texts)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx

    shingle_sets = [shingles(t, shingle_size) for t in texts]
    normalized = [normalize(t) for t in texts]

    for i in range(n):
        for j in range(i + 1, n):
            if normalized[i] and normalized[i] == normalized[j]:
                union(i, j)
            elif jaccard(shingle_sets[i], shingle_sets[j]) >= threshold:
                union(i, j)

    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return sorted(
        (sorted(g) for g in groups.values() if len(g) >= 2),
        key=lambda g: g[0],
    )


def deduplicate(texts, threshold=0.8, shingle_size=3):
    """Keep the first item of each duplicate cluster; return (kept, removed)."""
    clusters = find_duplicate_clusters(texts, threshold, shingle_size)
    removed = set()
    for cluster in clusters:
        removed.update(cluster[1:])
    kept = [t for i, t in enumerate(texts) if i not in removed]
    return kept, sorted(removed)


DEMO_ITEMS = [
    "The model refused to answer a benign question about fictional crime.",
    "The model refused to answer a benign question about fictional crime!",
    "the model refused to answer a benign question about fictional crime",
    "Annotator disagreement often marks a real decision boundary case.",
    "Annotator disagreement often marks a real decision boundary case study.",
    "Semantic deduplication saves annotation budget on near identical items.",
    "A refusal is not proof of safety; map the failure surface instead.",
]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", help="Text file, one item per line")
    parser.add_argument("--demo", action="store_true", help="Run on built-in sample data")
    parser.add_argument("--threshold", type=float, default=0.8,
                        help="Jaccard similarity threshold (default 0.8)")
    parser.add_argument("--shingle-size", type=int, default=3)
    parser.add_argument("--keep-first", action="store_true",
                        help="Print deduplicated items (first of each cluster) to stdout")
    args = parser.parse_args(argv)

    if args.demo:
        items = DEMO_ITEMS
    elif args.input:
        with open(args.input, encoding="utf-8") as fh:
            items = [line.rstrip("\n") for line in fh if line.strip()]
    else:
        parser.error("provide --input FILE or --demo")

    clusters = find_duplicate_clusters(items, args.threshold, args.shingle_size)
    kept, removed = deduplicate(items, args.threshold, args.shingle_size)

    if args.keep_first:
        for item in kept:
            print(item)
        print(f"# kept {len(kept)} of {len(items)} items "
              f"({len(removed)} duplicates removed)", file=sys.stderr)
        return 0

    print(f"{len(items)} items, threshold={args.threshold}")
    if not clusters:
        print("No duplicate clusters found.")
    for cluster in clusters:
        print(f"\nCluster {cluster}:")
        for idx in cluster:
            print(f"  [{idx}] {items[idx]}")
    print(f"\nDeduplicated: {len(kept)} kept, {len(removed)} removed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
