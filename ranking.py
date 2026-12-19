"""Sentence selection and explainable ranking without UI dependencies."""
import math
import re
from collections import Counter


def sent_tokenize(text: str) -> list:
    text    = text.strip()
    pattern = r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?|!)\s+'
    parts   = re.split(pattern, text)
    return [s.strip() for s in parts if s.strip()]


STOPWORDS = set("""
a an the and or but if in on at to for of with by from as is was are were be been
being have has had do does did will would could should may might shall can
not no nor so yet both either neither each few more most other some such only own
same than too very s t just don doesn didn wasn isn aren wouldn couldn hadn shouldn
mustn i me my myself we our ours ourselves you your yours yourself he him his
himself she her hers herself it its itself they them their theirs themselves what
which who whom this that these those am about above after again against all also
any because before between both down during further how into once since still
through under until upon when where while who with i'd i'll i'm i've let's
she'd she'll she's that'll that's there's they'd they'll they're they've
we'd we'll we're we've what's when's where's who'd who'll who's why's
you'd you'll you're you've
""".split())


def clean_word(w: str) -> str:
    return re.sub(r'[^a-z]', '', w.lower())


def word_freq(sentences: list) -> dict:
    freq = {}
    for sent in sentences:
        for word in sent.split():
            w = clean_word(word)
            if w and w not in STOPWORDS and len(w) > 1:
                freq[w] = freq.get(w, 0) + 1
    if not freq:
        return freq
    max_f = max(freq.values())
    return {w: v / max_f for w, v in freq.items()}


def sentence_scores(sentences: list, freq: dict) -> dict:
    scores = {}
    for sent in sentences:
        for word in sent.split():
            w = clean_word(word)
            if w in freq:
                scores[sent] = scores.get(sent, 0) + freq[w]
    return scores


def tfidf_scores(sentences: list) -> dict:
    n       = len(sentences)
    tf_list = []
    df      = {}
    for sent in sentences:
        words = [
            clean_word(w) for w in sent.split()
            if clean_word(w) and clean_word(w) not in STOPWORDS
        ]
        total = len(words) or 1
        tf    = {w: count / total for w, count in Counter(words).items()}
        tf_list.append(tf)
        for w in set(words):
            df[w] = df.get(w, 0) + 1

    scores = {}
    for i, sent in enumerate(sentences):
        score = 0.0
        for w, tf_val in tf_list[i].items():
            idf    = math.log((n + 1) / (df.get(w, 0) + 1))
            score += tf_val * idf
        scores[sent] = score
    return scores


def _tokens(sentence):
    return [w for w in map(clean_word, sentence.split()) if len(w) > 1 and w not in STOPWORDS]


def _centrality(sentences, edges, iterations=60):
    """Weighted PageRank with no self-votes and uniform dangling-node redistribution."""
    n = len(sentences)
    if not n:
        return {}
    totals = [sum(row.values()) for row in edges]
    scores = [1 / n] * n
    for _ in range(iterations):
        dangling = sum(score for score, total in zip(scores, totals) if total == 0)
        updated = [(0.15 + 0.85 * dangling) / n] * n
        for i, row in enumerate(edges):
            for j, weight in row.items():
                updated[j] += 0.85 * scores[i] * weight / totals[i]
        delta = sum(abs(x - y) for x, y in zip(scores, updated))
        scores = updated
        if delta < 1e-9:
            break
    return dict(zip(sentences, scores))


def _graph(sentences, *, lexical):
    terms = [Counter(_tokens(s)) for s in sentences]
    posting = {}
    for i, counts in enumerate(terms):
        for word in counts:
            posting.setdefault(word, []).append(i)
    n = len(terms)
    edges = [{} for _ in terms]
    if lexical:
        # Smoothed inverse sentence frequency, then L2 normalisation.
        vectors = []
        for counts in terms:
            raw = {w: c * (1 + math.log((1 + n) / (1 + len(posting[w]))))
                   for w, c in counts.items()}
            length = math.sqrt(sum(v * v for v in raw.values())) or 1
            vectors.append({w: val / length for w, val in raw.items()})
    else:
        lengths = [math.log1p(sum(counts.values())) for counts in terms]
    for i, counts in enumerate(terms):
        common = Counter()
        for word in counts:
            for j in posting[word]:
                if j > i:
                    common[j] += vectors[i][word] * vectors[j][word] if lexical else 1
        for j, value in common.items():
            if lexical:
                if value < 0.15:
                    continue
                score = value
            else:
                score = value / (lengths[i] + lengths[j])
            edges[i][j] = edges[j][i] = score
    return edges


def lexrank_scores(sentences):
    return _centrality(sentences, _graph(sentences, lexical=True))


def textrank_scores(sentences):
    return _centrality(sentences, _graph(sentences, lexical=False))


def _diverse_selection(sentences, scores, count, diversity):
    """Maximal marginal relevance: prefer relevance while avoiding near-duplicates."""
    words = {s: set(_tokens(s)) for s in sentences}
    peak = max((scores.get(s, 0) for s in sentences), default=0) or 1.0
    selected = []
    remaining = list(sentences)
    while remaining and len(selected) < count:
        def value(s):
            overlap = max((len(words[s] & words[chosen]) / max(1, len(words[s] | words[chosen]))
                           for chosen in selected), default=0.0)
            return (1 - diversity) * scores.get(s, 0) / peak - diversity * overlap
        chosen = max(remaining, key=value)  # stable source-order ties
        selected.append(chosen)
        remaining.remove(chosen)
    return set(selected)


def summarize(text, method, ratio=0.3, max_sentences=5, *, diversity=0.25):
    if not 0 <= diversity <= 1:
        raise ValueError("Diversity must be between zero and one.")
    if not 0 < ratio <= 1 or not isinstance(max_sentences, int) or max_sentences < 1:
        raise ValueError("Choose a positive sentence limit and a ratio up to 1.")
    sentences = list(dict.fromkeys(sent_tokenize(text)))
    if not sentences:
        return dict(summary="", selected=set(), all_sentences=[], scores={})
    if method == "Frequency (Baseline)":
        scores = sentence_scores(sentences, word_freq(sentences))
    elif method == "TF-IDF":
        scores = tfidf_scores(sentences)
    elif method == "TextRank":
        scores = textrank_scores(sentences)
    elif method == "LexRank":
        scores = lexrank_scores(sentences)
    else:
        raise ValueError("Unknown ranking method.")
    count = max(1, min(max_sentences, round(len(sentences) * ratio)))
    selected = _diverse_selection(sentences, scores, count, diversity)
    ordered = [s for s in sentences if s in selected]
    return dict(summary=" ".join(ordered), selected=selected,
                all_sentences=sentences, scores=scores)
