import os
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from pathlib import Path
from typing import List, Dict, Any

class ChatbotRAG:
    _instance = None
    _model = None
    _index = None
    _docs = []

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(ChatbotRAG, cls).__new__(cls)
        return cls._instance

    def __init__(self, data_path: str = None):
        if not self._model:
            print("Initializing RAG Model (SentenceTransformer)...")
            # Using a lightweight local model
            self._model = SentenceTransformer('all-MiniLM-L6-v2')
            self._data_path = data_path or str(Path(__file__).parent.parent / "data" / "agriculture_knowledge.json")
            self._initialize_index()

    def _initialize_index(self):
        try:
            if not os.path.exists(self._data_path):
                print(f"Knowledge base not found at {self._data_path}")
                return

            with open(self._data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self._docs = []
            # Flattening knowledge base into documents
            if "crop_information" in data:
                for item in data["crop_information"]:
                    crop = item["crop"]
                    self._docs.append(f"Crop: {crop}. Fertilizer advice: {item['fertilizer']}")
                    self._docs.append(f"Crop: {crop}. Irrigation advice: {item['irrigation']}")
                    self._docs.append(f"Crop: {crop}. Common diseases and pests: {item['diseases']}")
                    self._docs.append(f"Crop: {crop}. Suggested rotation: {item['rotation']}")

            if "farming_practices" in data:
                for item in data["farming_practices"]:
                    self._docs.append(f"Practice: {item['topic']}. Details: {item['content']}")

            if "market_insights" in data:
                for item in data["market_insights"]:
                    self._docs.append(f"Market: {item['topic']}. Details: {item['content']}")

            if not self._docs:
                print("No documents found to index.")
                return

            print(f"Indexing {len(self._docs)} documents...")
            
            # SAFE ENCODING IMPLEMENTATION
            # If normalize_embeddings=True fails, we might need manual normalization
            try:
                embeddings = self._model.encode(
                    self._docs,
                    convert_to_numpy=True,
                    normalize_embeddings=True
                )
            except Exception as e:
                print(f"Warning: Primary encode failed ({e}). Attempting manual fallback...")
                embeddings_raw = self._model.encode(self._docs, convert_to_numpy=False)
                # Manual conversion and normalization
                if hasattr(embeddings_raw, "detach"):
                    embeddings_raw = embeddings_raw.detach().cpu().numpy()
                else:
                    embeddings_raw = np.array(embeddings_raw)
                
                norms = np.linalg.norm(embeddings_raw, axis=1, keepdims=True)
                embeddings = embeddings_raw / np.where(norms == 0, 1, norms)

            dimension = embeddings.shape[1]
            self._index = faiss.IndexFlatL2(dimension)
            self._index.add(embeddings.astype('float32'))
            print("FAISS Index ready.")

        except Exception as e:
            print(f"Critical error initializing RAG index: {e}")

    def retrieve(self, query: str, k: int = 3) -> List[str]:
        if not self._index or not self._docs:
            return []

        try:
            # Safe query encoding
            try:
                query_embedding = self._model.encode(
                    [query],
                    convert_to_numpy=True,
                    normalize_embeddings=True
                )
            except Exception:
                q_raw = self._model.encode([query], convert_to_numpy=False)
                if hasattr(q_raw, "detach"):
                    q_raw = q_raw.detach().cpu().numpy()
                else:
                    q_raw = np.array(q_raw)
                q_norm = np.linalg.norm(q_raw, axis=1, keepdims=True)
                query_embedding = q_raw / np.where(q_norm == 0, 1, q_norm)

            distances, indices = self._index.search(query_embedding.astype('float32'), k)
            
            results = []
            for idx in indices[0]:
                if idx != -1 and idx < len(self._docs):
                    results.append(self._docs[idx])
            
            print(f"RAG Retrieval: Found {len(results)} relevant documents.")
            for i, r in enumerate(results):
                # Using .encode().decode() to avoid print errors in some consoles
                print(f"  [{i}] {r[:100]}...")
            return results
        except Exception as e:
            print(f"Error during RAG retrieval: {e}")
            return []

    def get_context_string(self, query: str, k: int = 3) -> str:
        docs = self.retrieve(query, k)
        if not docs:
            return ""
        return "Relevant Agricultural Knowledge:\n" + "\n".join([f"- {d}" for d in docs])

# Singleton instance
rag_service = ChatbotRAG()
