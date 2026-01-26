import { useState } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { ExternalLink, Play, ThumbsUp, ChevronUp, ChevronDown, Info, Users, Trash2, Settings2, AlertTriangle, CheckSquare, Square } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { GradeBadge, ExposureGradeBadge } from "@/components/ui/badge"
import { Select } from "@/components/ui/select"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { getCategories, getVideos, getStats, deleteAllVideos, deleteVideosByCategory, deleteVideosByIds, deleteVideosByCondition, type DeleteByConditionRequest } from "@/lib/api"
import { formatNumber, formatRelativeDate, formatCompactDate } from "@/lib/utils"

type SortField = "view_count" | "like_count" | "comment_count" | "viral_score" | "exposure_score" | "collected_at" | "published_at" | "subscriber_count" | "subscriber_ratio"
type SortOrder = "asc" | "desc"

function SortableHeader({
  field,
  label,
  currentSort,
  currentOrder,
  onSort,
  align = "left",
}: {
  field: SortField
  label: string
  currentSort: SortField
  currentOrder: SortOrder
  onSort: (field: SortField) => void
  align?: "left" | "right" | "center"
}) {
  const isActive = currentSort === field
  const alignClass = align === "right" ? "justify-end" : align === "center" ? "justify-center" : "justify-start"

  return (
    <TableHead
      className={`cursor-pointer hover:bg-muted/50 transition-colors ${align === "right" ? "text-right" : align === "center" ? "text-center" : ""}`}
      onClick={() => onSort(field)}
    >
      <div className={`flex items-center gap-1 ${alignClass}`}>
        {label}
        <span className="flex flex-col">
          <ChevronUp
            className={`h-3 w-3 -mb-1 ${isActive && currentOrder === "asc" ? "text-primary" : "text-muted-foreground/30"}`}
          />
          <ChevronDown
            className={`h-3 w-3 ${isActive && currentOrder === "desc" ? "text-primary" : "text-muted-foreground/30"}`}
          />
        </span>
      </div>
    </TableHead>
  )
}

export function Videos() {
  const queryClient = useQueryClient()
  const [categoryId, setCategoryId] = useState<number | undefined>()
  const [minScore, setMinScore] = useState<number | undefined>()
  const [grade, setGrade] = useState<string | undefined>()
  const [exposureGrade, setExposureGrade] = useState<string | undefined>()
  const [minSubscribers, setMinSubscribers] = useState<number | undefined>()
  const [maxSubscribers, setMaxSubscribers] = useState<number | undefined>()
  const [minViews, setMinViews] = useState<number | undefined>()
  const [maxViews, setMaxViews] = useState<number | undefined>()
  const [days, setDays] = useState<number | undefined>()
  const [sortBy, setSortBy] = useState<SortField>("view_count")
  const [sortOrder, setSortOrder] = useState<SortOrder>("desc")
  const [page, setPage] = useState(1)
  const pageSize = 20

  // 영상 관리 관련 상태
  const [showManagement, setShowManagement] = useState(false)
  const [selectedIds, setSelectedIds] = useState<Set<number>>(new Set())
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null)
  const [deleteCategoryId, setDeleteCategoryId] = useState<number | undefined>()
  const [deleteCondition, setDeleteCondition] = useState<DeleteByConditionRequest>({})

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
  })

  const { data: stats } = useQuery({
    queryKey: ["stats"],
    queryFn: getStats,
  })

  const getCategoryVideoCount = (categoryId: number) => {
    return stats?.category_stats?.find((s) => s.category_id === categoryId)?.count ?? 0
  }

  // 삭제 뮤테이션
  const deleteMutation = useMutation({
    mutationFn: async (type: string) => {
      switch (type) {
        case "all":
          return deleteAllVideos()
        case "category":
          if (!deleteCategoryId) throw new Error("카테고리를 선택해주세요")
          return deleteVideosByCategory(deleteCategoryId)
        case "selected":
          if (selectedIds.size === 0) throw new Error("선택된 영상이 없습니다")
          return deleteVideosByIds(Array.from(selectedIds))
        case "condition":
          return deleteVideosByCondition(deleteCondition)
        default:
          throw new Error("잘못된 삭제 유형")
      }
    },
    onSuccess: (data) => {
      alert(data.message)
      queryClient.invalidateQueries({ queryKey: ["videos"] })
      queryClient.invalidateQueries({ queryKey: ["stats"] })
      setSelectedIds(new Set())
      setDeleteConfirm(null)
      setDeleteCondition({})
    },
    onError: (error: Error) => {
      alert(`삭제 실패: ${error.message}`)
      setDeleteConfirm(null)
    },
  })

  const { data: videosData, isLoading } = useQuery({
    queryKey: ["videos", categoryId, minScore, grade, exposureGrade, minSubscribers, maxSubscribers, minViews, maxViews, days, sortBy, sortOrder, page],
    queryFn: () =>
      getVideos({
        category_id: categoryId,
        min_score: minScore,
        grade,
        exposure_grade: exposureGrade,
        min_subscribers: minSubscribers,
        max_subscribers: maxSubscribers,
        min_views: minViews,
        max_views: maxViews,
        days,
        sort_by: sortBy,
        sort_order: sortOrder,
        page,
        size: pageSize,
      }),
  })

  const handleSort = (field: SortField) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === "asc" ? "desc" : "asc")
    } else {
      setSortBy(field)
      setSortOrder("desc")
    }
    setPage(1)
  }

  const resetFilters = () => {
    setCategoryId(undefined)
    setMinScore(undefined)
    setGrade(undefined)
    setExposureGrade(undefined)
    setMinSubscribers(undefined)
    setMaxSubscribers(undefined)
    setMinViews(undefined)
    setMaxViews(undefined)
    setDays(undefined)
    setPage(1)
  }

  // 선택 관련 함수
  const toggleSelect = (id: number) => {
    setSelectedIds((prev) => {
      const next = new Set(prev)
      if (next.has(id)) {
        next.delete(id)
      } else {
        next.add(id)
      }
      return next
    })
  }

  const toggleSelectAll = () => {
    if (!videosData) return
    const currentPageIds = videosData.items.map((v) => v.id)
    const allSelected = currentPageIds.every((id) => selectedIds.has(id))

    setSelectedIds((prev) => {
      const next = new Set(prev)
      if (allSelected) {
        currentPageIds.forEach((id) => next.delete(id))
      } else {
        currentPageIds.forEach((id) => next.add(id))
      }
      return next
    })
  }

  const handleDeleteConfirm = (type: string) => {
    if (deleteConfirm === type) {
      deleteMutation.mutate(type)
    } else {
      setDeleteConfirm(type)
    }
  }

  const gradeOptions = [
    { value: "", label: "전체 등급" },
    { value: "S", label: "S등급" },
    { value: "A", label: "A등급" },
    { value: "B", label: "B등급" },
    { value: "C", label: "C등급" },
    { value: "D", label: "D등급" },
  ]

  const exposureGradeOptions = [
    { value: "", label: "전체 노출등급" },
    { value: "S", label: "S (최고)" },
    { value: "A", label: "A (높음)" },
    { value: "B", label: "B (양호)" },
    { value: "C", label: "C (보통)" },
    { value: "D", label: "D (낮음)" },
  ]

  const scoreOptions = [
    { value: "", label: "전체 점수" },
    { value: "70", label: "70점 이상" },
    { value: "50", label: "50점 이상" },
    { value: "30", label: "30점 이상" },
  ]

  const subscriberOptions = [
    { value: "", label: "구독자 전체" },
    { value: "0-1000", label: "1천 미만" },
    { value: "1000-10000", label: "1천 ~ 1만" },
    { value: "10000-100000", label: "1만 ~ 10만" },
    { value: "100000-1000000", label: "10만 ~ 100만" },
    { value: "1000000-", label: "100만 이상" },
  ]

  const viewOptions = [
    { value: "", label: "조회수 전체" },
    { value: "0-10000", label: "1만 미만" },
    { value: "10000-100000", label: "1만 ~ 10만" },
    { value: "100000-1000000", label: "10만 ~ 100만" },
    { value: "1000000-", label: "100만 이상" },
  ]

  const daysOptions = [
    { value: "", label: "기간 전체" },
    { value: "1", label: "24시간" },
    { value: "7", label: "7일" },
    { value: "14", label: "14일" },
    { value: "30", label: "30일" },
  ]

  const handleSubscriberChange = (value: string) => {
    if (!value) {
      setMinSubscribers(undefined)
      setMaxSubscribers(undefined)
    } else {
      const [min, max] = value.split("-")
      setMinSubscribers(min ? parseInt(min) : undefined)
      setMaxSubscribers(max ? parseInt(max) : undefined)
    }
    setPage(1)
  }

  const handleViewChange = (value: string) => {
    if (!value) {
      setMinViews(undefined)
      setMaxViews(undefined)
    } else {
      const [min, max] = value.split("-")
      setMinViews(min ? parseInt(min) : undefined)
      setMaxViews(max ? parseInt(max) : undefined)
    }
    setPage(1)
  }

  const getSubscriberValue = () => {
    if (!minSubscribers && !maxSubscribers) return ""
    return `${minSubscribers || 0}-${maxSubscribers || ""}`
  }

  const getViewValue = () => {
    if (!minViews && !maxViews) return ""
    return `${minViews || 0}-${maxViews || ""}`
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">트렌드 영상</h1>
          <p className="text-muted-foreground">수집된 YouTube Shorts 영상 목록</p>
        </div>
        <Button
          variant={showManagement ? "default" : "outline"}
          size="sm"
          onClick={() => setShowManagement(!showManagement)}
          className="gap-2"
        >
          <Settings2 className="h-4 w-4" />
          영상 관리
        </Button>
      </div>

      {/* 카테고리 선택 */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-lg">카테고리 선택</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => {
                setCategoryId(undefined)
                setPage(1)
              }}
              className={`
                px-4 py-2 rounded-full text-sm font-medium transition-all
                flex items-center gap-2
                ${
                  categoryId === undefined
                    ? "bg-primary text-primary-foreground shadow-md"
                    : "bg-muted hover:bg-muted/80 text-muted-foreground"
                }
              `}
            >
              전체
              <span
                className={`text-xs px-1.5 py-0.5 rounded-full ${
                  categoryId === undefined
                    ? "bg-primary-foreground/20 text-primary-foreground"
                    : "bg-background"
                }`}
              >
                {stats?.total_videos ?? 0}
              </span>
            </button>
            {categories?.map((category) => {
              const videoCount = getCategoryVideoCount(category.id)
              const isSelected = categoryId === category.id

              return (
                <button
                  key={category.id}
                  onClick={() => {
                    setCategoryId(category.id)
                    setPage(1)
                  }}
                  className={`
                    px-4 py-2 rounded-full text-sm font-medium transition-all
                    flex items-center gap-2
                    ${
                      isSelected
                        ? "bg-primary text-primary-foreground shadow-md"
                        : "bg-muted hover:bg-muted/80 text-muted-foreground"
                    }
                  `}
                >
                  {category.name}
                  <span
                    className={`text-xs px-1.5 py-0.5 rounded-full ${
                      isSelected
                        ? "bg-primary-foreground/20 text-primary-foreground"
                        : "bg-background"
                    }`}
                  >
                    {videoCount}
                  </span>
                </button>
              )
            })}
          </div>
        </CardContent>
      </Card>

      {/* 영상 관리 패널 */}
      {showManagement && (
        <Card className="border-orange-200 bg-orange-50/50">
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <Trash2 className="h-5 w-5 text-orange-600" />
              <CardTitle className="text-lg text-orange-800">영상 정리</CardTitle>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* 삭제 확인 경고 */}
            {deleteConfirm && (
              <div className="flex items-center gap-2 p-3 rounded-lg bg-red-100 border border-red-200">
                <AlertTriangle className="h-5 w-5 text-red-600" />
                <span className="text-sm text-red-800 flex-1">
                  정말 삭제하시겠습니까? 같은 버튼을 다시 클릭하면 삭제됩니다.
                </span>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setDeleteConfirm(null)}
                  className="text-red-600 hover:text-red-800"
                >
                  취소
                </Button>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {/* 전체 삭제 */}
              <div className="p-4 rounded-lg border bg-white space-y-2">
                <h4 className="font-medium text-sm">전체 삭제</h4>
                <p className="text-xs text-muted-foreground">모든 영상을 삭제합니다</p>
                <Button
                  variant={deleteConfirm === "all" ? "destructive" : "outline"}
                  size="sm"
                  className="w-full"
                  onClick={() => handleDeleteConfirm("all")}
                  disabled={deleteMutation.isPending}
                >
                  {deleteConfirm === "all" ? "확인 - 전체 삭제" : "전체 삭제"}
                </Button>
              </div>

              {/* 카테고리별 삭제 */}
              <div className="p-4 rounded-lg border bg-white space-y-2">
                <h4 className="font-medium text-sm">카테고리별 삭제</h4>
                <Select
                  options={[
                    { value: "", label: "카테고리 선택" },
                    ...(categories?.map((c) => ({ value: c.id, label: c.name })) ?? []),
                  ]}
                  value={deleteCategoryId ?? ""}
                  onChange={(e) => setDeleteCategoryId(e.target.value ? Number(e.target.value) : undefined)}
                />
                <Button
                  variant={deleteConfirm === "category" ? "destructive" : "outline"}
                  size="sm"
                  className="w-full"
                  onClick={() => handleDeleteConfirm("category")}
                  disabled={deleteMutation.isPending || !deleteCategoryId}
                >
                  {deleteConfirm === "category" ? "확인 - 삭제" : "카테고리 삭제"}
                </Button>
              </div>

              {/* 선택 삭제 */}
              <div className="p-4 rounded-lg border bg-white space-y-2">
                <h4 className="font-medium text-sm">선택 삭제</h4>
                <p className="text-xs text-muted-foreground">
                  {selectedIds.size > 0
                    ? `${selectedIds.size}개 선택됨`
                    : "목록에서 영상을 선택하세요"}
                </p>
                <Button
                  variant={deleteConfirm === "selected" ? "destructive" : "outline"}
                  size="sm"
                  className="w-full"
                  onClick={() => handleDeleteConfirm("selected")}
                  disabled={deleteMutation.isPending || selectedIds.size === 0}
                >
                  {deleteConfirm === "selected" ? `확인 - ${selectedIds.size}개 삭제` : "선택 삭제"}
                </Button>
              </div>

              {/* 조건별 삭제 */}
              <div className="p-4 rounded-lg border bg-white space-y-2">
                <h4 className="font-medium text-sm">조건별 삭제</h4>
                <div className="space-y-1">
                  <Select
                    options={[
                      { value: "", label: "수집 후 경과일" },
                      { value: "7", label: "7일 이상 지난 영상" },
                      { value: "14", label: "14일 이상 지난 영상" },
                      { value: "30", label: "30일 이상 지난 영상" },
                    ]}
                    value={deleteCondition.days_old?.toString() ?? ""}
                    onChange={(e) =>
                      setDeleteCondition((prev) => ({
                        ...prev,
                        days_old: e.target.value ? Number(e.target.value) : undefined,
                      }))
                    }
                  />
                  <Select
                    options={[
                      { value: "", label: "조회수 범위" },
                      { value: "0-1000", label: "1천 미만" },
                      { value: "0-10000", label: "1만 미만" },
                    ]}
                    value={
                      deleteCondition.max_views
                        ? `0-${deleteCondition.max_views}`
                        : ""
                    }
                    onChange={(e) => {
                      if (!e.target.value) {
                        setDeleteCondition((prev) => ({ ...prev, min_views: undefined, max_views: undefined }))
                      } else {
                        const [min, max] = e.target.value.split("-")
                        setDeleteCondition((prev) => ({
                          ...prev,
                          min_views: min ? Number(min) : undefined,
                          max_views: max ? Number(max) : undefined,
                        }))
                      }
                    }}
                  />
                </div>
                <Button
                  variant={deleteConfirm === "condition" ? "destructive" : "outline"}
                  size="sm"
                  className="w-full"
                  onClick={() => handleDeleteConfirm("condition")}
                  disabled={
                    deleteMutation.isPending ||
                    (!deleteCondition.days_old && !deleteCondition.max_views)
                  }
                >
                  {deleteConfirm === "condition" ? "확인 - 조건 삭제" : "조건 삭제"}
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>필터</CardTitle>
            <Button variant="ghost" size="sm" onClick={resetFilters}>
              필터 초기화
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-4">
            {/* 바이럴 등급 */}
            <Select
              options={gradeOptions}
              value={grade ?? ""}
              onChange={(e) => {
                setGrade(e.target.value || undefined)
                setPage(1)
              }}
            />

            {/* 바이럴 점수 */}
            <Select
              options={scoreOptions}
              value={minScore?.toString() ?? ""}
              onChange={(e) => {
                setMinScore(e.target.value ? Number(e.target.value) : undefined)
                setPage(1)
              }}
            />

            {/* 노출확률 등급 */}
            <Select
              options={exposureGradeOptions}
              value={exposureGrade ?? ""}
              onChange={(e) => {
                setExposureGrade(e.target.value || undefined)
                setPage(1)
              }}
            />

            {/* 구독자 수 범위 */}
            <Select
              options={subscriberOptions}
              value={getSubscriberValue()}
              onChange={(e) => handleSubscriberChange(e.target.value)}
            />

            {/* 조회수 범위 */}
            <Select
              options={viewOptions}
              value={getViewValue()}
              onChange={(e) => handleViewChange(e.target.value)}
            />

            {/* 기간 필터 */}
            <Select
              options={daysOptions}
              value={days?.toString() ?? ""}
              onChange={(e) => {
                setDays(e.target.value ? Number(e.target.value) : undefined)
                setPage(1)
              }}
            />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>영상 목록</CardTitle>
            <span className="text-sm text-muted-foreground">
              총 {videosData?.total ?? 0}개
            </span>
          </div>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
            </div>
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow>
                    {showManagement && (
                      <TableHead className="w-10">
                        <button
                          onClick={toggleSelectAll}
                          className="flex items-center justify-center hover:text-primary"
                        >
                          {videosData?.items.every((v) => selectedIds.has(v.id)) ? (
                            <CheckSquare className="h-4 w-4" />
                          ) : (
                            <Square className="h-4 w-4" />
                          )}
                        </button>
                      </TableHead>
                    )}
                    <TableHead className="w-[280px]">영상</TableHead>
                    <TableHead>채널</TableHead>
                    <TableHead>카테고리</TableHead>
                    <SortableHeader
                      field="subscriber_count"
                      label="구독자"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <SortableHeader
                      field="published_at"
                      label="업로드일"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                    />
                    <SortableHeader
                      field="collected_at"
                      label="수집일"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                    />
                    <SortableHeader
                      field="view_count"
                      label="조회수"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <TableHead
                      className="cursor-pointer hover:bg-muted/50 transition-colors text-right"
                      onClick={() => handleSort("subscriber_ratio")}
                    >
                      <div className="flex items-center justify-end gap-1">
                        구독자대비
                        <span className="flex flex-col">
                          <ChevronUp className={`h-3 w-3 -mb-1 ${sortBy === "subscriber_ratio" && sortOrder === "asc" ? "text-primary" : "text-muted-foreground/30"}`} />
                          <ChevronDown className={`h-3 w-3 ${sortBy === "subscriber_ratio" && sortOrder === "desc" ? "text-primary" : "text-muted-foreground/30"}`} />
                        </span>
                        <div className="group relative">
                          <Info className="h-3 w-3 text-muted-foreground cursor-help" />
                          <div className="absolute right-0 top-5 z-50 w-48 rounded-lg border bg-popover p-2 text-xs shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all">
                            <p className="font-medium mb-1">구독자 대비 조회수</p>
                            <p className="text-muted-foreground">
                              (조회수 ÷ 구독자) × 100<br/>
                              100% 이상이면 구독자보다 많은 조회수
                            </p>
                          </div>
                        </div>
                      </div>
                    </TableHead>
                    <SortableHeader
                      field="like_count"
                      label="좋아요"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <TableHead
                      className="cursor-pointer hover:bg-muted/50 transition-colors text-center"
                      onClick={() => handleSort("viral_score")}
                    >
                      <div className="flex items-center justify-center gap-1">
                        바이럴
                        <span className="flex flex-col">
                          <ChevronUp className={`h-3 w-3 -mb-1 ${sortBy === "viral_score" && sortOrder === "asc" ? "text-primary" : "text-muted-foreground/30"}`} />
                          <ChevronDown className={`h-3 w-3 ${sortBy === "viral_score" && sortOrder === "desc" ? "text-primary" : "text-muted-foreground/30"}`} />
                        </span>
                        <div className="group relative">
                          <Info className="h-3 w-3 text-muted-foreground cursor-help" />
                          <div className="absolute left-1/2 -translate-x-1/2 top-5 z-50 w-56 rounded-lg border bg-popover p-2 text-xs shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all">
                            <p className="font-medium mb-1">바이럴 등급 기준:</p>
                            <p>
                              <span className="text-purple-600">S</span>: 90+ /
                              <span className="text-red-500"> A</span>: 70-89 /
                              <span className="text-orange-500"> B</span>: 50-69 /
                              <span className="text-yellow-600"> C</span>: 30-49 /
                              <span className="text-gray-500"> D</span>: &lt;30
                            </p>
                          </div>
                        </div>
                      </div>
                    </TableHead>
                    <TableHead
                      className="cursor-pointer hover:bg-muted/50 transition-colors text-center"
                      onClick={() => handleSort("exposure_score")}
                    >
                      <div className="flex items-center justify-center gap-1">
                        노출확률
                        <span className="flex flex-col">
                          <ChevronUp className={`h-3 w-3 -mb-1 ${sortBy === "exposure_score" && sortOrder === "asc" ? "text-primary" : "text-muted-foreground/30"}`} />
                          <ChevronDown className={`h-3 w-3 ${sortBy === "exposure_score" && sortOrder === "desc" ? "text-primary" : "text-muted-foreground/30"}`} />
                        </span>
                        <div className="group relative">
                          <Info className="h-3 w-3 text-muted-foreground cursor-help" />
                          <div className="absolute left-1/2 -translate-x-1/2 top-5 z-50 w-64 rounded-lg border bg-popover p-2 text-xs shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all">
                            <p className="font-medium mb-1">노출확률 지표:</p>
                            <p className="text-muted-foreground">
                              구독자 대비 조회수, 시간당 조회수, 참여율을 종합하여 알고리즘 노출 가능성을 평가합니다.
                            </p>
                          </div>
                        </div>
                      </div>
                    </TableHead>
                    <SortableHeader
                      field="viral_score"
                      label="점수"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <TableHead></TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {videosData?.items.map((video) => (
                    <TableRow key={video.id} className={selectedIds.has(video.id) ? "bg-orange-50" : ""}>
                      {showManagement && (
                        <TableCell>
                          <button
                            onClick={() => toggleSelect(video.id)}
                            className="flex items-center justify-center hover:text-primary"
                          >
                            {selectedIds.has(video.id) ? (
                              <CheckSquare className="h-4 w-4 text-orange-600" />
                            ) : (
                              <Square className="h-4 w-4" />
                            )}
                          </button>
                        </TableCell>
                      )}
                      <TableCell>
                        <div className="flex items-center gap-3">
                          <img
                            src={video.thumbnail_url}
                            alt=""
                            className="h-12 w-12 rounded object-cover"
                          />
                          <span className="font-medium line-clamp-2 max-w-[180px]">
                            {video.title}
                          </span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <span className="text-sm">{video.channel_title || "-"}</span>
                      </TableCell>
                      <TableCell>
                        <span className="text-xs px-2 py-1 bg-muted rounded">
                          {categories?.find((c) => c.id === video.category_id)?.name || "-"}
                        </span>
                      </TableCell>
                      <TableCell className="text-right">
                        {video.subscriber_count ? (
                          <div className="flex items-center justify-end gap-1">
                            <Users className="h-3 w-3 text-muted-foreground" />
                            {formatNumber(video.subscriber_count)}
                          </div>
                        ) : (
                          <span className="text-muted-foreground">-</span>
                        )}
                      </TableCell>
                      <TableCell>
                        <div className="flex flex-col">
                          <span className="text-sm">
                            {video.published_at ? formatRelativeDate(video.published_at) : "-"}
                          </span>
                          {video.views_per_hour && (
                            <span className="text-xs text-muted-foreground">
                              {formatNumber(video.views_per_hour)}/h
                            </span>
                          )}
                        </div>
                      </TableCell>
                      <TableCell>
                        {video.collected_at ? (
                          <div className="flex flex-col items-center text-xs text-muted-foreground leading-tight">
                            <span>{formatCompactDate(video.collected_at).year}</span>
                            <span>{formatCompactDate(video.collected_at).monthDay}</span>
                          </div>
                        ) : (
                          <span className="text-muted-foreground">-</span>
                        )}
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-1">
                          <Play className="h-3 w-3" />
                          {formatNumber(video.view_count)}
                        </div>
                      </TableCell>
                      <TableCell className="text-right">
                        {video.subscriber_count && video.subscriber_count > 0 ? (
                          <span className={`font-medium ${
                            (video.view_count / video.subscriber_count) * 100 >= 100
                              ? "text-green-600"
                              : (video.view_count / video.subscriber_count) * 100 >= 50
                              ? "text-yellow-600"
                              : "text-muted-foreground"
                          }`}>
                            {((video.view_count / video.subscriber_count) * 100).toFixed(0)}%
                          </span>
                        ) : (
                          <span className="text-muted-foreground">-</span>
                        )}
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-1">
                          <ThumbsUp className="h-3 w-3" />
                          {formatNumber(video.like_count)}
                        </div>
                      </TableCell>
                      <TableCell className="text-center">
                        {video.viral_grade ? <GradeBadge grade={video.viral_grade} /> : "-"}
                      </TableCell>
                      <TableCell className="text-center">
                        <div className="flex flex-col items-center gap-1">
                          {video.exposure_grade ? (
                            <ExposureGradeBadge grade={video.exposure_grade} />
                          ) : (
                            "-"
                          )}
                          {video.exposure_score && (
                            <span className="text-xs text-muted-foreground">
                              {video.exposure_score.toFixed(1)}
                            </span>
                          )}
                        </div>
                      </TableCell>
                      <TableCell className="text-right font-medium">
                        {video.viral_score?.toFixed(1) ?? "-"}
                      </TableCell>
                      <TableCell>
                        <a
                          href={`https://youtube.com/shorts/${video.video_id}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center justify-center h-9 w-9 rounded-md hover:bg-muted transition-colors"
                        >
                          <ExternalLink className="h-4 w-4" />
                        </a>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>

              {videosData && videosData.pages > 1 && (
                <div className="flex items-center justify-center gap-2 mt-4">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                    disabled={page === 1}
                  >
                    이전
                  </Button>
                  <span className="text-sm text-muted-foreground">
                    {page} / {videosData.pages}
                  </span>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage((p) => Math.min(videosData.pages, p + 1))}
                    disabled={page === videosData.pages}
                  >
                    다음
                  </Button>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
