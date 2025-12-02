# Experfolio Search Performance Evaluation

Phase 7 (KURE-v1 Baseline)과 Phase 8.5 (LLM-Enhanced Search)의 검색 성능 비교 실험

## 📊 실험 개요

### Phase 7: KURE-v1 Baseline
- **임베딩**: KURE-v1 (한국어 특화)
- **검색 방식**: 로컬 벡터 검색 (코사인 유사도)
- **특징**: 단순하고 빠름, 재순위 없음
- **결과**: MAP 36.81%, MRR 78.11%

### Phase 8.5: LLM-Enhanced Search
- **임베딩**: OpenAI text-embedding-3-large
- **검색 방식**: API 기반 통합 검색
- **파이프라인**:
  1. 쿼리 재작성 (GPT-4o-mini)
  2. 벡터 검색 (MongoDB, 100개)
  3. LLM Reranker (GPT-4o-mini, Threshold 필터링)
  4. LLM 상세 분석 (GPT-4o, Top 10)
- **특징**: 의미 기반 재순위, 도메인 이해
- **목표**: MAP 45%+, MRR 82%+

## 📁 디렉토리 구조

```
experiments/
├── data/                       # 공통 데이터
│   ├── test_queries_50.json
│   ├── ground_truth_mapping.json
│   └── portfolios_labeled.json
│
├── embeddings/                 # Phase 7 임베딩
│   ├── portfolio_embeddings.pkl
│   └── metadata.json
│
├── results/                    # 실험 결과
│   ├── phase7/
│   │   ├── search_results.json
│   │   └── evaluation.json
│   └── phase85/
│       ├── search_results_phase85.json
│       ├── evaluation_phase85.json
│       └── checkpoint_phase85.json
│
├── visualizations/             # 시각화
│   ├── phase7/
│   ├── phase85/
│   └── comparison/
│
├── phase7/                     # Phase 7 스크립트
│   ├── setup_experiment.py
│   ├── run_search_experiment.py
│   ├── evaluate_results.py
│   ├── visualize_results.py
│   ├── run_all.sh
│   └── utils/
│
├── phase85/                    # Phase 8.5 스크립트
│   ├── run_search_phase85.py
│   ├── evaluate_results_phase85.py
│   ├── visualize_results_phase85.py
│   ├── compare_phases.py
│   ├── run_all_phase85.sh
│   └── utils/
│
└── shared/                     # 공유 유틸
    └── metrics.py
```

## 🚀 실행 방법

### 환경 설정

```bash
cd experiments
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Phase 7 실행 (Baseline)

```bash
cd phase7
bash run_all.sh
```

**단계별 실행:**
```bash
python setup_experiment.py          # 임베딩 생성
python run_search_experiment.py     # 검색 실행
python evaluate_results.py          # 평가 계산
python visualize_results.py         # 시각화
```

### Phase 8.5 실행 (LLM-Enhanced)

**1. 서버 시작**
```bash
cd ../../ai-service
python main.py
# → http://localhost:8001 에서 실행
```

**2. 실험 실행**
```bash
cd ../experiments/phase85
bash run_all_phase85.sh
```

**단계별 실행:**
```bash
python run_search_phase85.py           # 검색 실행 (20-55분 소요)
python evaluate_results_phase85.py     # 평가 계산
python visualize_results_phase85.py    # 시각화
python compare_phases.py               # Phase 비교
```

## ⚠️ 주의사항

### Phase 8.5 실행 시

1. **순차 처리 필수**
   - Rate Limit 회피를 위해 순차 처리
   - 병렬 처리 불가
   - 예상 소요 시간: 20-55분

2. **서버 상태 확인**
   - `http://localhost:8001` 에서 실행 중이어야 함
   - API 응답 시간: 5-6초/쿼리

3. **중간 저장**
   - 10개 쿼리마다 자동 저장
   - `checkpoint_phase85.json` 생성
   - Ctrl+C로 중단 시 재시작 가능

4. **에러 처리**
   - API 실패 시 3회 재시도
   - Rate Limit 시 대기 후 재시도
   - Timeout: 60초

## 📊 평가 지표

| 지표 | 설명 | 목표 |
|------|------|------|
| **Precision@10** | 상위 10개 중 정답 비율 | 70%+ |
| **Recall@10** | 전체 정답 중 상위 10개에 포함된 비율 | 40%+ |
| **MAP** | Mean Average Precision | 50%+ |
| **MRR** | Mean Reciprocal Rank (첫 정답 위치) | 80%+ |
| **NDCG@10** | Normalized Discounted Cumulative Gain | 70%+ |

## 📈 결과 분석

### Phase 7 결과

```
Overall Performance:
  - Precision@10: 59.07%
  - Recall@10:    22.45%
  - MAP:          36.81%
  - MRR:          78.11%
  
카테고리별 약점:
  - IMPLICIT_INTENT: Recall 6.79% (암묵적 의도 파악 실패)
  - DOMAIN_SPECIFIC: Precision 32.50% (도메인 용어 이해 부족)
```

### Phase 8.5 예상 개선

```
예상 성능:
  - MAP: 36.81% → 45.00% (+8.19%)
  - Recall@10: 22.45% → 30.00% (+7.55%)
  - IMPLICIT Recall: 6.79% → 20.00% (+13.21%)
  - DOMAIN Precision: 32.50% → 50.00% (+17.50%)

등급: B (67점) → A- (75점)
```

## 🔧 문제 해결

### Phase 8.5 서버 연결 실패
```bash
# 서버 상태 확인
curl http://localhost:8001/health

# 서버 로그 확인
cd ../../ai-service
tail -f logs/app.log
```

### 체크포인트에서 재시작
```bash
# checkpoint_phase85.json이 있으면 자동으로 물어봄
python run_search_phase85.py
# → "체크포인트 발견! 이어서 실행하시겠습니까? (y/n):"
```

### API Rate Limit 초과
- 자동으로 재시도 로직 작동
- 대기 시간: 5초 → 10초 → 15초
- 최대 3회 재시도

## 📝 테스트 데이터

- **총 쿼리**: 50개
- **총 포트폴리오**: 652개
- **정답 매칭**: 1,985개
- **평균 정답 수**: 39.7개/쿼리
- **카테고리**: 5개 (OR_CONDITION, AMBIGUOUS_SHORT, SPECIFIC_DETAILED, DOMAIN_SPECIFIC, IMPLICIT_INTENT)

## 📞 문의

- **프로젝트**: Experfolio AI Service
- **실험 일시**: 2025-01-10
- **버전**: Phase 7 & Phase 8.5

---

**마지막 업데이트**: 2025-01-10