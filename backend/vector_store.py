from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import pickle
import os

INDEX_PATH = "data/faiss_index.bin"
METADATA_PATH = "data/metadata.pkl"


class VectorStore:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.chunks = []
        self.chunk_metadata = []

        self._load_from_disk()  # server start hote hi purana data load karo

    def add_document(self, chunks: list, filename: str):
        """Naye document ke chunks ko ADD karta hai. Agar filename already exist karta hai, to purane chunks hata ke naye daalta hai."""

        # Agar ye filename pehle se hai, to uske purane chunks remove karo
        if filename in self.chunk_metadata:
            keep_indices = [i for i, meta in enumerate(self.chunk_metadata) if meta != filename]
            self.chunks = [self.chunks[i] for i in keep_indices]
            self.chunk_metadata = [self.chunk_metadata[i] for i in keep_indices]

            if self.chunks:
                embeddings = self.model.encode(self.chunks)
                dimension = embeddings.shape[1]
                self.index = faiss.IndexFlatL2(dimension)
                self.index.add(np.array(embeddings).astype('float32'))
            else:
                self.index = None

        # Ab naye chunks add karo
        embeddings = self.model.encode(chunks)
        embeddings = np.array(embeddings).astype('float32')

        if self.index is None:
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)

        self.index.add(embeddings)
        self.chunks.extend(chunks)
        self.chunk_metadata.extend([filename] * len(chunks))

        self._save_to_disk()

    def search(self, query: str, top_k: int = 6) -> list:
        if self.index is None:
            return []

        query_embedding = self.model.encode([query])
        distances, indices = self.index.search(np.array(query_embedding).astype('float32'), top_k)

        results = []
        for i in indices[0]:
            results.append({
                "text": self.chunks[i],
                "source": self.chunk_metadata[i]
            })
        return results

    def total_documents(self) -> int:
        return len(set(self.chunk_metadata))

    def _save_to_disk(self):
        """FAISS index aur metadata dono ko disk pe save karta hai"""
        os.makedirs("data", exist_ok=True)
        faiss.write_index(self.index, INDEX_PATH)
        with open(METADATA_PATH, "wb") as f:
            pickle.dump({"chunks": self.chunks, "metadata": self.chunk_metadata}, f)

    def _load_from_disk(self):
        """Server start hote hi purana index aur metadata load karta hai, agar exist karta ho"""
        if os.path.exists(INDEX_PATH) and os.path.exists(METADATA_PATH):
            self.index = faiss.read_index(INDEX_PATH)
            with open(METADATA_PATH, "rb") as f:
                data = pickle.load(f)
                self.chunks = data["chunks"]
                self.chunk_metadata = data["metadata"]
            print(f"✅ Loaded existing knowledge base: {len(self.chunks)} chunks from {self.total_documents()} document(s)")
        else:
            print("ℹ️ No existing knowledge base found, starting fresh.")