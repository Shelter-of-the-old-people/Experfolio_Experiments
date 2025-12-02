import json
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib
import numpy as np

matplotlib.use('Agg')
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

sys.path.append(str(Path(__file__).parent.parent))


def load_evaluation(filepath: Path):
    """평가 결과 로드"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def plot_category_performance(evaluation_data, output_dir: Path):
    """카테고리별 성능 비교"""
    categories = list(evaluation_data['by_category'].keys())
    
    metrics_to_plot = ['precision@10', 'recall@10', 'map', 'mrr']
    metric_labels = ['Precision@10', 'Recall@10', 'MAP', 'MRR']
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    axes = axes.flatten()
    
    for idx, (metric, label) in enumerate(zip(metrics_to_plot, metric_labels)):
        values = [evaluation_data['by_category'][cat].get(metric, 0) for cat in categories]
        
        ax = axes[idx]
        bars = ax.bar(range(len(categories)), values, color='steelblue', alpha=0.8)
        ax.set_xticks(range(len(categories)))
        ax.set_xticklabels(categories, rotation=45, ha='right')
        ax.set_ylabel(label)
        ax.set_title(f'{label} by Category (Phase 8.5)')
        ax.set_ylim(0, 1.0)
        ax.grid(axis='y', alpha=0.3)
        
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{value:.3f}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    output_file = output_dir / 'category_performance.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ {output_file.name}")


def plot_variant_comparison(evaluation_data, output_dir: Path):
    """변형별 성능 비교"""
    variants = list(evaluation_data['by_variant'].keys())
    
    metrics = ['precision@10', 'recall@10', 'map']
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(variants))
    width = 0.25
    
    for idx, metric in enumerate(metrics):
        values = [evaluation_data['by_variant'][var].get(metric, 0) for var in variants]
        offset = (idx - 1) * width
        bars = ax.bar(x + offset, values, width, label=metric.upper(), alpha=0.8)
        
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{value:.2f}', ha='center', va='bottom', fontsize=8)
    
    ax.set_xlabel('Query Variant Type')
    ax.set_ylabel('Score')
    ax.set_title('Performance Comparison by Query Variant (Phase 8.5)')
    ax.set_xticks(x)
    ax.set_xticklabels(variants, rotation=45, ha='right')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(0, 1.0)
    
    plt.tight_layout()
    output_file = output_dir / 'variant_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ {output_file.name}")


def plot_top_k_curves(evaluation_data, output_dir: Path):
    """Top-K 성능 곡선"""
    k_values = [1, 5, 10, 50]
    
    categories = list(evaluation_data['by_category'].keys())
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Precision@K
    for category in categories:
        precision_values = [
            evaluation_data['by_category'][category].get(f'precision@{k}', 0)
            for k in k_values
        ]
        ax1.plot(k_values, precision_values, marker='o', label=category, linewidth=2)
    
    ax1.set_xlabel('K')
    ax1.set_ylabel('Precision@K')
    ax1.set_title('Precision@K by Category (Phase 8.5)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(0, 1.0)
    
    # Recall@K
    for category in categories:
        recall_values = [
            evaluation_data['by_category'][category].get(f'recall@{k}', 0)
            for k in k_values
        ]
        ax2.plot(k_values, recall_values, marker='o', label=category, linewidth=2)
    
    ax2.set_xlabel('K')
    ax2.set_ylabel('Recall@K')
    ax2.set_title('Recall@K by Category (Phase 8.5)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, 1.0)
    
    plt.tight_layout()
    output_file = output_dir / 'top_k_curves.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ {output_file.name}")


def plot_overall_summary(evaluation_data, output_dir: Path):
    """전체 성능 요약"""
    overall = evaluation_data['overall']
    
    metrics = ['precision@1', 'precision@5', 'precision@10', 
               'recall@10', 'map', 'mrr']
    labels = ['P@1', 'P@5', 'P@10', 'R@10', 'MAP', 'MRR']
    values = [overall.get(m, 0) for m in metrics]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    bars = ax.bar(labels, values, color='steelblue', alpha=0.8)
    ax.set_ylabel('Score')
    ax.set_title('Overall Performance Summary (Phase 8.5)')
    ax.set_ylim(0, 1.0)
    ax.grid(axis='y', alpha=0.3)
    
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{value:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    output_file = output_dir / 'overall_summary.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ {output_file.name}")


def main():
    print("="*60)
    print("Phase 8.5: 결과 시각화")
    print("="*60)
    
    base_dir = Path(__file__).parent.parent
    results_dir = base_dir / 'results' / 'phase85'
    vis_dir = base_dir / 'visualizations' / 'phase85'
    
    evaluation_file = results_dir / 'evaluation_phase85.json'
    
    # 파일 존재 확인
    if not evaluation_file.exists():
        print(f"\n❌ 평가 결과 파일이 없습니다: {evaluation_file}")
        print("먼저 evaluate_results_phase85.py를 실행하세요")
        return
    
    # 출력 디렉토리 생성
    vis_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📂 Loading evaluation: {evaluation_file}")
    evaluation_data = load_evaluation(evaluation_file)
    
    print("\n🎨 Generating visualizations...")
    
    plot_overall_summary(evaluation_data, vis_dir)
    plot_category_performance(evaluation_data, vis_dir)
    plot_variant_comparison(evaluation_data, vis_dir)
    plot_top_k_curves(evaluation_data, vis_dir)
    
    print("\n" + "="*60)
    print("시각화 완료!")
    print("="*60)
    print(f"📁 Output: {vis_dir}/")
    print("  - overall_summary.png")
    print("  - category_performance.png")
    print("  - variant_comparison.png")
    print("  - top_k_curves.png")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()