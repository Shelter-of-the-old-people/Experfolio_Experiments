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


def compare_overall_performance(phase7_data, phase85_data, output_dir: Path):
    """전체 성능 비교"""
    metrics = ['precision@10', 'recall@10', 'map', 'mrr', 'ndcg@10']
    labels = ['Precision@10', 'Recall@10', 'MAP', 'MRR', 'NDCG@10']
    
    phase7_values = [phase7_data['overall'].get(m, 0) for m in metrics]
    phase85_values = [phase85_data['overall'].get(m, 0) for m in metrics]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(metrics))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, phase7_values, width, label='Phase 7', alpha=0.8, color='coral')
    bars2 = ax.bar(x + width/2, phase85_values, width, label='Phase 8.5', alpha=0.8, color='steelblue')
    
    ax.set_ylabel('Score')
    ax.set_title('Phase 7 vs Phase 8.5: Overall Performance Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(0, 1.0)
    
    # 값 표시
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.3f}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    output_file = output_dir / 'phase_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ {output_file.name}")


def plot_improvement_chart(phase7_data, phase85_data, output_dir: Path):
    """개선율 차트"""
    metrics = ['precision@10', 'recall@10', 'map', 'mrr']
    labels = ['Precision@10', 'Recall@10', 'MAP', 'MRR']
    
    improvements = []
    for metric in metrics:
        p7 = phase7_data['overall'].get(metric, 0)
        p85 = phase85_data['overall'].get(metric, 0)
        if p7 > 0:
            improvement = ((p85 - p7) / p7) * 100
        else:
            improvement = 0
        improvements.append(improvement)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['green' if imp > 0 else 'red' for imp in improvements]
    bars = ax.barh(labels, improvements, color=colors, alpha=0.7)
    
    ax.set_xlabel('Improvement (%)')
    ax.set_title('Phase 8.5 Improvement over Phase 7')
    ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
    ax.grid(axis='x', alpha=0.3)
    
    # 값 표시
    for bar, imp in zip(bars, improvements):
        width = bar.get_width()
        label_x = width + (5 if width > 0 else -5)
        ha = 'left' if width > 0 else 'right'
        ax.text(label_x, bar.get_y() + bar.get_height()/2.,
               f'{imp:+.1f}%', ha=ha, va='center', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    output_file = output_dir / 'improvement_chart.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ {output_file.name}")


def plot_category_improvement(phase7_data, phase85_data, output_dir: Path):
    """카테고리별 개선 비교"""
    categories = list(phase7_data['by_category'].keys())
    metrics = ['precision@10', 'recall@10', 'map']
    metric_labels = ['Precision@10', 'Recall@10', 'MAP']
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    for idx, (metric, label) in enumerate(zip(metrics, metric_labels)):
        ax = axes[idx]
        
        phase7_values = [phase7_data['by_category'][cat].get(metric, 0) for cat in categories]
        phase85_values = [phase85_data['by_category'][cat].get(metric, 0) for cat in categories]
        
        x = np.arange(len(categories))
        width = 0.35
        
        ax.bar(x - width/2, phase7_values, width, label='Phase 7', alpha=0.8, color='coral')
        ax.bar(x + width/2, phase85_values, width, label='Phase 8.5', alpha=0.8, color='steelblue')
        
        ax.set_ylabel(label)
        ax.set_title(f'{label} by Category')
        ax.set_xticks(x)
        ax.set_xticklabels(categories, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        ax.set_ylim(0, 1.0)
    
    plt.tight_layout()
    output_file = output_dir / 'category_improvement.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✅ {output_file.name}")


def print_comparison_table(phase7_data, phase85_data):
    """비교 테이블 출력"""
    print("\n" + "="*80)
    print("Phase 7 vs Phase 8.5 상세 비교")
    print("="*80)
    
    metrics = [
        ('precision@1', 'Precision@1'),
        ('precision@5', 'Precision@5'),
        ('precision@10', 'Precision@10'),
        ('recall@10', 'Recall@10'),
        ('map', 'MAP'),
        ('mrr', 'MRR'),
        ('ndcg@10', 'NDCG@10')
    ]
    
    print(f"\n{'Metric':<20} {'Phase 7':<12} {'Phase 8.5':<12} {'Change':<12} {'Improvement'}")
    print("-" * 80)
    
    for metric, label in metrics:
        p7 = phase7_data['overall'].get(metric, 0)
        p85 = phase85_data['overall'].get(metric, 0)
        diff = p85 - p7
        imp = ((diff / p7) * 100) if p7 > 0 else 0
        
        status = "✅" if diff > 0 else ("⚠️" if diff == 0 else "❌")
        print(f"{label:<20} {p7:.4f}       {p85:.4f}       {diff:+.4f}      {imp:+.1f}% {status}")
    
    print("\n" + "="*80)
    print("카테고리별 성능 (Precision@10)")
    print("="*80)
    
    categories = list(phase7_data['by_category'].keys())
    print(f"\n{'Category':<25} {'Phase 7':<12} {'Phase 8.5':<12} {'Improvement'}")
    print("-" * 80)
    
    for cat in categories:
        p7 = phase7_data['by_category'][cat].get('precision@10', 0)
        p85 = phase85_data['by_category'][cat].get('precision@10', 0)
        diff = p85 - p7
        imp = ((diff / p7) * 100) if p7 > 0 else 0
        
        status = "✅" if diff > 0 else ("⚠️" if diff == 0 else "❌")
        print(f"{cat:<25} {p7:.4f}       {p85:.4f}       {imp:+.1f}% {status}")
    
    print("\n" + "="*80 + "\n")


def main():
    print("="*60)
    print("Phase 7 vs Phase 8.5 비교 분석")
    print("="*60)
    
    base_dir = Path(__file__).parent.parent
    results_dir = base_dir / 'results'
    vis_dir = base_dir / 'visualizations' / 'comparison'
    
    phase7_file = results_dir / 'phase7' / 'evaluation.json'
    phase85_file = results_dir / 'phase85' / 'evaluation_phase85.json'
    
    # 파일 존재 확인
    if not phase7_file.exists():
        print(f"\n❌ Phase 7 결과가 없습니다: {phase7_file}")
        return
    
    if not phase85_file.exists():
        print(f"\n❌ Phase 8.5 결과가 없습니다: {phase85_file}")
        print("먼저 evaluate_results_phase85.py를 실행하세요")
        return
    
    # 출력 디렉토리 생성
    vis_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📂 Loading Phase 7 results: {phase7_file}")
    phase7_data = load_evaluation(phase7_file)
    
    print(f"📂 Loading Phase 8.5 results: {phase85_file}")
    phase85_data = load_evaluation(phase85_file)
    
    print("\n🎨 Generating comparison visualizations...")
    
    compare_overall_performance(phase7_data, phase85_data, vis_dir)
    plot_improvement_chart(phase7_data, phase85_data, vis_dir)
    plot_category_improvement(phase7_data, phase85_data, vis_dir)
    
    print("\n" + "="*60)
    print("시각화 완료!")
    print("="*60)
    print(f"📁 Output: {vis_dir}/")
    print("  - phase_comparison.png")
    print("  - improvement_chart.png")
    print("  - category_improvement.png")
    print("="*60)
    
    # 상세 비교 테이블 출력
    print_comparison_table(phase7_data, phase85_data)


if __name__ == "__main__":
    main()