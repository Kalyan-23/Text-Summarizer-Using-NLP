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
