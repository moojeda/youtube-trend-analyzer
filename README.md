# YouTube Shorts Trend Analyzer

YouTube Shorts 트렌드를 자동으로 분석하고, AI 기반 콘텐츠 아이디어를 생성하는 풀스택 웹 애플리케이션입니다.

## Features

- **다중 카테고리 모니터링**: 자기계발, 재테크, IT/테크 등 10개 이상 카테고리 동시 추적
- **Discovery Filters**: 카테고리별 구독자 수, 조회수, 참여율 등 세밀한 필터링
- **바이럴 조기 감지**: 업로드 24시간 이내 바이럴 가능성 높은 영상 감지
- **자동 스코어 계산**: 영상 수집 시 viral_score, exposure_score 자동 계산
- **구독자 대비 조회수 분석**: 소규모 채널의 바이럴 영상 발굴
- **패턴 분석**: 제목, 업로드 타이밍, 영상 길이 등 성공 패턴 분석
- **AI 콘텐츠 아이디어**: Claude API를 활용한 벤치마킹 아이디어 자동 생성
- **니치 탐색**: AI가 영상을 [형식, 주제, 타겟]으로 분류하여 블루오션 니치 발견
- **대시보드 UI**: React 기반 실시간 분석 대시보드
- **영상 일괄 관리**: 조건별 영상 삭제 및 필터링
- **n8n 연동**: 웹훅을 통한 영상 생성 파이프라인 자동화

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 19, TypeScript, Vite 7, TailwindCSS 4 |
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy 2.0 |
| **Database** | SQLite (개발) / PostgreSQL 15+ (프로덕션) |
| **AI** | Anthropic Claude API |
| **External API** | YouTube Data API v3 |
| **Scheduler** | APScheduler |

## Quick Start

### 1. Clone & Install

```bash
git clone <repository-url>
cd youtube-trend-analyzer

# Backend 의존성 설치
poetry install
# 또는
pip install -r requirements.txt

# Frontend 의존성 설치
cd frontend
npm install
cd ..
```

### 2. Environment Setup

```bash
cp .env.example .env
```

`.env` 파일 설정:

```env
# API Keys (필수)
YOUTUBE_API_KEY=your_youtube_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Database (선택 - 미설정 시 SQLite 사용)
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/youtube_trends
REDIS_URL=redis://localhost:6379/0

# n8n Webhook (선택)
N8N_WEBHOOK_URL=http://your-n8n/webhook/youtube-trends
```

### 3. Initialize Database

```bash
python scripts/init_db.py
python scripts/seed_categories.py
```

### 4. Run Application

**터미널 1 - Backend:**
```bash
python main.py
```

**터미널 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### 5. Access

| Service | URL |
|---------|-----|
| **Frontend UI** | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

## Screenshots

### Dashboard
- 전체 통계 요약
- 바이럴 등급 분포 (S/A/B/C/D)
- 카테고리별 현황
- Top 바이럴 영상 (카테고리 필터 버튼)

### Videos
- 수집된 영상 목록
- 카테고리 버튼 필터 (영상 개수 표시)
- 필터링 (등급, 점수 범위)
- 정렬 (조회수, 좋아요, 바이럴 점수, 구독자 비율)

### Categories
- 카테고리 관리
- 키워드 설정
- 수동 수집 트리거

### Ideas
- AI 생성 콘텐츠 아이디어
- 카테고리별 아이디어 조회
- 새 아이디어 생성

### Niches (니치 탐색)
- 영상을 [형식 × 주제 × 타겟]으로 AI 분류
- 니치 트리 시각화
- 소형채널 성공률 기반 블루오션 점수
- 경쟁 강도 낮은 니치 추천

## Project Structure

```
youtube-trend-analyzer/
├── config/              # 환경 설정
├── collectors/          # YouTube 데이터 수집
├── analyzers/           # 바이럴 점수, 패턴 분석
├── database/            # SQLAlchemy 모델, Repository
├── api/                 # FastAPI 백엔드
│   └── routes/          # API 엔드포인트
├── services/            # 비즈니스 로직
├── scheduler/           # 백그라운드 작업
├── frontend/            # React 프론트엔드
│   └── src/
│       ├── components/  # UI 컴포넌트
│       ├── pages/       # 페이지
│       ├── lib/         # API 클라이언트
│       └── types/       # TypeScript 타입
├── tests/               # 테스트
├── scripts/             # 유틸리티 스크립트 (calculate_scores.py 등)
├── main.py              # 백엔드 엔트리포인트
└── youtube_trends.db    # SQLite 데이터베이스
```

## API Endpoints

### Categories
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/categories` | 카테고리 목록 |
| GET | `/api/v1/categories/{id}` | 카테고리 상세 |

### Videos
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/videos` | 영상 목록 (필터링, 구독자 수/비율 정렬) |
| GET | `/api/v1/videos/{video_id}` | 영상 상세 |
| GET | `/api/v1/videos/{video_id}/history` | 메트릭 히스토리 |
| GET | `/api/v1/stats` | 대시보드 통계 |
| DELETE | `/api/v1/videos/by-ids` | ID 목록으로 영상 삭제 |
| DELETE | `/api/v1/videos/by-condition` | 조건별 영상 삭제 |

### Trends
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/trends/{category_id}` | 카테고리별 트렌드 |
| GET | `/api/v1/trends/{category_id}/top` | 상위 N개 트렌드 |

### Ideas
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/ideas/{category_id}` | AI 아이디어 목록 |
| POST | `/api/v1/ideas/{category_id}/generate` | 새 아이디어 생성 |

### Webhooks
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/webhooks/collect` | 수동 수집 트리거 |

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
| max_duration_seconds | int | 최대 영상 길이 (초) |

소규모 채널 (10만 이하)에서 바이럴 영상을 찾거나, 특정 조건에 맞는 영상만 수집할 때 유용합니다.

## Viral Score System

바이럴 점수 계산 공식:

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

## Development

### Run Tests

```bash
pytest
pytest --cov=. --cov-report=html
```

### Code Formatting

```bash
# Backend
black .
ruff check --fix .

# Frontend
cd frontend
npm run lint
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

### Frontend Build

```bash
cd frontend
npm run build      # 프로덕션 빌드
npm run preview    # 빌드 미리보기
```

## Docker Deployment

### Development

```bash
docker-compose up -d
```

### Production

```bash
docker-compose -f docker-compose.yml up -d --build
```

## Configuration

### Vite Proxy 설정

`frontend/vite.config.ts`에서 백엔드 프록시 설정:

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',  // 백엔드 포트
      changeOrigin: true,
    },
  },
},
```

### 환경별 설정

| 환경 | Database | API Port | Frontend Port |
|------|----------|----------|---------------|
| Development | SQLite | 8000 | 5173 |
| Production | PostgreSQL | 8000 | 80/443 |

## Troubleshooting

### API 연결 오류
- `vite.config.ts`의 프록시 포트가 백엔드 포트와 일치하는지 확인
- 백엔드 서버가 실행 중인지 확인

### 데이터베이스 오류
- `youtube_trends.db` 파일이 존재하는지 확인
- `python scripts/init_db.py` 재실행

### YouTube API 할당량 초과
- `.env`의 `YOUTUBE_API_KEY` 확인
- YouTube API Console에서 할당량 확인

## License

MIT License
