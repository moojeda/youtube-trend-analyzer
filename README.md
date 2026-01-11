# YouTube Shorts Trend Analyzer

YouTube Shorts 트렌드를 자동으로 분석하고, AI 기반 콘텐츠 아이디어를 생성하는 시스템입니다.

## Features

- **다중 카테고리 모니터링**: 자기계발, 재테크, IT/테크 등 10개 이상 카테고리 동시 추적
- **바이럴 조기 감지**: 업로드 24시간 이내 바이럴 가능성 높은 영상 감지
- **패턴 분석**: 제목, 업로드 타이밍, 영상 길이 등 성공 패턴 분석
- **AI 콘텐츠 아이디어**: Claude API를 활용한 벤치마킹 아이디어 자동 생성
- **n8n 연동**: 웹훅을 통한 영상 생성 파이프라인 자동화

## Requirements

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- YouTube Data API Key
- Anthropic API Key

## Quick Start

### 1. Clone & Install

```bash
git clone <repository-url>
cd youtube-trend-analyzer

# Poetry 사용 (권장)
poetry install

# 또는 pip 사용
pip install -r requirements.txt
```

### 2. Environment Setup

```bash
cp .env.example .env
```

`.env` 파일을 열고 필수 값을 설정하세요:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/youtube_trends
REDIS_URL=redis://localhost:6379/0

# API Keys
YOUTUBE_API_KEY=your_youtube_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Optional: n8n Webhook
N8N_WEBHOOK_URL=http://your-n8n/webhook/youtube-trends
```

### 3. Start Database

```bash
docker-compose up -d postgres redis
```

### 4. Initialize Database

```bash
python scripts/init_db.py
python scripts/seed_categories.py
```

### 5. Run Application

```bash
python main.py
```

서버가 시작되면 http://localhost:8000 에서 접속할 수 있습니다.

## API Documentation

서버 실행 후 Swagger UI에서 전체 API 문서를 확인할 수 있습니다:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Main Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/categories` | 카테고리 목록 조회 |
| GET | `/api/v1/trends/{category_id}` | 카테고리별 트렌드 영상 |
| GET | `/api/v1/trends/{category_id}/top` | 상위 N개 트렌드 영상 |
| GET | `/api/v1/videos/{video_id}` | 영상 상세 정보 |
| GET | `/api/v1/videos/{video_id}/history` | 영상 성장 히스토리 |
| GET | `/api/v1/ideas/{category_id}` | AI 생성 콘텐츠 아이디어 |
| POST | `/api/v1/ideas/{category_id}/generate` | 새 아이디어 생성 |
| GET | `/api/v1/reports/{category_id}/latest` | 최신 분석 리포트 |

## Viral Score System

바이럴 점수는 다음 공식으로 계산됩니다:

```
viral_score = (views_per_hour × 0.40)
            + (subscriber_ratio × 100 × 0.35)
            + (engagement_rate × 1000 × 0.25)
```

### Grade System

| Grade | Score Range | Description |
|-------|-------------|-------------|
| S | 90+ | 슈퍼 바이럴 |
| A | 70-89 | 높은 바이럴 가능성 |
| B | 50-69 | 양호한 성과 |
| C | 30-49 | 평균 |
| D | < 30 | 저조 |

## Scheduled Jobs

| Job | Schedule | Description |
|-----|----------|-------------|
| Trending Collection | 매 1시간 | 인기 급상승 영상 수집 |
| Keyword Search | 매 6시간 | 키워드 기반 검색 |
| Channel Tracking | 매 3시간 | 모니터링 채널 추적 |
| Metrics Update | 매 12시간 | 기존 영상 메트릭 업데이트 |
| Daily Report | 매일 09:00 | AI 분석 리포트 생성 |

## Docker Deployment

### Development

```bash
docker-compose up -d
```

### Production

```bash
docker-compose -f docker-compose.yml up -d --build
```

## Project Structure

```
youtube-trend-analyzer/
├── config/
│   ├── settings.py          # 환경 설정
│   └── categories.yaml      # 카테고리 정의
├── collectors/
│   ├── youtube_api.py       # YouTube API 래퍼
│   ├── trending_collector.py
│   └── channel_tracker.py
├── analyzers/
│   ├── viral_score.py       # 바이럴 점수 계산
│   ├── pattern_detector.py  # 패턴 분석
│   └── ai_analyzer.py       # Claude AI 분석
├── database/
│   ├── models.py            # SQLAlchemy 모델
│   ├── repository.py        # CRUD 작업
│   └── migrations/          # Alembic 마이그레이션
├── api/
│   ├── main.py              # FastAPI 앱
│   ├── schemas.py           # Pydantic 스키마
│   └── routes/              # API 엔드포인트
├── services/
│   ├── trend_service.py     # 비즈니스 로직
│   └── notification_service.py
├── scheduler/
│   └── jobs.py              # 스케줄 작업
├── tests/
├── scripts/
├── docker-compose.yml
├── Dockerfile
└── main.py
```

## Development

### Run Tests

```bash
pytest
pytest --cov=. --cov-report=html
```

### Code Formatting

```bash
black .
ruff check --fix .
```

### Database Migration

```bash
# 새 마이그레이션 생성
alembic revision --autogenerate -m "Add new table"

# 마이그레이션 적용
alembic upgrade head

# 롤백
alembic downgrade -1
```

## License

MIT License
