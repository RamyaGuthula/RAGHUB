
from vector_store import create_faiss_index

index = create_faiss_index()

print("FAISS index created successfully!")
print("Vector dimensions:", index.d)
print("Number of vectors:", index.ntotal)
