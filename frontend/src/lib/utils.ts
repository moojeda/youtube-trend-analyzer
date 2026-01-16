import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatNumber(num: number): string {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + "M"
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + "K"
  }
  return num.toString()
}

export function formatDate(dateString: string): string {
  const date = new Date(dateString)
  return date.toLocaleDateString("ko-KR", {
    year: "numeric",
    month: "short",
    day: "numeric",
  })
}

export function formatCompactDate(dateString: string): { year: string; monthDay: string } {
  const date = new Date(dateString)
  const year = date.getFullYear().toString()
  const month = (date.getMonth() + 1).toString().padStart(2, "0")
  const day = date.getDate().toString().padStart(2, "0")
  return {
    year,
    monthDay: `${month}/${day}`,
  }
}

export function getGradeColor(grade: string): string {
  switch (grade) {
    case "S":
      return "text-purple-600 bg-purple-100"
    case "A":
      return "text-red-600 bg-red-100"
    case "B":
      return "text-orange-600 bg-orange-100"
    case "C":
      return "text-yellow-600 bg-yellow-100"
    case "D":
      return "text-gray-600 bg-gray-100"
    default:
      return "text-gray-600 bg-gray-100"
  }
}

export function getGradeBadgeStyle(grade: string): string {
  const baseStyle = "px-2 py-1 rounded-md font-bold text-sm"
  return cn(baseStyle, getGradeColor(grade))
}

export function formatRelativeDate(dateString: string): string {
  const date = new Date(dateString)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffSec = Math.floor(diffMs / 1000)
  const diffMin = Math.floor(diffSec / 60)
  const diffHour = Math.floor(diffMin / 60)
  const diffDay = Math.floor(diffHour / 24)
  const diffWeek = Math.floor(diffDay / 7)
  const diffMonth = Math.floor(diffDay / 30)

  if (diffSec < 60) return "방금 전"
  if (diffMin < 60) return `${diffMin}분 전`
  if (diffHour < 24) return `${diffHour}시간 전`
  if (diffDay < 7) return `${diffDay}일 전`
  if (diffWeek < 4) return `${diffWeek}주 전`
  if (diffMonth < 12) return `${diffMonth}개월 전`
  return formatDate(dateString)
}

export function getExposureGradeColor(grade: string): string {
  switch (grade) {
    case "S":
      return "text-cyan-600 bg-cyan-100"
    case "A":
      return "text-blue-600 bg-blue-100"
    case "B":
      return "text-teal-600 bg-teal-100"
    case "C":
      return "text-emerald-600 bg-emerald-100"
    case "D":
      return "text-gray-600 bg-gray-100"
    default:
      return "text-gray-600 bg-gray-100"
  }
}
