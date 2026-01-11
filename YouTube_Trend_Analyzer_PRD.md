# Product Requirements Document (PRD)

# YouTube Shorts 트렌드 분석 시스템

**YouTube Trend Analyzer**

---

| 항목 | 내용 |
|------|------|
| 버전 | 1.0 |
| 작성일 | 2025년 1월 |
| 상태 | Draft |

---

## 1. 개요

### 1.1 제품 비전

다양한 분야의 YouTube Shorts 채널을 효율적으로 운영하기 위한 **데이터 기반 트렌드 분석 시스템**을 구축한다. 

이 시스템은 인기 영상 패턴을 자동으로 분석하고, AI를 활용하여 콘텐츠 아이디어를 생성하며, 기존 n8n 영상 자동 생성 파이프라인과 연동하여 End-to-End 자동화를 실현한다.

### 1.2 목표

- 다중 카테고리(50개 이상) 동시 트렌드 모니터링
- 바이럴 가능성 높은 영상 조기 감지 (업로드 24시간 이내)
- AI 기반 콘텐츠 패턴 분석 및 아이디어 자동 생성
- n8n 영상 생성 시스템과 원활한 연동
- 데이터 기반 의사결정으로 채널 성장률 향상

### 1.3 범위

| 구분 | 포함 | 제외 |
|------|------|------|
| 플랫폼 | YouTube Shorts | TikTok, Instagram Reels (추후 확장) |
| 분석 대상 | 제목, 조회수, 인게이지먼트, 채널 정보 | 썸네일 이미지 분석, 음원 분석 |
| AI 기능 | 패턴 분석, 아이디어 생성 | 영상 자동 생성 (n8n에서 담당) |
| 연동 | n8n, REST API | 직접 영상 업로드 |

---

## 2. 시스템 아키텍처

### 2.1 전체 구조

```
┌─────────────────────────────────────────────────────────────────┐
│                    YouTube Trend Analyzer                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │  Collectors  │───▶│   Database   │───▶│  Analyzers   │       │
│  │              │    │  (PostgreSQL)│    │              │       │
│  │ • YouTube API│    │              │    │ • Viral Score│       │
│  │ • Trending   │    │ • videos     │    │ • Pattern    │       │
│  │ • Channels   │    │ • snapshots  │    │ • AI Insight │       │
│  └──────────────┘    │ • categories │    └──────────────┘       │
│                      │ • reports    │           │               │
│                      └──────────────┘           │               │
│                                                 ▼               │
│                      ┌──────────────┐    ┌──────────────┐       │
│                      │   Scheduler  │    │   REST API   │       │
│                      │  (APScheduler)│    │   (FastAPI)  │       │
│                      └──────────────┘    └──────────────┘       │
│                                                 │               │
└─────────────────────────────────────────────────│───────────────┘
                                                  │
                                                  ▼
                                         ┌──────────────┐
                                         │     n8n      │
                                         │ (영상 생성)   │
                                         └──────────────┘
```

### 2.2 디렉토리 구조

```
youtube-trend-analyzer/
│
├── config/
│   ├── settings.py              # 환경 설정, API 키
│   └── categories.yaml          # 분야별 키워드/채널 정의
│
├── collectors/
│   ├── __init__.py
│   ├── youtube_api.py           # YouTube Data API 래퍼
│   ├── trending_collector.py    # 인기 급상승 영상 수집
│   └── channel_tracker.py       # 경쟁 채널 추적
│
├── analyzers/
│   ├── __init__.py
│   ├── viral_score.py           # 바이럴 지표 계산
│   ├── pattern_detector.py      # 제목/콘텐츠 패턴 분석
│   └── ai_analyzer.py           # Claude API 연동 분석
│
├── database/
│   ├── __init__.py
│   ├── models.py                # SQLAlchemy 모델
│   ├── repository.py            # CRUD 작업
│   └── migrations/              # Alembic 마이그레이션
│
├── api/
│   ├── __init__.py
│   ├── main.py                  # FastAPI 앱
│   ├── routes/
│   │   ├── trends.py            # 트렌드 엔드포인트
│   │   ├── ideas.py             # 아이디어 엔드포인트
│   │   └── webhooks.py          # n8n 웹훅
│   └── schemas.py               # Pydantic 스키마
│
├── services/
│   ├── __init__.py
│   ├── trend_service.py         # 비즈니스 로직
│   └── notification_service.py  # 알림 서비스
│
├── scheduler/
│   ├── __init__.py
│   └── jobs.py                  # 스케줄 작업 정의
│
├── tests/
│   ├── __init__.py
│   ├── test_collectors.py
│   ├── test_analyzers.py
│   └── test_api.py
│
├── scripts/
│   ├── init_db.py               # DB 초기화
│   └── seed_categories.py       # 카테고리 시드 데이터
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── main.py                      # 엔트리포인트
```

---

## 3. 데이터베이스 설계

### 3.1 ERD (Entity Relationship Diagram)

```
┌─────────────────┐       ┌─────────────────┐
│   categories    │       │    channels     │
├─────────────────┤       ├─────────────────┤
│ id (PK)         │       │ id (PK)         │
│ name            │       │ channel_id      │
│ keywords[]      │       │ name            │
│ target_channels[]       │ subscriber_count│
│ is_active       │       │ category_id (FK)│
│ created_at      │       │ last_checked_at │
└────────┬────────┘       └────────┬────────┘
         │                         │
         │    ┌─────────────────┐  │
         └───▶│     videos      │◀─┘
              ├─────────────────┤
              │ id (PK)         │
              │ video_id        │
              │ category_id (FK)│
              │ channel_id (FK) │
              │ title           │
              │ description     │
              │ tags[]          │
              │ duration        │
              │ view_count      │
              │ like_count      │
              │ comment_count   │
              │ published_at    │
              │ collected_at    │
              │ viral_score     │
              └────────┬────────┘
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
┌─────────────────┐       ┌─────────────────┐
│ video_snapshots │       │  trend_reports  │
├─────────────────┤       ├─────────────────┤
│ id (PK)         │       │ id (PK)         │
│ video_id (FK)   │       │ category_id (FK)│
│ view_count      │       │ report_date     │
│ like_count      │       │ top_videos[]    │
│ comment_count   │       │ patterns (JSON) │
│ snapshot_at     │       │ ai_insights     │
└─────────────────┘       │ content_ideas[] │
                          │ created_at      │
                          └─────────────────┘
```

### 3.2 테이블 상세 정의

#### categories (카테고리/분야)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | SERIAL (PK) | 고유 식별자 |
| name | VARCHAR(100) | 카테고리명 (예: "자기계발", "재테크") |
| keywords | TEXT[] | 검색 키워드 배열 |
| target_channels | TEXT[] | 모니터링 대상 채널 ID 배열 |
| is_active | BOOLEAN | 활성화 여부 |
| created_at | TIMESTAMP | 생성일시 |
| updated_at | TIMESTAMP | 수정일시 |

#### videos (수집된 영상)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | SERIAL (PK) | 고유 식별자 |
| video_id | VARCHAR(20) | YouTube 영상 ID (UNIQUE) |
| category_id | INTEGER (FK) | 카테고리 참조 |
| channel_id | VARCHAR(30) | YouTube 채널 ID |
| title | VARCHAR(500) | 영상 제목 |
| description | TEXT | 영상 설명 |
| tags | TEXT[] | 태그 배열 |
| duration | INTEGER | 영상 길이 (초) |
| view_count | BIGINT | 조회수 |
| like_count | INTEGER | 좋아요 수 |
| comment_count | INTEGER | 댓글 수 |
| published_at | TIMESTAMP | 업로드 일시 |
| collected_at | TIMESTAMP | 수집 일시 |
| viral_score | DECIMAL(10,4) | 바이럴 점수 |

#### video_snapshots (시계열 스냅샷)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | SERIAL (PK) | 고유 식별자 |
| video_id | INTEGER (FK) | 영상 참조 |
| view_count | BIGINT | 스냅샷 시점 조회수 |
| like_count | INTEGER | 스냅샷 시점 좋아요 |
| comment_count | INTEGER | 스냅샷 시점 댓글 |
| viral_score | DECIMAL(10,4) | 스냅샷 시점 바이럴 점수 |
| snapshot_at | TIMESTAMP | 스냅샷 시각 |

#### trend_reports (분석 리포트)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | SERIAL (PK) | 고유 식별자 |
| category_id | INTEGER (FK) | 카테고리 참조 |
| report_date | DATE | 리포트 날짜 |
| top_videos | JSONB | 상위 영상 목록 |
| patterns | JSONB | 분석된 패턴 |
| ai_insights | TEXT | AI 분석 인사이트 |
| content_ideas | JSONB | 생성된 콘텐츠 아이디어 |
| created_at | TIMESTAMP | 생성일시 |

---

## 4. 핵심 기능 명세

### 4.1 데이터 수집 (Collectors)

#### 4.1.1 YouTube API 수집기

**기능**: YouTube Data API v3를 통한 영상 정보 수집

**수집 방식**:
- 키워드 기반 검색 (`search.list`)
- 인기 급상승 영상 (`videos.list` with chart=mostPopular)
- 특정 채널 최신 영상 (`search.list` with channelId)

**API 할당량 관리**:
- 일일 할당량: 10,000 units
- search.list: 100 units/요청
- videos.list: 1 unit/요청
- 예상 일일 호출: 약 80-100회 검색 + 500-1000회 상세 조회

**수집 주기**:
| 수집 유형 | 주기 | 우선순위 |
|----------|------|---------|
| 인기 급상승 | 매 1시간 | 높음 |
| 키워드 검색 | 매 6시간 | 중간 |
| 채널 신규 영상 | 매 3시간 | 중간 |
| 기존 영상 업데이트 | 매 12시간 | 낮음 |

#### 4.1.2 필터링 조건

Shorts 영상만 수집하기 위한 필터:
- 영상 길이: 60초 이하
- 세로 영상 (aspect ratio 확인 불가시 제목에 #shorts 포함)
- 최근 7일 이내 업로드

### 4.2 분석 엔진 (Analyzers)

#### 4.2.1 바이럴 점수 계산

**공식**:
```
viral_score = (views_per_hour × 0.40) 
            + (subscriber_ratio × 100 × 0.35) 
            + (engagement_rate × 1000 × 0.25)

where:
  views_per_hour = view_count / hours_since_upload
  subscriber_ratio = view_count / channel_subscribers
  engagement_rate = (likes + comments) / view_count
```

**점수 등급**:
| 등급 | 점수 범위 | 의미 |
|------|----------|------|
| S | 90 이상 | 슈퍼 바이럴 |
| A | 70-89 | 높은 바이럴 가능성 |
| B | 50-69 | 양호한 성과 |
| C | 30-49 | 평균 |
| D | 30 미만 | 저조 |

#### 4.2.2 패턴 분석

**분석 항목**:
- 제목 패턴: 질문형, 숫자 활용, 이모지, 키워드 빈도
- 업로드 타이밍: 요일별, 시간대별 성과
- 영상 길이 분포: 최적 길이 대역 식별
- 훅 유형: 첫 문장 시작 방식 분류

**출력 형식**:
```json
{
  "title_patterns": {
    "question_rate": 0.35,
    "number_usage": 0.42,
    "emoji_usage": 0.28,
    "top_keywords": ["방법", "비밀", "진짜", "실제"]
  },
  "optimal_timing": {
    "best_days": ["화", "목"],
    "best_hours": [18, 19, 20, 21]
  },
  "duration_analysis": {
    "optimal_range": [30, 45],
    "avg_top_performers": 38
  }
}
```

#### 4.2.3 AI 분석 (Claude API)

**분석 프롬프트 템플릿**:
```
[{category}] 분야 최근 인기 YouTube Shorts 영상 분석

## 영상 데이터
{video_list}

## 분석 요청
1. 공통 제목 패턴 및 훅 분석
2. 현재 트렌드 주제/소재 파악
3. 예상되는 다음 트렌드 예측
4. 벤치마킹 가능한 콘텐츠 아이디어 5개 생성
   - 각 아이디어에 대해 제목 예시, 핵심 훅, 예상 스크립트 개요 포함

JSON 형식으로 응답해주세요.
```

**생성 아이디어 형식**:
```json
{
  "ideas": [
    {
      "title": "제안 제목",
      "hook": "첫 3초 훅 문구",
      "outline": "스크립트 개요",
      "reference_videos": ["video_id1", "video_id2"],
      "estimated_potential": "A"
    }
  ]
}
```

### 4.3 API 엔드포인트

#### 4.3.1 엔드포인트 목록

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/categories` | 카테고리 목록 조회 |
| GET | `/api/v1/trends/{category_id}` | 카테고리별 트렌드 영상 |
| GET | `/api/v1/trends/{category_id}/top` | 상위 N개 영상 |
| GET | `/api/v1/videos/{video_id}` | 영상 상세 정보 |
| GET | `/api/v1/videos/{video_id}/history` | 영상 성장 히스토리 |
| GET | `/api/v1/ideas/{category_id}` | AI 생성 아이디어 |
| GET | `/api/v1/reports/{category_id}/latest` | 최신 분석 리포트 |
| POST | `/api/v1/webhooks/trigger` | 수동 웹훅 트리거 |
| GET | `/api/v1/health` | 헬스체크 |

#### 4.3.2 응답 예시

**GET /api/v1/trends/{category_id}/top**
```json
{
  "category": "자기계발",
  "generated_at": "2025-01-11T09:00:00Z",
  "videos": [
    {
      "video_id": "abc123",
      "title": "성공하는 사람들의 아침 루틴 3가지",
      "channel_name": "성공채널",
      "view_count": 1250000,
      "viral_score": 87.5,
      "viral_grade": "A",
      "hours_since_upload": 18,
      "views_per_hour": 69444,
      "engagement_rate": 0.058,
      "url": "https://youtube.com/shorts/abc123"
    }
  ],
  "total_count": 10
}
```

**GET /api/v1/ideas/{category_id}**
```json
{
  "category": "자기계발",
  "generated_at": "2025-01-11T06:00:00Z",
  "ideas": [
    {
      "id": 1,
      "title": "부자들이 절대 안 하는 습관 TOP 3",
      "hook": "이 습관 하나 때문에 평생 가난합니다",
      "script_outline": "1. 충동구매 → 2. 늦잠 → 3. 불평",
      "reference_videos": ["abc123", "def456"],
      "estimated_potential": "A",
      "patterns_used": ["숫자 활용", "부정형 훅", "리스트형"]
    }
  ]
}
```

### 4.4 n8n 연동

#### 4.4.1 웹훅 트리거 조건

| 조건 | 설명 | 웹훅 페이로드 |
|------|------|--------------|
| 신규 바이럴 감지 | viral_score >= 80 영상 발견 | 영상 정보 + 분석 결과 |
| 일일 리포트 | 매일 오전 9시 | 카테고리별 요약 |
| 아이디어 생성 완료 | AI 분석 완료 시 | 아이디어 목록 |

#### 4.4.2 웹훅 페이로드 형식

```json
{
  "event_type": "new_viral_detected",
  "timestamp": "2025-01-11T09:30:00Z",
  "data": {
    "category_id": 1,
    "category_name": "자기계발",
    "video": {
      "video_id": "abc123",
      "title": "...",
      "viral_score": 85.2,
      "url": "..."
    },
    "suggested_action": "benchmark_and_create",
    "content_idea": {
      "title": "벤치마킹 제안 제목",
      "hook": "...",
      "outline": "..."
    }
  }
}
```

---

## 5. 기술 스택

### 5.1 백엔드

| 구성요소 | 기술 | 버전 | 선정 이유 |
|----------|------|------|----------|
| 언어 | Python | 3.11+ | 데이터 처리, AI 연동 최적 |
| 웹 프레임워크 | FastAPI | 0.100+ | 비동기, 자동 문서화 |
| ORM | SQLAlchemy | 2.0+ | 타입 안전, 마이그레이션 |
| 스케줄러 | APScheduler | 3.10+ | 유연한 스케줄링 |
| AI | Anthropic Claude | API | 패턴 분석 품질 |
| HTTP 클라이언트 | httpx | 0.24+ | 비동기 지원 |

### 5.2 데이터베이스

| 구성요소 | 기술 | 선정 이유 |
|----------|------|----------|
| 메인 DB | PostgreSQL 15 | JSONB, 배열 지원 |
| 캐시 | Redis | API 응답 캐싱 |
| 마이그레이션 | Alembic | SQLAlchemy 연동 |

### 5.3 인프라

| 구성요소 | 기술 | 선정 이유 |
|----------|------|----------|
| 컨테이너 | Docker | 환경 일관성 |
| 오케스트레이션 | Docker Compose | 로컬/스테이징 |
| 서버 | Ubuntu 22.04 | 안정성 |

### 5.4 외부 서비스

| 서비스 | 용도 | 비용 |
|--------|------|------|
| YouTube Data API v3 | 영상 데이터 수집 | 무료 (할당량 내) |
| Claude API | AI 분석 | 사용량 기반 |
| n8n (Self-hosted) | 워크플로우 자동화 | 무료 |

---

## 6. 개발 일정

### 6.1 마일스톤

| 단계 | 기간 | 산출물 |
|------|------|--------|
| Phase 1: 기반 구축 | 1주 | DB 설계, 프로젝트 구조, YouTube API 연동 |
| Phase 2: 수집 시스템 | 1주 | Collector 모듈, 스케줄러 |
| Phase 3: 분석 엔진 | 1주 | 바이럴 점수, 패턴 분석, AI 연동 |
| Phase 4: API 개발 | 1주 | FastAPI 엔드포인트, n8n 웹훅 |
| Phase 5: 테스트 및 배포 | 1주 | 테스트, Docker화, 배포 |

### 6.2 상세 태스크

#### Phase 1: 기반 구축 (Week 1)
- [ ] 프로젝트 초기 설정 (Poetry, 린터, 포매터)
- [ ] PostgreSQL + Redis Docker 설정
- [ ] SQLAlchemy 모델 정의
- [ ] Alembic 마이그레이션 설정
- [ ] YouTube API 키 발급 및 연동 테스트
- [ ] 설정 파일 구조 (settings.py, categories.yaml)

#### Phase 2: 수집 시스템 (Week 2)
- [ ] YouTube API 래퍼 클래스 구현
- [ ] 인기 급상승 수집기 구현
- [ ] 키워드 검색 수집기 구현
- [ ] 채널 추적 수집기 구현
- [ ] APScheduler 설정 및 작업 등록
- [ ] 할당량 모니터링 로직

#### Phase 3: 분석 엔진 (Week 3)
- [ ] 바이럴 점수 계산 로직 구현
- [ ] 시계열 스냅샷 저장 로직
- [ ] 패턴 분석 알고리즘 구현
- [ ] Claude API 연동
- [ ] AI 프롬프트 최적화
- [ ] 리포트 생성 로직

#### Phase 4: API 개발 (Week 4)
- [ ] FastAPI 앱 구조 설정
- [ ] Pydantic 스키마 정의
- [ ] 각 엔드포인트 구현
- [ ] n8n 웹훅 연동
- [ ] API 문서화 (Swagger)
- [ ] 응답 캐싱 (Redis)

#### Phase 5: 테스트 및 배포 (Week 5)
- [ ] 단위 테스트 작성
- [ ] 통합 테스트 작성
- [ ] Dockerfile 작성
- [ ] docker-compose.yml 완성
- [ ] 배포 스크립트 작성
- [ ] 모니터링 설정

---

## 7. 카테고리 설정 예시

### 7.1 categories.yaml 형식

```yaml
categories:
  - name: "자기계발"
    keywords:
      - "자기계발 shorts"
      - "성공 습관"
      - "동기부여"
      - "마인드셋"
    target_channels:
      - "UC..."  # 채널 ID
      - "UC..."
    is_active: true

  - name: "재테크"
    keywords:
      - "주식 shorts"
      - "투자 방법"
      - "부동산 팁"
      - "재테크 비법"
    target_channels:
      - "UC..."
    is_active: true

  - name: "IT/테크"
    keywords:
      - "IT 뉴스"
      - "테크 리뷰"
      - "AI 소식"
      - "프로그래밍 팁"
    target_channels:
      - "UC..."
    is_active: true

  - name: "건강/운동"
    keywords:
      - "홈트 shorts"
      - "다이어트 팁"
      - "건강 상식"
      - "운동 루틴"
    target_channels:
      - "UC..."
    is_active: true

  - name: "유머/밈"
    keywords:
      - "웃긴 영상"
      - "밈 shorts"
      - "유머 모음"
    target_channels:
      - "UC..."
    is_active: true
```

---

## 8. 환경 설정

### 8.1 환경 변수 (.env)

```bash
# Application
APP_NAME=youtube-trend-analyzer
APP_ENV=development
DEBUG=true
LOG_LEVEL=INFO

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/youtube_trends
REDIS_URL=redis://localhost:6379/0

# YouTube API
YOUTUBE_API_KEY=your_youtube_api_key_here

# Claude API
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# n8n Integration
N8N_WEBHOOK_URL=http://your-n8n-instance/webhook/youtube-trends
N8N_API_KEY=your_n8n_api_key

# Scheduler
SCHEDULER_TIMEZONE=Asia/Seoul

# API
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
```

---

## 9. 모니터링 및 알림

### 9.1 모니터링 지표

| 지표 | 임계값 | 알림 채널 |
|------|--------|----------|
| API 응답 시간 | > 2초 | Slack |
| DB 연결 실패 | 발생 시 | Slack |
| YouTube API 할당량 | > 80% 사용 | Slack |
| 스케줄 작업 실패 | 발생 시 | Slack |
| 수집 영상 수 | < 일일 평균 50% | Email |

### 9.2 로깅

```python
# 로그 형식
{
    "timestamp": "2025-01-11T09:00:00Z",
    "level": "INFO",
    "service": "collector",
    "message": "Collected 150 videos for category: 자기계발",
    "extra": {
        "category_id": 1,
        "video_count": 150,
        "api_units_used": 250
    }
}
```

---

## 10. 확장 계획

### 10.1 Phase 2 확장 (추후)

- TikTok 트렌드 수집 연동
- Instagram Reels 연동
- 썸네일 이미지 분석 (Computer Vision)
- 음원/BGM 트렌드 분석
- 실시간 대시보드 UI

### 10.2 성능 최적화

- 분산 수집 (Celery + Redis Queue)
- 데이터 파티셔닝 (월별)
- Read Replica 구성
- CDN 캐싱

---

## 11. 부록

### 11.1 YouTube API 참고

- [YouTube Data API 문서](https://developers.google.com/youtube/v3)
- [할당량 계산기](https://developers.google.com/youtube/v3/determine_quota_cost)

### 11.2 관련 문서

- n8n 영상 생성 워크플로우 문서 (별도)
- API 상세 명세서 (Swagger 자동 생성)

---

**문서 끝**
