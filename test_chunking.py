
from document_processor import extract_text, chunk_text

# PDF file path
file_path = "documents/Unit 2 ML Material.pdf"

# Extract text
text = extract_text(file_path)

# Create chunks
chunks = chunk_text(text)

# Display results
print("Total characters:", len(text))
print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks):
    print(f"\n--- Chunk {index + 1} ---")
    print(chunk[:200])
