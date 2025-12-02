#!/bin/bash

echo "=================================================="
echo "KURE-v1 검색 최적화 실험 - 전체 실행"
echo "=================================================="

cd "$(dirname "$0")"

echo ""
echo "Step 1/4: 임베딩 생성..."
python setup_experiment.py
if [ $? -ne 0 ]; then
    echo "❌ 임베딩 생성 실패"
    exit 1
fi

echo ""
echo "Step 2/4: 검색 실험 실행..."
python run_search_experiment.py
if [ $? -ne 0 ]; then
    echo "❌ 검색 실행 실패"
    exit 1
fi

echo ""
echo "Step 3/4: 평가 계산..."
python evaluate_results.py
if [ $? -ne 0 ]; then
    echo "❌ 평가 계산 실패"
    exit 1
fi

echo ""
echo "Step 4/4: 시각화..."
python visualize_results.py
if [ $? -ne 0 ]; then
    echo "❌ 시각화 실패"
    exit 1
fi

echo ""
echo "=================================================="
echo "✅ 실험 완료!"
echo "=================================================="
echo ""
echo "결과 파일:"
echo "  - results/search_results.json"
echo "  - results/evaluation.json"
echo "  - visualizations/*.png"
echo ""
echo "=================================================="
