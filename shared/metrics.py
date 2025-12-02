import numpy as np
from typing import List, Set


def precision_at_k(retrieved: List[str], relevant: Set[str], k: int) -> float:
    if k <= 0 or len(retrieved) == 0:
        return 0.0
    
    retrieved_at_k = retrieved[:k]
    relevant_count = sum(1 for item in retrieved_at_k if item in relevant)
    
    return relevant_count / k


def recall_at_k(retrieved: List[str], relevant: Set[str], k: int) -> float:
    if len(relevant) == 0:
        return 0.0
    
    if k <= 0 or len(retrieved) == 0:
        return 0.0
    
    retrieved_at_k = retrieved[:k]
    relevant_count = sum(1 for item in retrieved_at_k if item in relevant)
    
    return relevant_count / len(relevant)


def average_precision(retrieved: List[str], relevant: Set[str]) -> float:
    if len(relevant) == 0:
        return 0.0
    
    precision_sum = 0.0
    relevant_count = 0
    
    for i, item in enumerate(retrieved, start=1):
        if item in relevant:
            relevant_count += 1
            precision_sum += relevant_count / i
    
    if relevant_count == 0:
        return 0.0
    
    return precision_sum / len(relevant)


def mean_reciprocal_rank(retrieved: List[str], relevant: Set[str]) -> float:
    for i, item in enumerate(retrieved, start=1):
        if item in relevant:
            return 1.0 / i
    
    return 0.0


def dcg_at_k(retrieved: List[str], relevant: Set[str], k: int) -> float:
    retrieved_at_k = retrieved[:k]
    
    dcg = 0.0
    for i, item in enumerate(retrieved_at_k, start=1):
        if item in relevant:
            dcg += 1.0 / np.log2(i + 1)
    
    return dcg


def ndcg_at_k(retrieved: List[str], relevant: Set[str], k: int) -> float:
    dcg = dcg_at_k(retrieved, relevant, k)
    
    ideal_retrieved = list(relevant) + [f"dummy_{i}" for i in range(k)]
    ideal_retrieved = ideal_retrieved[:k]
    idcg = dcg_at_k(ideal_retrieved, relevant, k)
    
    if idcg == 0.0:
        return 0.0
    
    return dcg / idcg


def f1_score(precision: float, recall: float) -> float:
    if precision + recall == 0:
        return 0.0
    
    return 2 * (precision * recall) / (precision + recall)


def compute_all_metrics(
    retrieved: List[str],
    relevant: Set[str],
    k_values: List[int] = [1, 5, 10, 50]
) -> dict:
    metrics = {}
    
    for k in k_values:
        p_k = precision_at_k(retrieved, relevant, k)
        r_k = recall_at_k(retrieved, relevant, k)
        ndcg_k = ndcg_at_k(retrieved, relevant, k)
        
        metrics[f'precision@{k}'] = round(p_k, 4)
        metrics[f'recall@{k}'] = round(r_k, 4)
        metrics[f'ndcg@{k}'] = round(ndcg_k, 4)
        metrics[f'f1@{k}'] = round(f1_score(p_k, r_k), 4)
    
    metrics['map'] = round(average_precision(retrieved, relevant), 4)
    metrics['mrr'] = round(mean_reciprocal_rank(retrieved, relevant), 4)
    
    return metrics
