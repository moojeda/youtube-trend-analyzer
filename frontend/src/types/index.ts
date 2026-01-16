export interface DiscoveryFilters {
  min_subscribers?: number | null
  max_subscribers?: number | null
  min_views?: number | null
  max_views?: number | null
  min_likes?: number | null
  min_engagement_rate?: number | null
  max_days_old?: number | null
  max_duration_seconds?: number | null
}

export interface Category {
  id: number
  name: string
  keywords: string[]
  target_channels: string[]
  is_active: boolean
  region_code: string
  discovery_filters?: DiscoveryFilters | null
  created_at: string
  updated_at: string
}

export interface Video {
  id: number
  video_id: string
  title: string
  channel_id: string
  channel_title: string
  description: string
  thumbnail_url: string
  published_at: string
  duration_seconds: number
  view_count: number
  like_count: number
  comment_count: number
  subscriber_count: number | null
  viral_score: number | null
  viral_grade: string | null
  exposure_score: number | null
  exposure_grade: string | null
  engagement_rate: number | null
  views_per_hour: number | null
  category_id: number | null
  collected_at: string
  created_at: string
  updated_at: string
}

// 필터 파라미터 타입
export interface VideoFilterParams {
  category_id?: number
  min_score?: number
  grade?: string
  min_exposure?: number
  exposure_grade?: string
  min_subscribers?: number
  max_subscribers?: number
  min_views?: number
  max_views?: number
  days?: number
  published_after?: string
  published_before?: string
  sort_by?: string
  sort_order?: "asc" | "desc"
  page?: number
  size?: number
}

export interface TrendSummary {
  category_id: number
  category_name: string
  total_videos: number
  avg_viral_score: number
  top_grade_count: {
    S: number
    A: number
    B: number
    C: number
    D: number
  }
  trending_keywords: string[]
}

export interface ContentIdea {
  id: number
  category_id: number
  title: string
  hook: string
  main_points: string[]
  cta: string
  estimated_duration: number
  target_emotion: string
  viral_elements: string[]
  reference_videos: string[]
  created_at: string
}

export interface DailyReport {
  id: number
  category_id: number
  report_date: string
  total_videos_analyzed: number
  avg_viral_score: number
  top_videos: Video[]
  trending_topics: string[]
  recommendations: string[]
  created_at: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}
