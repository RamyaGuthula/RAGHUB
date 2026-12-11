
import numpy as np

from vector_store import (
    create_faiss_index,
    add_embeddings,
    search_embeddings
)

# Sample document embeddings (3 vectors, 3072 dimensions)
document_embeddings = np.random.rand(3, 3072).astype("float32")

# Create FAISS index
index = create_faiss_index()

# Store document embeddings
index = add_embeddings(index, document_embeddings)

print("Vectors stored:", index.ntotal)

# Sample question embedding
query_embedding = np.random.rand(3072).astype("float32")

# Search for the 2 closest vectors
distances, indices = search_embeddings(
    index,
    query_embedding,
    top_k=2
)

print("Search completed!")
print("Retrieved vector positions:", indices)
print("Distances:", distances)
