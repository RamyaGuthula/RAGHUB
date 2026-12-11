
from embedding_service import generate_embeddings
from vector_store import create_faiss_index, add_embeddings
from rag_pipeline import ask_question

# Sample document chunks
chunks = [
    "Machine learning enables computers to learn from data.",
    "KNN is a supervised machine learning algorithm used for classification.",
    "A confusion matrix evaluates classification model performance."
]

# Step 1: Generate document embeddings
document_embeddings = generate_embeddings(chunks)

# Step 2: Create FAISS index
index = create_faiss_index()

# Step 3: Store embeddings
add_embeddings(index, document_embeddings)

# Step 4: Ask a question
question = "What is KNN in machine learning?"

result = ask_question(
    index,
    question,
    chunks,
    top_k=2
)

# Step 5: Display answer
print("\nQuestion:", question)

print("\nGenerated Answer:")
print(result["answer"])

print("\nRetrieved Sources:")

for source in result["sources"]:
    print("-", source)
