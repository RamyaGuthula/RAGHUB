
import faiss
import numpy as np
import os


def create_faiss_index(dimension=3072):
    index = faiss.IndexFlatIP(dimension)
    return index


def add_embeddings(index, embeddings):
    embeddings = np.asarray(
        embeddings, dtype="float32"
    )

    embeddings = np.ascontiguousarray(embeddings)

    faiss.normalize_L2(embeddings)

    index.add(embeddings)

    return index


def search_embeddings(index, query_embedding, top_k=3):
    query_embedding = np.asarray(
        query_embedding, dtype="float32"
    ).reshape(1, -1)

    query_embedding = np.ascontiguousarray(query_embedding)

    faiss.normalize_L2(query_embedding)

    if index.ntotal == 0:
        return (
            np.empty((1, 0), dtype="float32"),
            np.empty((1, 0), dtype="int64")
        )

    top_k = min(top_k, index.ntotal)

    similarities, indices = index.search(
        query_embedding,
        top_k
    )

    return similarities, indices

def save_faiss_index(index, file_path):

    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    faiss.write_index(index, file_path)


def load_faiss_index(file_path):

    if os.path.exists(file_path):
        return faiss.read_index(file_path)

    return None