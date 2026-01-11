# YouTube Trend Analyzer - Claude Code Instructions

## Project Overview

YouTube Shorts 트렌드 분석 시스템으로, 인기 영상 패턴을 자동 분석하고 AI 기반 콘텐츠 아이디어를 생성합니다.

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.0
- **Database**: PostgreSQL 15, Redis
- **Scheduler**: APScheduler
- **AI**: Anthropic Claude API
- **External API**: YouTube Data API v3

## Project Structure

```
youtube-trend-analyzer/
├── config/          # 환경 설정, 카테고리 정의
├── collectors/      # YouTube API 데이터 수집
├── analyzers/       # 바이럴 점수, 패턴 분석, AI 분석
├── database/        # SQLAlchemy 모델, Repository
├── api/             # FastAPI 엔드포인트
├── services/        # 비즈니스 로직
├── scheduler/       # 백그라운드 작업
├── tests/           # 테스트
└── scripts/         # DB 초기화 스크립트
```

## Key Components

### Viral Score Formula
```
viral_score = (views_per_hour × 0.40)
            + (subscriber_ratio × 100 × 0.35)
            + (engagement_rate × 1000 × 0.25)
```

### Grade System
- S: 90+ (슈퍼 바이럴)
- A: 70-89 (높은 바이럴)
- B: 50-69 (양호)
- C: 30-49 (평균)
- D: 30 미만 (저조)

## Development Commands

```bash
# Install dependencies
poetry install

# Run development server
python main.py

# Run tests
pytest

# Format code
black .
ruff check --fix .

# Database migration
alembic revision --autogenerate -m "message"
alembic upgrade head
```

## Environment Variables

Required in `.env`:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `YOUTUBE_API_KEY`: YouTube Data API key
- `ANTHROPIC_API_KEY`: Claude API key
- `N8N_WEBHOOK_URL`: n8n webhook endpoint (optional)

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/v1/categories` | 카테고리 목록 |
| `GET /api/v1/trends/{id}` | 트렌드 영상 |
| `GET /api/v1/ideas/{id}` | AI 아이디어 |
| `POST /api/v1/ideas/{id}/generate` | 아이디어 생성 |
| `GET /api/v1/reports/{id}/latest` | 최신 리포트 |

## Scheduler Jobs

| Job | Interval | Description |
|-----|----------|-------------|
| collect_trending | 1시간 | 인기 급상승 수집 |
| collect_keywords | 6시간 | 키워드 검색 수집 |
| track_channels | 3시간 | 채널 추적 |
| update_metrics | 12시간 | 메트릭 업데이트 |
| daily_report | 매일 9AM | 일일 리포트 생성 |

## Code Style

- Use async/await for all DB and API operations
- Follow repository pattern for database access
- Use Pydantic for data validation
- Structured logging with structlog
