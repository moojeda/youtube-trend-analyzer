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

export default api
