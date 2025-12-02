import os
os.environ["TRANSFORMERS_NO_TF"] = "1"

import json
from collections import defaultdict

import numpy as np
from sentence_transformers import SentenceTransformer

from .config import (
    DATASET_PATH,
    MODEL_PATH,
    EMBEDDING_MODEL_NAME
)
from .preprocessing import tokens_from_text
from .text_utils import build_disease_document

def main():

    #--> load dataset
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    ids = []
    names = []
    docs = []
    token_lists = []
    df = defaultdict(int)

    #--> build document
    for entry in dataset:
        did = entry.get("id")
        name = entry.get("name")

        raw_doc = build_disease_document(entry)
        tokens = tokens_from_text(raw_doc)

        ids.append(did)
        names.append(name)
        docs.append(raw_doc)
        token_lists.append(tokens)

        unique_tokens = set(tokens)
        for tok in unique_tokens:
            df[tok] += 1

    N = len(docs)
    print(f"[BUILD] Penyakit = {N}")
    print(f"[BUILD] Unique tokens = {len(df)}")

    #--> hitung inverse document frequency
    #--> idf(t) = log((N+1) / (df(t) + 1)) + 1
    vocab_tokens = []
    idf_values = []
    for tok, c in df.items():
        idf = np.log((N + 1.0) / (c + 1.0)) + 1.0
        vocab_tokens.append(tok)
        idf_values.append(idf)

    vocab_tokens = np.array(vocab_tokens, dtype=object)
    idf_values = np.array(idf_values, dtype=float)

    #--> embedding dokumen penyakit (semantic)
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    disease_embeddings = model.encode(docs, show_progress_bar=True)
    disease_embeddings = np.array(disease_embeddings, dtype=float)

    #--> save model .npz
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    np.savez(
        MODEL_PATH,
        ids=np.array(ids, dtype=object),
        names=np.array(names, dtype=object),
        docs=np.array(docs, dtype=object),
        token_lists=np.array(token_lists, dtype=object),
        disease_embeddings=disease_embeddings,
        vocab_tokens=vocab_tokens,
        idf_values=idf_values,
        N=np.array([N]),
        embedding_model_name=np.array([EMBEDDING_MODEL_NAME], dtype=object),
    )
    print(f"[BUILD] Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    main()