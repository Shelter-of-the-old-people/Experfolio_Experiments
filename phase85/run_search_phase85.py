import json
import sys
import time
from pathlib import Path
from datetime import datetime
from tqdm import tqdm
from typing import Dict, List, Optional

sys.path.append(str(Path(__file__).parent.parent))
from phase85.utils import APIClient


class Phase85SearchExperiment:
    """
    Phase 8.5 검색 실험 실행기
    
    특징:
    - 순차 처리 (Rate Limit 회피)
    - 중간 저장 (10개 쿼리마다)
    - 에러 복구
    - 진행 상황 추적
    """
    
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.api_client = APIClient(base_url)
        self.results_cache = []
        
    def convert_to_phase7_format(self, api_response: Dict) -> List[Dict]:
        """
        Phase 8.5 API 응답을 Phase 7 형식으로 변환
        
        API 응답:
        {
            "candidates": [{"userId": "...", "matchScore": 0.92, ...}],
            "alternativeCandidates": [{"userId": "...", "llm_rerank_score": 0.68, ...}]
        }
        
        Phase 7 형식:
        [
            {"rank": 1, "portfolio_id": "...", "score": 0.92},
            ...
        ]
        """
        results = []
        rank = 1
        
        # candidates (1-10위)
        for candidate in api_response.get('candidates', []):
            results.append({
                'rank': rank,
                'portfolio_id': candidate['userId'],
                'score': candidate.get('matchScore', 0.0)
            })
            rank += 1
        
        # alternativeCandidates (11위~)
        for alt in api_response.get('alternativeCandidates', []):
            results.append({
                'rank': rank,
                'portfolio_id': alt['userId'],
                'score': alt.get('llm_rerank_score', 0.0)
            })
            rank += 1
        
        return results[:50]
    
    def run_experiment(
        self, 
        queries: List[Dict],
        checkpoint_file: Path,
        resume_from_checkpoint: bool = False
    ) -> List[Dict]:
        """
        검색 실험 순차 실행
        
        Args:
            queries: 테스트 쿼리 목록
            checkpoint_file: 중간 저장 파일 경로
            resume_from_checkpoint: 체크포인트에서 재개 여부
        
        Returns:
            전체 검색 결과
        """
        all_results = []
        start_query_idx = 0
        
        # 체크포인트에서 재개
        if resume_from_checkpoint and checkpoint_file.exists():
            print(f"\n📂 Loading checkpoint: {checkpoint_file}")
            with open(checkpoint_file, 'r', encoding='utf-8') as f:
                checkpoint_data = json.load(f)
            all_results = checkpoint_data.get('results', [])
            start_query_idx = len(all_results)
            print(f"✅ Resuming from query {start_query_idx + 1}/{len(queries)}")
        
        total_searches = sum(len(q['variants']) for q in queries[start_query_idx:])
        
        print(f"\n{'='*60}")
        print(f"Phase 8.5 검색 실험 정보")
        print(f"{'='*60}")
        print(f"  총 쿼리: {len(queries)}개")
        print(f"  실행할 쿼리: {len(queries) - start_query_idx}개")
        print(f"  총 검색: {total_searches}회")
        print(f"  예상 소요 시간: {total_searches * 6 / 60:.1f}분 (쿼리당 6초)")
        print(f"  처리 방식: 순차 처리 (병렬 불가)")
        print(f"  중간 저장: 10개 쿼리마다")
        print(f"{'='*60}\n")
        
        completed = 0
        failed = 0
        start_time = time.time()
        
        with tqdm(total=total_searches, desc="검색 실행") as pbar:
            for query_idx in range(start_query_idx, len(queries)):
                query = queries[query_idx]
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
                
                # 각 변형을 순차적으로 처리
                for variant_idx, variant in enumerate(variants):
                    variant_type = variant['type']
                    variant_text = variant['text']
                    
                    pbar.set_description(
                        f"Q{query_id:02d}/{len(queries)} "
                        f"V{variant_idx+1}/{len(variants)} "
                        f"({variant_type[:8]})"
                    )
                    
                    # API 호출 (순차)
                    api_response = self.api_client.search(
                        query=variant_text,
                        retry_count=3,
                        retry_delay=5,
                        timeout=60
                    )
                    
                    if api_response:
                        # 성공
                        converted_results = self.convert_to_phase7_format(api_response)
                        retrieved_ids = [r['portfolio_id'] for r in converted_results]
                        
                        query_results['variants'][variant_type] = {
                            'text': variant_text,
                            'retrieved': retrieved_ids,
                            'top_10_scores': [
                                {
                                    'rank': r['rank'],
                                    'id': r['portfolio_id'],
                                    'score': r['score']
                                }
                                for r in converted_results[:10]
                            ]
                        }
                        completed += 1
                    else:
                        # 실패
                        query_results['variants'][variant_type] = {
                            'text': variant_text,
                            'retrieved': [],
                            'top_10_scores': [],
                            'error': 'API call failed after retries'
                        }
                        failed += 1
                    
                    pbar.update(1)
                    
                    # Rate Limit 방지 대기
                    time.sleep(0.5)
                
                all_results.append(query_results)
                
                # 10개 쿼리마다 중간 저장
                if (query_idx + 1) % 10 == 0:
                    self._save_checkpoint(all_results, checkpoint_file)
                    elapsed = time.time() - start_time
                    remaining = (elapsed / (query_idx + 1 - start_query_idx)) * (len(queries) - query_idx - 1)
                    print(f"\n  💾 Checkpoint: {query_idx + 1}/{len(queries)} 쿼리 완료")
                    print(f"     경과: {elapsed/60:.1f}분, 예상 남은 시간: {remaining/60:.1f}분")
        
        elapsed_total = time.time() - start_time
        
        print(f"\n\n{'='*60}")
        print(f"검색 실험 완료")
        print(f"{'='*60}")
        print(f"  성공: {completed}/{total_searches}")
        print(f"  실패: {failed}/{total_searches}")
        print(f"  총 소요 시간: {elapsed_total/60:.1f}분")
        print(f"  평균 속도: {elapsed_total/total_searches:.1f}초/검색")
        print(f"{'='*60}\n")
        
        # API 통계 출력
        self.api_client.print_stats()
        
        return all_results
    
    def _save_checkpoint(self, results: List[Dict], filepath: Path):
        """중간 결과 저장"""
        checkpoint_data = {
            'metadata': {
                'checkpoint': True,
                'completed_queries': len(results),
                'saved_at': datetime.now().isoformat()
            },
            'results': results
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(checkpoint_data, f, indent=2, ensure_ascii=False)


def main():
    print("="*60)
    print("Phase 8.5: 검색 실험 실행 (순차 처리)")
    print("="*60)
    
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / 'data'
    results_dir = base_dir / 'results' / 'phase85'
    
    queries_file = data_dir / 'test_queries_50.json'
    output_file = results_dir / 'search_results_phase85.json'
    checkpoint_file = results_dir / 'checkpoint_phase85.json'
    
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # 테스트 쿼리 로드
    print(f"\n📂 Loading queries: {queries_file}")
    with open(queries_file, 'r', encoding='utf-8') as f:
        queries_data = json.load(f)
    queries = queries_data.get('queries', [])
    
    print(f"✅ Loaded {len(queries)} queries")
    
    # 체크포인트 확인
    resume = False
    if checkpoint_file.exists():
        response = input(f"\n⚠️  체크포인트 발견! 이어서 실행하시겠습니까? (y/n): ")
        resume = response.lower() == 'y'
    
    # 실험 실행
    experiment = Phase85SearchExperiment(base_url="http://localhost:8001")
    
    print("\n⚠️  주의사항:")
    print("  1. Phase 8.5 서버가 http://localhost:8001 에서 실행 중이어야 합니다")
    print("  2. 순차 처리로 인해 시간이 오래 걸립니다 (예상 20-55분)")
    print("  3. 10개 쿼리마다 자동 저장됩니다")
    print("  4. Ctrl+C로 중단 시 체크포인트에서 재시작 가능합니다")
    
    input("\n계속하려면 Enter를 누르세요...")
    
    try:
        all_results = experiment.run_experiment(
            queries=queries, 
            checkpoint_file=checkpoint_file,
            resume_from_checkpoint=resume
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  사용자가 중단했습니다")
        print(f"💾 중간 결과는 {checkpoint_file}에 저장되어 있습니다")
        print("재시작 시 이어서 실행할 수 있습니다")
        return
    
    # 최종 결과 저장
    output_data = {
        'metadata': {
            'phase': '8.5',
            'total_queries': len(queries),
            'total_searches': sum(len(q['variants']) for q in queries),
            'system': 'Query Rewrite + OpenAI Embedding + LLM Reranker + LLM Analysis',
            'api_endpoint': 'http://localhost:8001/ai/search',
            'processing_mode': 'sequential',
            'created_at': datetime.now().isoformat()
        },
        'results': all_results
    }
    
    print(f"\n💾 Saving final results: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print("검색 실험 완료!")
    print(f"{'='*60}")
    print(f"  결과 파일: {output_file}")
    print(f"  체크포인트: {checkpoint_file}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()