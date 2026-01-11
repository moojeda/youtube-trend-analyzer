# YouTube Shorts 트렌드 분석 시스템 - 개발 TODO

> **프로젝트**: YouTube Trend Analyzer
> **버전**: 1.0
> **시작일**: 2025-01-11
> **상태**: 진행 중

---

## 진행 상황 요약

| Phase | 상태 | 진행률 | 완료 항목 |
|-------|------|--------|-----------|
| Phase 1: 기반 구축 | ⬜ 대기 | 0% | 0/6 |
| Phase 2: 수집 시스템 | ⬜ 대기 | 0% | 0/6 |
| Phase 3: 분석 엔진 | ⬜ 대기 | 0% | 0/6 |
| Phase 4: API 개발 | ⬜ 대기 | 0% | 0/6 |
| Phase 5: 테스트 및 배포 | ⬜ 대기 | 0% | 0/6 |

**전체 진행률**: 0/30 (0%)

---

## Phase 1: 기반 구축

### 1.1 프로젝트 초기 설정
- [ ] Poetry 프로젝트 초기화 (`pyproject.toml`)
- [ ] 린터 설정 (Ruff)
- [ ] 포매터 설정 (Black)
- [ ] pre-commit hooks 설정
- [ ] `.gitignore` 작성

### 1.2 Docker 환경 설정
- [ ] PostgreSQL Docker 컨테이너 설정
- [ ] Redis Docker 컨테이너 설정
- [ ] `docker-compose.yml` 작성 (개발용)
- [ ] 네트워크 및 볼륨 설정

### 1.3 데이터베이스 모델 정의
- [ ] SQLAlchemy 2.0 기본 설정
- [ ] `categories` 테이블 모델
- [ ] `channels` 테이블 모델
- [ ] `videos` 테이블 모델
- [ ] `video_snapshots` 테이블 모델
- [ ] `trend_reports` 테이블 모델

### 1.4 마이그레이션 설정
- [ ] Alembic 초기화
- [ ] 초기 마이그레이션 스크립트 생성
- [ ] 마이그레이션 실행 테스트

### 1.5 YouTube API 연동
- [ ] YouTube API 키 발급
- [ ] API 키 환경변수 설정
- [ ] 연동 테스트 스크립트 작성
- [ ] 연동 테스트 통과 확인

### 1.6 설정 파일 구조
- [ ] `config/settings.py` - Pydantic Settings 기반 환경 설정
- [ ] `config/categories.yaml` - 카테고리/키워드 정의
- [ ] `.env.example` 템플릿 작성

---

## Phase 2: 수집 시스템 (Collectors)

### 2.1 YouTube API 래퍼 클래스
- [ ] `collectors/youtube_api.py` 생성
- [ ] API 클라이언트 초기화
- [ ] 비디오 검색 메서드 (`search.list`)
- [ ] 비디오 상세 조회 메서드 (`videos.list`)
- [ ] 채널 정보 조회 메서드 (`channels.list`)
- [ ] 에러 핸들링 및 재시도 로직

### 2.2 인기 급상승 수집기
- [ ] `collectors/trending_collector.py` 생성
- [ ] 인기 급상승 영상 수집 (`chart=mostPopular`)
- [ ] Shorts 필터링 (60초 이하, #shorts 태그)
- [ ] 수집 결과 DB 저장

### 2.3 키워드 검색 수집기
- [ ] 카테고리별 키워드 검색 구현
- [ ] 검색 결과 중복 제거
- [ ] 최근 7일 이내 영상 필터링

### 2.4 채널 추적 수집기
- [ ] `collectors/channel_tracker.py` 생성
- [ ] 특정 채널 최신 영상 수집
- [ ] 채널 구독자 수 업데이트

### 2.5 APScheduler 설정
- [ ] `scheduler/jobs.py` 생성
- [ ] 인기 급상승 수집 (매 1시간)
- [ ] 키워드 검색 (매 6시간)
- [ ] 채널 신규 영상 (매 3시간)
- [ ] 기존 영상 업데이트 (매 12시간)

### 2.6 할당량 모니터링
- [ ] API 호출 횟수 추적
- [ ] 일일 할당량 (10,000 units) 모니터링
- [ ] 할당량 초과 시 알림 로직
- [ ] 할당량 기반 스케줄 조정

---

## Phase 3: 분석 엔진 (Analyzers)

### 3.1 바이럴 점수 계산
- [ ] `analyzers/viral_score.py` 생성
- [ ] 시간당 조회수 계산 (`views_per_hour`)
- [ ] 구독자 대비 조회수 비율 (`subscriber_ratio`)
- [ ] 인게이지먼트 비율 계산 (`engagement_rate`)
- [ ] 종합 바이럴 점수 공식 구현
- [ ] 점수 등급 분류 (S/A/B/C/D)

### 3.2 시계열 스냅샷
- [ ] 스냅샷 저장 로직 구현
- [ ] 스냅샷 수집 스케줄 설정
- [ ] 성장 추이 계산 메서드

### 3.3 패턴 분석
- [ ] `analyzers/pattern_detector.py` 생성
- [ ] 제목 패턴 분석 (질문형, 숫자, 이모지)
- [ ] 키워드 빈도 분석
- [ ] 업로드 타이밍 분석 (요일별/시간대별)
- [ ] 영상 길이 분포 분석
- [ ] 훅 유형 분류

### 3.4 Claude API 연동
- [ ] `analyzers/ai_analyzer.py` 생성
- [ ] Anthropic 클라이언트 설정
- [ ] API 호출 래퍼 구현
- [ ] 에러 핸들링

### 3.5 AI 프롬프트 최적화
- [ ] 분석 프롬프트 템플릿 작성
- [ ] JSON 응답 파싱 로직
- [ ] 아이디어 생성 프롬프트 작성
- [ ] 프롬프트 버전 관리

### 3.6 리포트 생성
- [ ] 일일 트렌드 리포트 생성
- [ ] 카테고리별 요약 생성
- [ ] 리포트 DB 저장
- [ ] 리포트 조회 API용 데이터 포맷

---

## Phase 4: API 개발

### 4.1 FastAPI 앱 구조
- [ ] `api/main.py` - FastAPI 앱 초기화
- [ ] CORS 설정
- [ ] 미들웨어 설정 (로깅, 에러 핸들링)
- [ ] 라우터 구조 설정

### 4.2 Pydantic 스키마
- [ ] `api/schemas.py` 생성
- [ ] 카테고리 스키마
- [ ] 비디오 스키마
- [ ] 트렌드 응답 스키마
- [ ] 아이디어 스키마
- [ ] 리포트 스키마

### 4.3 엔드포인트 구현
- [ ] `GET /api/v1/categories` - 카테고리 목록
- [ ] `GET /api/v1/trends/{category_id}` - 카테고리별 트렌드
- [ ] `GET /api/v1/trends/{category_id}/top` - 상위 N개 영상
- [ ] `GET /api/v1/videos/{video_id}` - 영상 상세
- [ ] `GET /api/v1/videos/{video_id}/history` - 성장 히스토리
- [ ] `GET /api/v1/ideas/{category_id}` - AI 생성 아이디어
- [ ] `GET /api/v1/reports/{category_id}/latest` - 최신 리포트
- [ ] `POST /api/v1/webhooks/trigger` - 수동 웹훅 트리거
- [ ] `GET /api/v1/health` - 헬스체크

### 4.4 n8n 웹훅 연동
- [ ] 웹훅 서비스 클래스 구현
- [ ] 신규 바이럴 감지 웹훅
- [ ] 일일 리포트 웹훅
- [ ] 아이디어 생성 완료 웹훅
- [ ] 웹훅 페이로드 포맷 정의

### 4.5 API 문서화
- [ ] Swagger UI 설정 확인
- [ ] 엔드포인트 설명 추가
- [ ] 예제 응답 추가
- [ ] API 버전 관리

### 4.6 응답 캐싱
- [ ] Redis 캐시 클라이언트 설정
- [ ] 트렌드 데이터 캐싱
- [ ] 캐시 TTL 설정
- [ ] 캐시 무효화 로직

---

## Phase 5: 테스트 및 배포

### 5.1 단위 테스트
- [ ] `tests/test_collectors.py` - 수집기 테스트
- [ ] `tests/test_analyzers.py` - 분석기 테스트
- [ ] `tests/test_viral_score.py` - 바이럴 점수 테스트
- [ ] Mock 데이터 준비

### 5.2 통합 테스트
- [ ] `tests/test_api.py` - API 엔드포인트 테스트
- [ ] DB 연동 테스트
- [ ] 전체 파이프라인 테스트

### 5.3 Docker 설정
- [ ] `Dockerfile` 작성
- [ ] 멀티스테이지 빌드 적용
- [ ] 이미지 크기 최적화

### 5.4 docker-compose.yml 완성
- [ ] 프로덕션용 설정 분리
- [ ] 환경변수 관리
- [ ] 헬스체크 설정
- [ ] 로그 볼륨 설정

### 5.5 배포 스크립트
- [ ] `scripts/deploy.sh` 작성
- [ ] DB 마이그레이션 자동화
- [ ] 롤백 스크립트

### 5.6 모니터링 설정
- [ ] 로깅 포맷 설정 (JSON)
- [ ] API 응답 시간 모니터링
- [ ] DB 연결 상태 모니터링
- [ ] YouTube API 할당량 모니터링
- [ ] Slack 알림 연동

---

## 버그 및 이슈 트래킹

| ID | 설명 | 상태 | 우선순위 | 담당 |
|----|------|------|----------|------|
| - | - | - | - | - |

---

## 완료된 항목 로그

| 날짜 | 항목 | Phase |
|------|------|-------|
| - | - | - |

---

## 참고 사항

### API 할당량 계산
- `search.list`: 100 units/요청
- `videos.list`: 1 unit/요청
- 일일 할당량: 10,000 units
- 예상 일일 호출: ~80-100회 검색 + 500-1000회 상세 조회

### 바이럴 점수 공식
```
viral_score = (views_per_hour × 0.40)
            + (subscriber_ratio × 100 × 0.35)
            + (engagement_rate × 1000 × 0.25)
```

### 점수 등급
| 등급 | 점수 범위 |
|------|----------|
| S | 90 이상 |
| A | 70-89 |
| B | 50-69 |
| C | 30-49 |
| D | 30 미만 |

---

**마지막 업데이트**: 2025-01-11
