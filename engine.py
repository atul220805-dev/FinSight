"""Page-preserving retrieval. Scores rank passages, not factual confidence."""
import math
import re
from collections import Counter

import numpy as np
import pymupdf


def extract(data):
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        if pdf.needs_pass or len(pdf) > 600:
            raise ValueError("Use an unlocked PDF with at most 600 pages.")
        rows = []
        for page in pdf:
            words = page.get_text(sort=True).split()
            for start in range(0, len(words), 170):
                rows.append((page.number + 1, " ".join(words[start:start+210])))
                if start + 210 >= len(words):
                    break
                if len(rows) > 5000:
                    raise ValueError("Too much text. Split this report.")
        if not rows:
            raise ValueError("No readable text. Run OCR first.")
        return rows


STOP = set("what is was were which why did the a in of at and how by to from for does are an on".split())


def tokens(text):
    return [w for w in re.findall(r"\w+", text.lower()) if w not in STOP]


def bm25(query, passages, k=1.5, b=0.75):
    docs = [Counter(tokens(p)) for p in passages]
    lengths = [sum(d.values()) for d in docs]
    avg = sum(lengths) / max(len(docs), 1) or 1
    scores = np.zeros(len(docs))
    for term in set(tokens(query)):
        df = sum(term in doc for doc in docs)
        weight = math.log1p((len(docs)-df+0.5)/(df+0.5))
        for i, doc in enumerate(docs):
            tf = doc[term]
            scores[i] += weight * tf * (k+1) / (tf+k*(1-b+b*lengths[i]/avg))
    return scores


def cosine(query, vectors):
    matrix = np.asarray(vectors, dtype=float)
    denom = np.linalg.norm(matrix, axis=1) * np.linalg.norm(query)
    return matrix @ query / np.maximum(denom, 1e-12)


def rank(query, rows, mode="bm25", embed=None, limit=5):
    if not rows:
        return []
    passages = [r["body"] for r in rows]
    lists = []
    if mode != "dense":
        lists.append(bm25(query, passages))
    if mode != "bm25":
        lists.append(cosine(embed([query])[0], embed(passages)))
    # Reciprocal rank fusion avoids mixing unlike score scales.
    fused = Counter()
    for scores in lists:
        for pos, i in enumerate(np.argsort(-scores, kind="stable"), 1):
            if scores[i] > 0:
                fused[int(i)] += 1 / (60 + pos)
    return [rows[i] for i, _ in fused.most_common(limit)]


def calculate(kind, a, b, years):
    if kind == "margin":
        if b <= 0:
            raise ValueError("Revenue must be positive.")
        value = a/b
    else:
        if a <= 0 or b < 0:
            raise ValueError("Use a positive starting value and non-negative ending value.")
        value = (b/a)**(1/years if kind == "cagr" else 1) - 1
    if not math.isfinite(value*100):
        raise ValueError("Result out of range.")
    return round(value*100, 4)
