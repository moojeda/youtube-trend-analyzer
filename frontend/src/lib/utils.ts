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
