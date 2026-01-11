import { useState } from "react"
import { useQuery } from "@tanstack/react-query"
import { ExternalLink, Play, ThumbsUp, MessageSquare, ChevronUp, ChevronDown, Info } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge, GradeBadge } from "@/components/ui/badge"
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
import { formatNumber, formatDate } from "@/lib/utils"

type SortField = "view_count" | "like_count" | "comment_count" | "viral_score" | "collected_at"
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
  const [sortBy, setSortBy] = useState<SortField>("view_count")
  const [sortOrder, setSortOrder] = useState<SortOrder>("desc")
  const [page, setPage] = useState(1)
  const pageSize = 20

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
  })

  const { data: videosData, isLoading } = useQuery({
    queryKey: ["videos", categoryId, minScore, grade, sortBy, sortOrder, page],
    queryFn: () =>
      getVideos({
        category_id: categoryId,
        min_score: minScore,
        grade,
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

  const scoreOptions = [
    { value: "", label: "전체 점수" },
    { value: "70", label: "70점 이상" },
    { value: "50", label: "50점 이상" },
    { value: "30", label: "30점 이상" },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">트렌드 영상</h1>
        <p className="text-muted-foreground">수집된 YouTube Shorts 영상 목록</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>필터</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-4">
            <Select
              options={categoryOptions}
              value={categoryId ?? ""}
              onChange={(e) => {
                setCategoryId(e.target.value ? Number(e.target.value) : undefined)
                setPage(1)
              }}
              className="w-48"
            />
            <Select
              options={gradeOptions}
              value={grade ?? ""}
              onChange={(e) => {
                setGrade(e.target.value || undefined)
                setPage(1)
              }}
              className="w-36"
            />
            <Select
              options={scoreOptions}
              value={minScore?.toString() ?? ""}
              onChange={(e) => {
                setMinScore(e.target.value ? Number(e.target.value) : undefined)
                setPage(1)
              }}
              className="w-36"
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
                    <TableHead className="w-[300px]">영상</TableHead>
                    <TableHead>채널</TableHead>
                    <SortableHeader
                      field="view_count"
                      label="조회수"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <SortableHeader
                      field="like_count"
                      label="좋아요"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <SortableHeader
                      field="comment_count"
                      label="댓글"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <TableHead className="text-center">
                      <div className="flex items-center justify-center gap-1">
                        등급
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
                    <SortableHeader
                      field="viral_score"
                      label="점수"
                      currentSort={sortBy}
                      currentOrder={sortOrder}
                      onSort={handleSort}
                      align="right"
                    />
                    <SortableHeader
                      field="collected_at"
                      label="수집일"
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
                          <span className="font-medium line-clamp-2 max-w-[200px]">
                            {video.title}
                          </span>
                        </div>
                      </TableCell>
                      <TableCell className="text-muted-foreground">
                        {video.channel_title}
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-1">
                          <Play className="h-3 w-3" />
                          {formatNumber(video.view_count)}
                        </div>
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-1">
                          <ThumbsUp className="h-3 w-3" />
                          {formatNumber(video.like_count)}
                        </div>
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-1">
                          <MessageSquare className="h-3 w-3" />
                          {formatNumber(video.comment_count)}
                        </div>
                      </TableCell>
                      <TableCell className="text-center">
                        {video.viral_grade ? <GradeBadge grade={video.viral_grade} /> : "-"}
                      </TableCell>
                      <TableCell className="text-right font-medium">
                        {video.viral_score?.toFixed(1) ?? "-"}
                      </TableCell>
                      <TableCell className="text-right text-muted-foreground">
                        {formatDate(video.collected_at)}
                      </TableCell>
                      <TableCell>
                        <Button
                          variant="ghost"
                          size="icon"
                          asChild
                        >
                          <a
                            href={`https://youtube.com/shorts/${video.video_id}`}
                            target="_blank"
                            rel="noopener noreferrer"
                          >
                            <ExternalLink className="h-4 w-4" />
                          </a>
                        </Button>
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
