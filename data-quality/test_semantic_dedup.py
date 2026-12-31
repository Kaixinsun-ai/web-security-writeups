import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from semantic_dedup import (
    deduplicate,
    find_duplicate_clusters,
    jaccard,
    normalize,
    shingles,
)


class TestNormalize(unittest.TestCase):
    def test_case_and_punctuation(self):
        self.assertEqual(normalize("Hello,  WORLD!"), "hello world")

    def test_empty(self):
        self.assertEqual(normalize("   "), "")


class TestShingles(unittest.TestCase):
    def test_word_shingles(self):
        self.assertEqual(
            shingles("a b c d", size=3), {"a b c", "b c d"}
        )

    def test_short_text_falls_back_to_words(self):
        self.assertEqual(shingles("hello world", size=3), {"hello", "world"})

    def test_empty_text(self):
        self.assertEqual(shingles(""), set())


class TestJaccard(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(jaccard({"a", "b"}, {"a", "b"}), 1.0)

    def test_disjoint(self):
        self.assertEqual(jaccard({"a"}, {"b"}), 0.0)

    def test_partial(self):
        self.assertAlmostEqual(jaccard({"a", "b"}, {"b", "c"}), 1 / 3)


class TestClusters(unittest.TestCase):
    def test_exact_duplicates_despite_case_and_punctuation(self):
        items = ["Same text here now.", "same text here now", "Different item entirely yes."]
        clusters = find_duplicate_clusters(items, threshold=0.8)
        self.assertEqual(clusters, [[0, 1]])

    def test_near_duplicates_cluster(self):
        items = [
            "Annotator disagreement often marks a real decision boundary case.",
            "Annotator disagreement often marks a real decision boundary case study.",
            "Completely unrelated sentence about cooking pasta tonight.",
        ]
        clusters = find_duplicate_clusters(items, threshold=0.6)
        self.assertEqual(clusters, [[0, 1]])

    def test_no_duplicates(self):
        items = ["alpha beta gamma delta", "one two three four", "red green blue yellow"]
        self.assertEqual(find_duplicate_clusters(items, threshold=0.8), [])

    def test_transitive_clustering(self):
        items = [
            "the quick brown fox jumps over",
            "the quick brown fox jumps over now",
            "quick brown fox jumps over now today",
        ]
        clusters = find_duplicate_clusters(items, threshold=0.5)
        self.assertEqual(clusters, [[0, 1, 2]])


class TestDeduplicate(unittest.TestCase):
    def test_keeps_first_of_cluster(self):
        items = ["Same text here now.", "same text here now", "Other item here today."]
        kept, removed = deduplicate(items, threshold=0.8)
        self.assertEqual(kept, ["Same text here now.", "Other item here today."])
        self.assertEqual(removed, [1])

    def test_nothing_removed_when_unique(self):
        items = ["alpha beta gamma", "one two three"]
        kept, removed = deduplicate(items, threshold=0.8)
        self.assertEqual(kept, items)
        self.assertEqual(removed, [])


if __name__ == "__main__":
    unittest.main()
