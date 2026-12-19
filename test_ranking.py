import unittest
from ranking import summarize, sent_tokenize, textrank_scores, lexrank_scores

TEXT = ("The library opens at eight. Students asked for longer library hours during exams. "
        "The library added evening hours for students. The cafe closes at six.")
METHODS = ["Frequency (Baseline)", "TF-IDF", "TextRank", "LexRank"]


class RankingTests(unittest.TestCase):
    def test_graphs_are_distinct(self):
        sentences = sent_tokenize(TEXT)
        a, b = textrank_scores(sentences), lexrank_scores(sentences)
        self.assertNotAlmostEqual(a[sentences[0]], b[sentences[0]])
        for values in [a, b]:
            self.assertAlmostEqual(sum(values.values()), 1.0)
            self.assertGreater(min(values.values()), 0)

    def test_length_order_and_duplicates(self):
        for method in METHODS:
            result = summarize(TEXT + " The cafe closes at six.", method, 1, 2)
            self.assertEqual(len(result["selected"]), 2)
            self.assertEqual(result["summary"], " ".join(
                s for s in sent_tokenize(TEXT) if s in result["selected"]))

    def test_empty_and_disconnected(self):
        for method in METHODS:
            self.assertEqual(summarize("  ", method)["summary"], "")
            self.assertEqual(summarize("The. Or. The.", method)["summary"], "The.")
            self.assertEqual(summarize("Only one.", method)["summary"], "Only one.")

    def test_bad_settings(self):
        with self.assertRaises(ValueError):
            summarize(TEXT, "LexRank", ratio=0)


    def test_diversity_and_rouge(self):
        from ranking import _diverse_selection
        from evaluate import rouge, evaluate
        a, b, c = "Library extends evening hours.", "Library extends evening hours again.", "Cafe closes."
        scores = {a: 1.0, b: 0.99, c: 0.6}
        self.assertEqual(_diverse_selection([a, b, c], scores, 2, 0), {a, b})
        self.assertEqual(_diverse_selection([a, b, c], scores, 2, 0.5), {a, c})
        self.assertEqual(rouge("same words", "same words"), {"rouge1_f1": 1, "rougeL_f1": 1})
        self.assertEqual(rouge("one two", "two one")["rougeL_f1"], .5)
        self.assertEqual(len(evaluate([{"text": TEXT, "reference": a}])), 4)
