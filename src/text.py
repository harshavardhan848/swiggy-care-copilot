import re
import joblib
import numpy as np

STOP_WORDS = {
    "a","an","the","and","or","but","is","are","was","were","be","been","to","of","for","in","on","at",
    "it","this","that","my","i","me","we","our","you","your","has","have","had","from","with","so"
}

def clean_text(s):
    s = str(s).lower()
    s = re.sub(r"https?://\S+|www\.\S+", " ", s)
    s = re.sub(r"@\w+", " ", s)
    s = re.sub(r"#\w+", " ", s)
    s = re.sub(r"\border\s*#ORD\d{6}\b", " ", s)
    s = re.sub(r"[^a-z\s]", " ", s)
    return " ".join(s.split())

def preprocess(s):
    # Lightweight, deterministic suffix stemmer keeps the project keyless and reproducible.
    words = [w for w in clean_text(s).split() if w not in STOP_WORDS]
    stemmed = []
    for w in words:
        if len(w) > 5 and w.endswith("ing"): w = w[:-3]
        elif len(w) > 4 and w.endswith("ed"): w = w[:-2]
        elif len(w) > 4 and w.endswith("s"): w = w[:-1]
        stemmed.append(w)
    return " ".join(stemmed)

def tfidf_manual(corpus, doc_index, term):
    import math
    tokens = preprocess(corpus[doc_index]).split()
    tf = tokens.count(term.lower()) / max(len(tokens), 1)
    df = sum(term.lower() in preprocess(doc).split() for doc in corpus)
    idf = math.log(len(corpus) / max(df, 1))
    return tf * idf

def classify_ticket(text):
    pipeline = joblib.load("models/ticket_tfidf_v1.pkl")
    probabilities = pipeline.predict_proba([preprocess(text)])
    index = int(np.argmax(probabilities[0]))
    return str(pipeline.classes_[index]), float(probabilities[0, index])
