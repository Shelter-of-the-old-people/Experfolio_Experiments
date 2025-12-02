import json
import sys
from pathlib import Path
from datetime import datetime
from tqdm import tqdm

sys.path.append(str(Path(__file__).parent))
from utils import EmbeddingManager, LocalSearchEngine


def load_test_queries(filepath: Path):
    print(f"\nLoading test queries from: {filepath}")
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    queries = data.get('queries', [])
    print(f"Loaded {len(queries)} queries")
    return queries


def main():
    print("="*60)
    print("KURE 실험: 검색 실행")
    print("="*60)
    
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / 'data'
    embeddings_dir = base_dir / 'embeddings'
    results_dir = base_dir / 'results'
    
    queries_file = data_dir / 'test_queries_50.json'
    embeddings_file = embeddings_dir / 'portfolio_embeddings.pkl'
    output_file = results_dir / 'search_results.json'
    
    queries = load_test_queries(queries_file)
    
    print("\nInitializing Embedding Manager...")
    embedding_manager = EmbeddingManager()
    
    print("\nLoading portfolio embeddings...")
    embedding_data = embedding_manager.load_embeddings(embeddings_file)
    
    print("\nInitializing Search Engine...")
    search_engine = LocalSearchEngine(
        embeddings=embedding_data['embeddings'],
        portfolio_ids=embedding_data['portfolio_ids']
    )
    
    print("\nRunning search experiments...")
    all_results = []
    total_searches = sum(len(q['variants']) for q in queries)
    
    with tqdm(total=total_searches, desc="Searching") as pbar:
        for query in queries:
            query_id = query['id']
            base_query = query['base_query']
            category = query['category']
            variants = query['variants']
            
            query_results = {
                'query_id': query_id,
                'base_query': base_query,
                'category': category,
                'variants': {}
            }
            
            for variant in variants:
                variant_type = variant['type']
                variant_text = variant['text']
                
                query_embedding = embedding_manager.create_embeddings(
                    [variant_text],
                    show_progress=False
                )[0]
                
                search_results = search_engine.search(
                    query_embedding=query_embedding,
                    top_k=50
                )
                
                retrieved_ids = [r['portfolio_id'] for r in search_results]
                
                query_results['variants'][variant_type] = {
                    'text': variant_text,
                    'retrieved': retrieved_ids,
                    'top_10_scores': [
                        {'rank': r['rank'], 'id': r['portfolio_id'], 'score': r['score']}
                        for r in search_results[:10]
                    ]
                }
                
                pbar.update(1)
            
            all_results.append(query_results)
    
    output_data = {
        'metadata': {
            'total_queries': len(queries),
            'total_searches': total_searches,
            'top_k': 50,
            'model': 'nlpai-lab/KURE-v1',
            'created_at': datetime.now().isoformat()
        },
        'results': all_results
    }
    
    print(f"\nSaving results to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print("\n" + "="*60)
    print("검색 실험 완료!")
    print("="*60)
    print(f"Total queries: {len(queries)}")
    print(f"Total searches: {total_searches}")
    print(f"Results saved: {output_file}")
    print("="*60)


if __name__ == "__main__":
    main()
