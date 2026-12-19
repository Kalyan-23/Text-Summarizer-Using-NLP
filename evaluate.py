"""Compare extractive summarizers against reference summaries in a JSONL file.

Each line must contain {"text": "...", "reference": "..."}.
ROUGE scores are token-overlap diagnostics, not factuality or quality guarantees.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from statistics import mean
from ranking import summarize

METHODS = ("Frequency (Baseline)", "TF-IDF", "TextRank", "LexRank")


def tokens(text):
    return re.findall(r"\w+", text.lower())


def f1(overlap, a, b):
    return 2 * overlap / (a + b) if a and b else 0.0


def rouge(candidate, reference):
    a, b = tokens(candidate), tokens(reference)
    overlap = sum((Counter(a) & Counter(b)).values())
    row = [0] * (len(b) + 1)
    for word in a:
        next_row = [0]
        for j, ref in enumerate(b, 1):
            next_row.append(row[j - 1] + 1 if word == ref else max(row[j], next_row[-1]))
        row = next_row
    return {"rouge1_f1": f1(overlap, len(a), len(b)),
            "rougeL_f1": f1(row[-1], len(a), len(b))}


def evaluate(examples, ratio=0.3, max_sentences=5):
    samples = list(examples)
    if not samples or any(not all(isinstance(row.get(key), str) and row[key].strip()
                                  for key in ("text", "reference")) for row in samples):
        raise ValueError("Supply at least one non-empty text/reference example.")
    results = {}
    for method in METHODS:
        rows = [rouge(summarize(ex["text"], method, ratio, max_sentences)["summary"],
                      ex["reference"]) for ex in samples]
        results[method] = {key: mean(r[key] for r in rows) for key in rows[0]}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("references", type=Path)
    parser.add_argument("--ratio", type=float, default=0.3)
    parser.add_argument("--max-sentences", type=int, default=5)
    args = parser.parse_args()
    try:
        rows = [json.loads(line) for line in args.references.read_text(encoding="utf-8").splitlines()
                if line.strip()]
        print(json.dumps(evaluate(rows, args.ratio, args.max_sentences), indent=2))
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
