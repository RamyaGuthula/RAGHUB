
import faiss
import numpy as np


def create_faiss_index(dimension=3072):
    index = faiss.IndexFlatL2(dimension)
    return index


def add_embeddings(index, embeddings):
    embeddings = np.array(embeddings, dtype="float32")
    index.add(embeddings)
    return index


def search_embeddings(index, query_embedding, top_k=3):
    query_embedding = np.array(
        query_embedding, dtype="float32"
    ).reshape(1, -1)

    distances, indices = index.search(query_embedding, top_k)

    return distances, indices
