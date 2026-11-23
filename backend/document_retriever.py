
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def create_chunks(text, chunk_size=500):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


def create_vector_database(text):
    chunks = create_chunks(text)

    if not chunks:
        return None, []

    embeddings = model.encode(chunks)

    embeddings = np.array(
        embeddings,
        dtype="float32"
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embeddings)

    return index, chunks


def search_documents(question, index, chunks):

    if index is None or not chunks:
        return []

    question_embedding = model.encode([question])

    question_embedding = np.array(
        question_embedding,
        dtype="float32"
    )

    distances, indices = index.search(
        question_embedding,
        min(3, len(chunks))
    )

    results = []

    for i in indices[0]:
        if i >= 0:
            results.append(chunks[i])

    return results
