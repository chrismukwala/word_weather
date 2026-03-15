from collections import Counter
import re


STOPWORDS = {
    'the', 'and', 'to', 'of', 'in', 'for', 'on', 'a', 'an', 'is', 'are', 'with',
    'from', 'at', 'by', 'as', 'that', 'this', 'it', 'be', 'or', 'was', 'were',
}

POSITIVE_WORDS = {
    'growth', 'win', 'success', 'record', 'strong', 'improve', 'peace', 'gain',
    'benefit', 'boost', 'rise', 'positive', 'breakthrough', 'progress'
}

NEGATIVE_WORDS = {
    'war', 'crisis', 'loss', 'fall', 'weak', 'drop', 'risk', 'conflict',
    'negative', 'decline', 'fear', 'attack', 'recession', 'disaster'
}


def tokenize(text: str):
    return re.findall(r"[a-zA-Z']+", text.lower())


def build_word_counts(texts, top_n: int = 60):
    counter = Counter()
    for text in texts:
        for token in tokenize(text):
            if token not in STOPWORDS and len(token) > 2:
                counter[token] += 1
    return dict(counter.most_common(top_n))


def score_sentiment(text: str) -> float:
    tokens = tokenize(text)
    if not tokens:
        return 0.0

    pos = sum(1 for token in tokens if token in POSITIVE_WORDS)
    neg = sum(1 for token in tokens if token in NEGATIVE_WORDS)

    return (pos - neg) / max(len(tokens), 1)


def average_sentiment(texts) -> float:
    if not texts:
        return 0.0
    scores = [score_sentiment(text) for text in texts]
    return sum(scores) / len(scores)
