import { useState } from "react"
import { useQuery } from "@tanstack/react-query"
import { ExternalLink, Play, ThumbsUp, ChevronUp, ChevronDown, Info, Users } from "lucide-react"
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
import { getCategories, getVideos } from "@/lib/api"
import { formatNumber, formatRelativeDate } from "@/lib/utils"

type SortField = "view_count" | "like_count" | "comment_count" | "viral_score" | "exposure_score" | "collected_at" | "published_at"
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

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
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

  const categoryOptions = [
    { value: "", label: "전체 카테고리" },
    ...(categories?.map((c) => ({ value: c.id, label: c.name })) ?? []),
  ]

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
      <div>
        <h1 className="text-3xl font-bold">트렌드 영상</h1>
        <p className="text-muted-foreground">수집된 YouTube Shorts 영상 목록</p>
      </div>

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
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
            {/* 카테고리 */}
            <Select
              options={categoryOptions}
              value={categoryId ?? ""}
              onChange={(e) => {
                setCategoryId(e.target.value ? Number(e.target.value) : undefined)
                setPage(1)
              }}
            />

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
                    <TableHead className="w-[280px]">영상</TableHead>
                    <TableHead>채널</TableHead>
                    <TableHead className="text-right">구독자</TableHead>
                    <SortableHeader
                      field="published_at"
                      label="업로드"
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
                    <TableHead className="text-right">
                      <div className="flex items-center justify-end gap-1">
                        구독자대비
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
                    <TableHead className="text-center">
                      <div className="flex items-center justify-center gap-1">
                        바이럴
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
                    <TableHead className="text-center">
                      <div className="flex items-center justify-center gap-1">
                        노출확률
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
                    <TableRow key={video.id}>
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
