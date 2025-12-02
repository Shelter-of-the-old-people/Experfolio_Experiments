import numpy as np
from typing import List, Dict, Optional


class LocalSearchEngine:
    
    def __init__(
        self,
        embeddings: np.ndarray,
        portfolio_ids: List[str],
        portfolios_data: Optional[List[Dict]] = None
    ):
        self.embeddings = embeddings
        self.portfolio_ids = portfolio_ids
        self.portfolios_data = portfolios_data or []
        
        self.id_to_index = {pid: idx for idx, pid in enumerate(portfolio_ids)}
        
        print(f"LocalSearchEngine initialized")
        print(f"  - Total portfolios: {len(portfolio_ids)}")
        print(f"  - Embedding dimension: {embeddings.shape[1]}")
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 50
    ) -> List[Dict]:
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        similarities = np.dot(query_embedding, self.embeddings.T).flatten()
        
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for rank, idx in enumerate(top_indices, start=1):
            result = {
                'rank': rank,
                'portfolio_id': self.portfolio_ids[idx],
                'score': float(similarities[idx])
            }
            
            if self.portfolios_data:
                result['portfolio_data'] = self.portfolios_data[idx]
            
            results.append(result)
        
        return results
    
    def batch_search(
        self,
        query_embeddings: np.ndarray,
        top_k: int = 50
    ) -> List[List[Dict]]:
        if query_embeddings.ndim == 1:
            query_embeddings = query_embeddings.reshape(1, -1)
        
        similarities = np.dot(query_embeddings, self.embeddings.T)
        
        all_results = []
        for query_idx in range(similarities.shape[0]):
            query_sims = similarities[query_idx]
            top_indices = np.argsort(query_sims)[::-1][:top_k]
            
            results = []
            for rank, idx in enumerate(top_indices, start=1):
                result = {
                    'rank': rank,
                    'portfolio_id': self.portfolio_ids[idx],
                    'score': float(query_sims[idx])
                }
                
                if self.portfolios_data:
                    result['portfolio_data'] = self.portfolios_data[idx]
                
                results.append(result)
            
            all_results.append(results)
        
        return all_results
    
    def get_portfolio_by_id(self, portfolio_id: str) -> Optional[Dict]:
        if portfolio_id in self.id_to_index:
            idx = self.id_to_index[portfolio_id]
            if self.portfolios_data:
                return self.portfolios_data[idx]
        return None
