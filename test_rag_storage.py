
from embedding_service import generate_embeddings
from vector_store import (
    create_faiss_index,
    add_embeddings,
    search_embeddings
)

# Sample document chunks
chunks = [
    "Machine learning enables computers to learn from data.",
    "KNN is a supervised machine learning algorithm used for classification.",
    "A confusion matrix evaluates classification model performance."
]

# Step 1: Generate document embeddings
document_embeddings = generate_embeddings(chunks)

print("Document embeddings generated:", document_embeddings.shape)

# Step 2: Create FAISS index
index = create_faiss_index()

# Step 3: Store document embeddings
index = add_embeddings(index, document_embeddings)

print("Vectors stored in FAISS:", index.ntotal)

# Step 4: Generate question embedding
question = "What is KNN in machine learning?"

question_embedding = generate_embeddings([question])

# Step 5: Retrieve relevant chunks
distances, indices = search_embeddings(
    index,
    question_embedding,
    top_k=2
)

print("\nQuestion:", question)
print("\nRetrieved document chunks:")

for position in indices[0]:
    if position != -1:
        print("-", chunks[position])
