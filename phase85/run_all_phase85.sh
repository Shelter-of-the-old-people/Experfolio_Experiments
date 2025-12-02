#!/bin/bash

echo "=========================================================================="
echo "Phase 8.5: LLM-Enhanced Search Performance Evaluation"
echo "=========================================================================="

cd "$(dirname "$0")"

echo ""
echo "⚠️  주의사항:"
echo "  1. Phase 8.5 API 서버가 http://localhost:8000 에서 실행 중이어야 합니다"
echo "  2. 순차 처리로 인해 약 20-55분 소요됩니다"
echo "  3. 중간에 중단 시 체크포인트에서 재시작 가능합니다"
echo ""

# 서버 연결 확인
echo "Step 0/4: 서버 연결 확인..."
if ! curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health 2>/dev/null; then
    echo "❌ Phase 8.5 서버가 실행 중이지 않습니다"
    echo "   먼저 서버를 시작하세요: cd ../../ai-service && python main.py"
    exit 1
fi
echo "✅ 서버 연결 확인 완료"

echo ""
read -p "계속하시겠습니까? (y/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "중단되었습니다"
    exit 0
fi

echo ""
echo "Step 1/4: 검색 실험 실행 (API 호출, 순차 처리)..."
python run_search_phase85.py
if [ $? -ne 0 ]; then
    echo "❌ 검색 실행 실패"
    exit 1
fi

echo ""
echo "Step 2/4: 평가 계산..."
python evaluate_results_phase85.py
if [ $? -ne 0 ]; then
    echo "❌ 평가 계산 실패"
    exit 1
fi

echo ""
echo "Step 3/4: 시각화..."
python visualize_results_phase85.py
if [ $? -ne 0 ]; then
    echo "❌ 시각화 실패"
    exit 1
fi

echo ""
echo "Step 4/4: Phase 비교 분석..."
python compare_phases.py
if [ $? -ne 0 ]; then
    echo "❌ 비교 분석 실패"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "✅ Phase 8.5 실험 완료!"
echo "=========================================================================="
echo ""
echo "결과 파일:"
echo "  - results/phase85/search_results_phase85.json"
echo "  - results/phase85/evaluation_phase85.json"
echo "  - visualizations/phase85/*.png"
echo "  - visualizations/comparison/*.png"
echo ""
echo "=========================================================================="