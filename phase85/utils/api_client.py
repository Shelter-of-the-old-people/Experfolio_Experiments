import requests
import time
from typing import Optional, Dict
from datetime import datetime


class APIClient:
    """
    Phase 8.5 API 호출 클라이언트
    
    특징:
    - 재시도 로직 포함
    - Rate Limit 처리
    - Timeout 핸들링
    - 상세 에러 로깅
    """
    
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url
        self.total_requests = 0
        self.failed_requests = 0
        self.retry_count = 0
        
    def search(
        self, 
        query: str, 
        retry_count: int = 3,
        retry_delay: int = 5,
        timeout: int = 60
    ) -> Optional[Dict]:
        """
        검색 API 호출 (재시도 로직 포함)
        
        Args:
            query: 검색 쿼리
            retry_count: 최대 재시도 횟수
            retry_delay: 재시도 대기 시간 (초)
            timeout: 요청 타임아웃 (초)
        
        Returns:
            API 응답 dict 또는 None (실패 시)
        """
        self.total_requests += 1
        
        for attempt in range(retry_count):
            try:
                response = requests.post(
                    f"{self.base_url}/ai/search",
                    json={"query": query},
                    timeout=timeout
                )
                
                if response.status_code == 200:
                    return response.json()
                    
                elif response.status_code == 429:
                    wait_time = retry_delay * (attempt + 1)
                    print(f"    ⚠️  Rate Limit, waiting {wait_time}s...")
                    time.sleep(wait_time)
                    self.retry_count += 1
                    
                elif response.status_code >= 500:
                    print(f"    ❌ Server Error {response.status_code}")
                    if attempt < retry_count - 1:
                        time.sleep(retry_delay)
                    self.retry_count += 1
                    
                else:
                    print(f"    ❌ Error {response.status_code}: {response.text[:100]}")
                    break
                    
            except requests.Timeout:
                print(f"    ⏱️  Timeout (attempt {attempt+1}/{retry_count})")
                if attempt < retry_count - 1:
                    time.sleep(retry_delay)
                self.retry_count += 1
                
            except requests.ConnectionError:
                print(f"    🔌 Connection Error (attempt {attempt+1}/{retry_count})")
                if attempt < retry_count - 1:
                    time.sleep(retry_delay * 2)
                self.retry_count += 1
                
            except Exception as e:
                print(f"    ❌ Unexpected Error: {str(e)}")
                if attempt < retry_count - 1:
                    time.sleep(retry_delay)
                self.retry_count += 1
        
        self.failed_requests += 1
        return None
    
    def get_stats(self) -> Dict:
        """API 호출 통계 반환"""
        success_rate = (
            (self.total_requests - self.failed_requests) / self.total_requests * 100
            if self.total_requests > 0 else 0
        )
        
        return {
            'total_requests': self.total_requests,
            'successful_requests': self.total_requests - self.failed_requests,
            'failed_requests': self.failed_requests,
            'retry_count': self.retry_count,
            'success_rate': round(success_rate, 2)
        }
    
    def print_stats(self):
        """통계 출력"""
        stats = self.get_stats()
        print(f"\n📊 API 호출 통계:")
        print(f"  - 총 요청: {stats['total_requests']}")
        print(f"  - 성공: {stats['successful_requests']}")
        print(f"  - 실패: {stats['failed_requests']}")
        print(f"  - 재시도: {stats['retry_count']}")
        print(f"  - 성공률: {stats['success_rate']:.1f}%")