# YouTube Trend Analyzer - Claude Code Instructions

## Project Overview

YouTube Shorts 트렌드 분석 시스템으로, 인기 영상 패턴을 자동 분석하고 AI 기반 콘텐츠 아이디어를 생성합니다.

## Tech Stack

### Backend
- **Runtime**: Python 3.11+
- **Framework**: FastAPI, SQLAlchemy 2.0
- **Database**: SQLite (개발), PostgreSQL (프로덕션)
- **Scheduler**: APScheduler
- **AI**: Anthropic Claude API
- **External API**: YouTube Data API v3
- **Logging**: structlog

### Frontend
- **Framework**: React 19 + TypeScript
- **Build Tool**: Vite 7
- **Styling**: TailwindCSS 4
- **State Management**: TanStack Query (React Query)
- **Routing**: React Router DOM 7
- **HTTP Client**: Axios
- **Icons**: Lucide React

## Project Structure

```
youtube-trend-analyzer/
├── config/              # 환경 설정, 카테고리 정의
│   ├── settings.py      # Pydantic 환경 설정
│   └── categories.yaml  # 카테고리 정의
├── collectors/          # YouTube API 데이터 수집
│   ├── youtube_api.py   # YouTube API 래퍼
│   ├── trending_collector.py
│   └── channel_tracker.py
├── analyzers/           # 분석 엔진
│   ├── viral_score.py   # 바이럴 점수 계산
│   ├── pattern_detector.py
│   └── ai_analyzer.py   # Claude AI 분석
├── database/            # 데이터베이스
│   ├── models.py        # SQLAlchemy 모델
│   ├── connection.py    # DB 연결
│   ├── repository.py    # CRUD 작업
│   └── migrations/      # Alembic 마이그레이션
├── api/                 # FastAPI 백엔드
│   ├── main.py          # FastAPI 앱 설정
│   ├── schemas.py       # Pydantic 스키마
│   └── routes/          # API 엔드포인트
│       ├── categories.py
│       ├── trends.py
│       ├── videos.py
│       ├── ideas.py
│       └── webhooks.py
├── services/            # 비즈니스 로직
│   ├── trend_service.py
│   └── notification_service.py
├── scheduler/           # 백그라운드 작업
│   └── jobs.py
├── frontend/            # React 프론트엔드
│   ├── src/
│   │   ├── components/  # UI 컴포넌트
│   │   │   ├── ui/      # 기본 UI (Button, Card, Badge 등)
│   │   │   └── layout/  # 레이아웃 (Sidebar, Layout)
│   │   ├── pages/       # 페이지 컴포넌트
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Videos.tsx
│   │   │   ├── Categories.tsx
│   │   │   ├── Ideas.tsx
│   │   │   └── Settings.tsx
│   │   ├── lib/         # 유틸리티
│   │   │   ├── api.ts   # API 클라이언트
│   │   │   └── utils.ts
│   │   ├── types/       # TypeScript 타입
│   │   ├── App.tsx      # 라우팅 설정
│   │   └── main.tsx     # 엔트리포인트
│   ├── vite.config.ts   # Vite 설정 (프록시 포함)
│   └── package.json
├── tests/               # 테스트
├── scripts/             # 유틸리티 스크립트
│   ├── init_db.py
│   ├── seed_categories.py
│   ├── collect_now.py
│   ├── add_discovery_filters.py  # DB 마이그레이션
│   ├── calculate_scores.py       # 기존 영상 스코어 일괄 계산
│   └── add_niche_fields.py       # 니치 필드 마이그레이션
├── main.py              # 백엔드 엔트리포인트
└── youtube_trends.db    # SQLite 데이터베이스
```

## Quick Start (개발 환경)

### 1. 백엔드 실행
```bash
# 의존성 설치
poetry install

# 서버 실행 (포트 8000)
python main.py
```

### 2. 프론트엔드 실행
```bash
cd frontend
npm install
npm run dev   # 포트 5173
```

### 3. 접속 URL
| 서비스 | URL |
|--------|-----|
| **프론트엔드 UI** | http://localhost:5173 |
| 백엔드 API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

**주의**: `frontend/vite.config.ts`에서 API 프록시가 `localhost:8001`으로 설정되어 있음.
백엔드 포트와 맞추려면 변경 필요.

## Database Models

### Category
- 트렌드 분석 카테고리 (자기계발, 재테크 등)
- keywords, target_channels 포함
- discovery_filters: 영상 발견 필터 설정 (구독자 수, 조회수, 참여율 등)

### Channel
- 추적 중인 YouTube 채널
- subscriber_count 저장

### Video
- 수집된 YouTube Shorts 영상
- viral_score, viral_grade 자동 계산 (수집 시점에 계산)
- exposure_score: 구독자 대비 노출 점수
- **niche_format, niche_topic, niche_target**: AI 분류 태그
- 관계: Category, Channel, VideoSnapshot

### VideoSnapshot
- 영상 메트릭의 시계열 데이터
- view_count, like_count 변화 추적

### TrendReport
- 일일 트렌드 분석 리포트
- AI 인사이트, 콘텐츠 아이디어 포함

## Discovery Filters

카테고리별로 설정 가능한 영상 발견 필터:

| Filter | Type | Description |
|--------|------|-------------|
| min_subscribers | int | 최소 구독자 수 |
| max_subscribers | int | 최대 구독자 수 |
| min_views | int | 최소 조회수 |
| max_views | int | 최대 조회수 |
| min_likes | int | 최소 좋아요 수 |
| min_engagement_rate | float | 최소 참여율 (%) |
| max_days_old | int | 업로드 후 최대 일수 |
| max_duration_seconds | int | 최대 영상 길이 (초, 기본 60) |

## Viral Score System

### 계산 공식
```
viral_score = (views_per_hour × 0.40)
            + (subscriber_ratio × 100 × 0.35)
            + (engagement_rate × 1000 × 0.25)
```

### 등급 체계
| Grade | Score | Description |
|-------|-------|-------------|
| S | 90+ | 슈퍼 바이럴 |
| A | 70-89 | 높은 바이럴 |
| B | 50-69 | 양호 |
| C | 30-49 | 평균 |
| D | <30 | 저조 |

## API Endpoints

### Categories
- `GET /api/v1/categories` - 카테고리 목록
- `GET /api/v1/categories/{id}` - 카테고리 상세

### Videos
- `GET /api/v1/videos` - 영상 목록 (필터링, 페이지네이션, 구독자 수/비율 정렬)
- `GET /api/v1/videos/{video_id}` - 영상 상세
- `GET /api/v1/videos/{video_id}/history` - 메트릭 히스토리
- `GET /api/v1/stats` - 대시보드 통계
- `DELETE /api/v1/videos/by-ids` - ID 목록으로 영상 삭제
- `DELETE /api/v1/videos/by-condition` - 조건별 영상 삭제

### Trends
- `GET /api/v1/trends/{category_id}` - 카테고리별 트렌드
- `GET /api/v1/trends/{category_id}/top` - 상위 트렌드

### Ideas
- `GET /api/v1/ideas/{category_id}` - AI 아이디어 목록
- `POST /api/v1/ideas/{category_id}/generate` - 새 아이디어 생성

### Webhooks
- `POST /api/v1/webhooks/collect` - 수동 수집 트리거

### Niches (니치 탐색)
- `GET /api/v1/niches/stats` - 니치별 통계
- `GET /api/v1/niches/tree` - 니치 트리 (형식 > 주제 > 타겟)
- `GET /api/v1/niches/status` - 태깅 현황
- `POST /api/v1/niches/tag` - AI 태깅 실행
- `GET /api/v1/niches/blue-ocean` - 블루오션 니치 추천

## Frontend Pages

| 페이지 | 경로 | 설명 |
|--------|------|------|
| Dashboard | `/` | 통계, 등급 분포, Top 영상 (카테고리 필터) |
| Videos | `/videos` | 영상 목록, 카테고리 버튼 필터, 정렬 |
| Categories | `/categories` | 카테고리 관리, 수집 트리거 |
| Ideas | `/ideas` | AI 생성 콘텐츠 아이디어 |
| **Niches** | `/niches` | **니치 탐색, 블루오션 발견, AI 태깅** |
| Settings | `/settings` | 설정 |

## Scheduler Jobs

| Job | Interval | Description |
|-----|----------|-------------|
| collect_trending | 1시간 | 인기 급상승 수집 |
| collect_keywords | 6시간 | 키워드 검색 수집 |
| track_channels | 3시간 | 채널 추적 |
| update_metrics | 12시간 | 메트릭 업데이트 |
| daily_report | 매일 9AM | 일일 리포트 생성 |

## Environment Variables

`.env` 파일 필수 항목:
```env
# Database (개발 시 SQLite 자동 사용)
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/youtube_trends

# API Keys
YOUTUBE_API_KEY=your_youtube_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Optional
REDIS_URL=redis://localhost:6379/0
N8N_WEBHOOK_URL=http://your-n8n/webhook/youtube-trends
```

## Development Commands

```bash
# Backend
python main.py                    # 서버 실행
pytest                            # 테스트
black . && ruff check --fix .     # 포맷팅

# Frontend
cd frontend
npm run dev                       # 개발 서버
npm run build                     # 빌드
npm run lint                      # 린트

# Database
alembic revision --autogenerate -m "message"
alembic upgrade head
```

## Code Conventions

### Backend
- async/await 사용 (모든 DB, API 작업)
- Repository 패턴 (database/repository.py)
- Pydantic 스키마 검증
- structlog 구조화 로깅

### Frontend
- TanStack Query로 서버 상태 관리
- `@/` path alias 사용
- shadcn/ui 스타일 컴포넌트
- TypeScript strict mode
