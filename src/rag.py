import os
import re
import json
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except Exception:
    SentenceTransformer = None

_model = None

def section_chunker(text):
    sections = re.split(r"\n(?=## P\d{2} - )", text)
    chunks = []
    for section in sections:
        match = re.match(r"##\s*(P\d{2})\s*-\s*", section.strip())
        if match:
            chunks.append({"chunk_id": match.group(1), "text": section.strip(), "policy_id": match.group(1)})
    return chunks

def fixed_chunker(text, size=200):
    return [{"chunk_id": f"F{i:03d}", "text": text[i:i + size],
             "policy_id": None} for i, i in enumerate(range(0, len(text), size))]

def get_embedding_model():
    global _model
    if _model is None:
        if SentenceTransformer is not None:
            try:
                _model = SentenceTransformer("all-MiniLM-L6-v2")
            except Exception:
                _model = "fallback"
        else:
            _model = "fallback"
    return _model

def embed(texts):
    model = get_embedding_model()
    if model != "fallback":
        matrix = np.asarray(model.encode(texts, convert_to_numpy=True), dtype=float)
    else:
        matrix = np.zeros((len(texts), 384), dtype=float)
        for i, text in enumerate(texts):
            for token in str(text).lower().split():
                h = abs(hash(token)) % 384
                matrix[i, h] += 1.0
            norm = np.linalg.norm(matrix[i])
            if norm:
                matrix[i] /= norm
    assert matrix.shape[1] == 384
    return matrix

def cosine_sim(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return 0.0 if denom == 0 else float(np.dot(a, b) / denom)

def build_store(path="data/raw/policies.md"):
    text = open(path, "r", encoding="utf-8").read()
    chunks = section_chunker(text)
    vectors = embed([c["text"] for c in chunks])
    os.makedirs("data/processed", exist_ok=True)
    out = []
    for chunk, vector in zip(chunks, vectors):
        entry = dict(chunk)
        entry["vector"] = vector.tolist()
        out.append(entry)
    with open("data/processed/policy_store.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out

def retrieve(query, k=3, store=None):
    if store is None:
        store_path = "data/processed/policy_store.json"
        if os.path.exists(store_path):
            with open(store_path, "r", encoding="utf-8") as f:
                store = json.load(f)
        else:
            store = build_store()
    query_vector = embed([query])[0]
    scored = []
    for entry in store:
        score = cosine_sim(query_vector, np.asarray(entry["vector"]))
        scored.append({"chunk_id": entry["chunk_id"], "text": entry["text"],
                       "score": score, "policy_id": entry.get("policy_id")})
    return sorted(scored, key=lambda x: x["score"], reverse=True)[:k]
