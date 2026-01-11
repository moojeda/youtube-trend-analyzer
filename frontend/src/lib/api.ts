import axios from "axios"
import type { Category, Video, ContentIdea, PaginatedResponse } from "@/types"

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
export const getVideos = async (params: {
  category_id?: number
  min_score?: number
  grade?: string
  sort_by?: string
  sort_order?: "asc" | "desc"
  page?: number
  size?: number
}): Promise<PaginatedResponse<Video>> => {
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

export default api
