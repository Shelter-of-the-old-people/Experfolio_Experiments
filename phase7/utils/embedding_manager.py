import numpy as np
import pickle
import json
from typing import List, Dict, Optional
from pathlib import Path
from sentence_transformers import SentenceTransformer
from tqdm import tqdm


class EmbeddingManager:
    
    def __init__(self, model_name: str = "nlpai-lab/KURE-v1"):
        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None
        self.dimension = 1024
        
    def _load_model(self):
        if self.model is None:
            print(f"Loading model: {self.model_name}...")
            self.model = SentenceTransformer(self.model_name)
            print(f"Model loaded successfully. Dimension: {self.dimension}")
    
    def create_embeddings(
        self, 
        texts: List[str], 
        batch_size: int = 32,
        show_progress: bool = True
    ) -> np.ndarray:
        self._load_model()
        
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        
        return embeddings
    
    def save_embeddings(
        self,
        embeddings: np.ndarray,
        portfolio_ids: List[str],
        filepath: Path,
        metadata: Optional[Dict] = None
    ):
        data = {
            'embeddings': embeddings,
            'portfolio_ids': portfolio_ids,
            'model_name': self.model_name,
            'dimension': self.dimension,
            'metadata': metadata or {}
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
        
        print(f"Embeddings saved: {filepath}")
        print(f"  - Count: {len(portfolio_ids)}")
        print(f"  - Shape: {embeddings.shape}")
    
    def load_embeddings(self, filepath: Path) -> Dict:
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        print(f"Embeddings loaded: {filepath}")
        print(f"  - Count: {len(data['portfolio_ids'])}")
        print(f"  - Shape: {data['embeddings'].shape}")
        print(f"  - Model: {data['model_name']}")
        
        return data
    
    def compute_similarity(
        self,
        query_embedding: np.ndarray,
        doc_embeddings: np.ndarray
    ) -> np.ndarray:
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        similarities = np.dot(query_embedding, doc_embeddings.T)
        
        return similarities.flatten()
    
    def batch_compute_similarity(
        self,
        query_embeddings: np.ndarray,
        doc_embeddings: np.ndarray
    ) -> np.ndarray:
        return np.dot(query_embeddings, doc_embeddings.T)
