
from embedding_service import generate_embeddings

# Sample document chunks
chunks = [
    "Machine learning enables computers to learn from data.",
    "KNN is a supervised machine learning algorithm.",
    "A confusion matrix evaluates classification performance."
]

# Generate embeddings
embeddings = generate_embeddings(chunks)

print("Embeddings generated successfully!")
print("Number of embeddings:", embeddings.shape[0])
print("Vector dimensions:", embeddings.shape[1])
print("Data type:", embeddings.dtype)
