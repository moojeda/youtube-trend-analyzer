import axios from "axios"
import type { Category, Video, ContentIdea, PaginatedResponse, VideoFilterParams } from "@/types"

const api = axios.create({
  baseURL: "/api/v1",
  headers: {
    "Content-Type": "application/json",
  },
})

// Categories
export const getCategories = async (): Promise<Category[]> => {
  const { data } = await api.get<Category[]>("/categories")
  return data
}

export const getCategory = async (id: number): Promise<Category> => {
  const { data } = await api.get<Category>(`/categories/${id}`)
  return data
}

export const updateCategory = async (id: number, updates: Partial<Category>): Promise<Category> => {
  const { data } = await api.patch<Category>(`/categories/${id}`, updates)
  return data
}

// Stats
export interface DashboardStats {
  total_videos: number
  avg_viral_score: number
  grade_distribution: Record<string, number>
  category_stats: { category_id: number; count: number }[]
}

export const getStats = async (): Promise<DashboardStats> => {
  const { data } = await api.get<DashboardStats>("/stats")
  return data
}

// Videos / Trends
export const getVideos = async (params: VideoFilterParams): Promise<PaginatedResponse<Video>> => {
  const { data } = await api.get<PaginatedResponse<Video>>("/videos", { params })
  return data
}

export const getTrendingVideos = async (categoryId: number): Promise<Video[]> => {
  const { data } = await api.get<Video[]>(`/trends/${categoryId}`)
  return data
}

export const getVideo = async (videoId: string): Promise<Video> => {
  const { data } = await api.get<Video>(`/videos/${videoId}`)
  return data
}

// Ideas
export const getIdeas = async (categoryId: number): Promise<ContentIdea[]> => {
  const { data } = await api.get<ContentIdea[]>(`/ideas/${categoryId}`)
  return data
}

export const generateIdea = async (categoryId: number): Promise<ContentIdea> => {
  const { data } = await api.post<ContentIdea>(`/ideas/${categoryId}/generate`)
  return data
}

// Health
export const getHealth = async () => {
  const { data } = await api.get("/health")
  return data
}

// Trigger collection
export const triggerCollection = async (categoryId?: number) => {
  const { data } = await api.post("/webhooks/collect", { category_id: categoryId })
  return data
}

// Video deletion APIs
export interface DeleteResponse {
  success: boolean
  deleted_count: number
  message: string
}

export interface DeleteByConditionRequest {
  category_id?: number
  min_subscribers?: number
  max_subscribers?: number
  min_views?: number
  max_views?: number
  days_old?: number
}

export const deleteAllVideos = async (): Promise<DeleteResponse> => {
  const { data } = await api.delete<DeleteResponse>("/videos/all")
  return data
}

export const deleteVideosByCategory = async (categoryId: number): Promise<DeleteResponse> => {
  const { data } = await api.delete<DeleteResponse>(`/videos/by-category/${categoryId}`)
  return data
}

export const deleteVideosByIds = async (videoIds: number[]): Promise<DeleteResponse> => {
  const { data } = await api.post<DeleteResponse>("/videos/delete-by-ids", { video_ids: videoIds })
  return data
}

export const deleteVideosByCondition = async (request: DeleteByConditionRequest): Promise<DeleteResponse> => {
  const { data } = await api.post<DeleteResponse>("/videos/delete-by-condition", request)
  return data
}

// Niche APIs
export interface NicheItem {
  format: string
  topic: string
  target: string
  niche_key: string
  video_count: number
  avg_views: number
  avg_viral_score: number
  small_channel_success_rate: number
  blue_ocean_score: number
}

export interface NicheStats {
  total_tagged: number
  total_niches: number
  niches: NicheItem[]
}

export interface NicheTree {
  total_tagged: number
  total_niches: number
  tree: Record<string, {
    video_count: number
    topics: Record<string, {
      video_count: number
      targets: Record<string, {
        video_count: number
        avg_views: number
        small_channel_success_rate: number
        blue_ocean_score: number
      }>
    }>
  }>
}

export interface TaggingStatus {
  total_videos: number
  tagged_videos: number
  untagged_videos: number
  tag_coverage: number
}

export interface TaggingResult {
  video_id: string
  format?: string
  topic?: string
  target?: string
  confidence?: number
  reason?: string
}

export interface TaggingResponse {
  tagged_count: number
  results: TaggingResult[]
}

export interface TagOptions {
  formats: string[]
  topics: string[]
  targets: string[]
}

export const getNicheStats = async (): Promise<NicheStats> => {
  const { data } = await api.get<NicheStats>("/niches/stats")
  return data
}

export const getNicheTree = async (): Promise<NicheTree> => {
  const { data } = await api.get<NicheTree>("/niches/tree")
  return data
}

export const getTaggingStatus = async (): Promise<TaggingStatus> => {
  const { data } = await api.get<TaggingStatus>("/niches/status")
  return data
}

export const tagVideos = async (videoIds?: string[], limit: number = 50): Promise<TaggingResponse> => {
  const { data } = await api.post<TaggingResponse>("/niches/tag", {
    video_ids: videoIds,
    limit,
  })
  return data
}

export const getTagOptions = async (): Promise<TagOptions> => {
  const { data } = await api.get<TagOptions>("/niches/options")
  return data
}

export const getBlueOceanNiches = async (limit: number = 10, minVideos: number = 3): Promise<{ count: number; niches: NicheItem[] }> => {
  const { data } = await api.get("/niches/blue-ocean", {
    params: { limit, min_videos: minVideos },
  })
  return data
}

export default api
