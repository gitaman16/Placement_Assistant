import faiss
import numpy as np

class FAISSStore:
    def __init__(self, dimension: int = 384):
        self.index = faiss.IndexFlatL2(dimension)
        self.chunks = []

    def add_chunks(self, chunks: list[str], embeddings: np.ndarray):
        if len(chunks) == 0:
            return
        self.index.add(np.array(embeddings).astype('float32'))
        self.chunks.extend(chunks)

    def search(self, query_embedding: np.ndarray, k: int = 3) -> list[str]:
        if self.index.ntotal == 0:
            return []
        distances, indices = self.index.search(np.array([query_embedding]).astype('float32'), k)
        results = []
        for idx in indices[0]:
            if idx != -1 and idx < len(self.chunks):
                results.append(self.chunks[idx])
        return results

vector_store = FAISSStore()
