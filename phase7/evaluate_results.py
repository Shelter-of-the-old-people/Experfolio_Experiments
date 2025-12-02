import json
import sys
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from tqdm import tqdm

sys.path.append(str(Path(__file__).parent))
from utils import compute_all_metrics


def load_json(filepath: Path):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    print("="*60)
    print("KURE 실험: 평가 계산")
    print("="*60)
    
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / 'data'
    results_dir = base_dir / 'results'
    
    search_results_file = results_dir / 'search_results.json'
    ground_truth_file = data_dir / 'ground_truth_mapping.json'
    output_file = results_dir / 'evaluation.json'
    
    print(f"\nLoading search results from: {search_results_file}")
    search_data = load_json(search_results_file)
    
    print(f"Loading ground truth from: {ground_truth_file}")
    ground_truth_data = load_json(ground_truth_file)
    
    gt_mapping = {gt['query_id']: set(gt['relevant_portfolio_ids']) 
                  for gt in ground_truth_data['ground_truth']}
    
    print("\nCalculating evaluation metrics...")
    
    all_evaluations = []
    category_metrics = defaultdict(lambda: defaultdict(list))
    variant_metrics = defaultdict(lambda: defaultdict(list))
    overall_metrics = defaultdict(list)
    
    for query_result in tqdm(search_data['results'], desc="Evaluating"):
        query_id = query_result['query_id']
        base_query = query_result['base_query']
        category = query_result['category']
        
        if query_id not in gt_mapping:
            print(f"Warning: No ground truth for query {query_id}")
            continue
        
        relevant_ids = gt_mapping[query_id]
        
        query_eval = {
            'query_id': query_id,
            'base_query': base_query,
            'category': category,
            'total_relevant': len(relevant_ids),
            'variants': {}
        }
        
        for variant_type, variant_data in query_result['variants'].items():
            retrieved_ids = variant_data['retrieved']
            
            metrics = compute_all_metrics(
                retrieved=retrieved_ids,
                relevant=relevant_ids,
                k_values=[1, 5, 10, 50]
            )
            
            query_eval['variants'][variant_type] = {
                'text': variant_data['text'],
                'metrics': metrics,
                'retrieved_count': len(retrieved_ids)
            }
            
            for metric_name, value in metrics.items():
                category_metrics[category][metric_name].append(value)
                variant_metrics[variant_type][metric_name].append(value)
                overall_metrics[metric_name].append(value)
        
        all_evaluations.append(query_eval)
    
    def compute_averages(metrics_dict):
        return {
            metric: round(sum(values) / len(values), 4) if values else 0.0
            for metric, values in metrics_dict.items()
        }
    
    print("\nComputing aggregate statistics...")
    
    evaluation_results = {
        'metadata': {
            'total_queries': len(all_evaluations),
            'total_searches': sum(len(e['variants']) for e in all_evaluations),
            'evaluated_at': datetime.now().isoformat()
        },
        'overall': compute_averages(overall_metrics),
        'by_category': {
            cat: compute_averages(metrics)
            for cat, metrics in category_metrics.items()
        },
        'by_variant': {
            var: compute_averages(metrics)
            for var, metrics in variant_metrics.items()
        },
        'by_query': all_evaluations
    }
    
    print(f"\nSaving evaluation to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(evaluation_results, f, indent=2, ensure_ascii=False)
    
    print("\n" + "="*60)
    print("평가 완료!")
    print("="*60)
    print("\n📊 Overall Performance:")
    for metric, value in evaluation_results['overall'].items():
        print(f"  {metric:15s}: {value:.4f}")
    
    print("\n📈 Category Performance:")
    for category, metrics in evaluation_results['by_category'].items():
        print(f"\n  {category}:")
        print(f"    Precision@10: {metrics.get('precision@10', 0):.4f}")
        print(f"    Recall@10:    {metrics.get('recall@10', 0):.4f}")
        print(f"    MAP:          {metrics.get('map', 0):.4f}")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
