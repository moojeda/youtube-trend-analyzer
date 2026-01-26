import { useState } from "react"
import { useQuery } from "@tanstack/react-query"
import { TrendingUp, Video, Star, BarChart3, Info } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge, GradeBadge } from "@/components/ui/badge"
import { getCategories, getVideos, getStats } from "@/lib/api"
import { formatNumber } from "@/lib/utils"
import type { Video as VideoType } from "@/types"

function StatCard({
  title,
  value,
  description,
  icon: Icon,
}: {
  title: string
  value: string | number
  description: string
  icon: React.ElementType
}) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        <p className="text-xs text-muted-foreground">{description}</p>
      </CardContent>
    </Card>
  )
}

function VideoCard({ video }: { video: VideoType }) {
  return (
    <Card className="overflow-hidden">
      <div className="flex gap-4 p-4">
        <a
          href={`https://youtube.com/shorts/${video.video_id}`}
          target="_blank"
          rel="noopener noreferrer"
          className="flex-shrink-0"
        >
          <img
            src={video.thumbnail_url}
            alt={video.title}
            className="h-24 w-24 rounded-lg object-cover hover:opacity-80 transition-opacity"
          />
        </a>
        <div className="flex flex-1 flex-col justify-between min-w-0">
          <div>
            <a
              href={`https://youtube.com/shorts/${video.video_id}`}
              target="_blank"
              rel="noopener noreferrer"
              className="font-medium line-clamp-2 hover:text-primary transition-colors"
            >
              {video.title}
            </a>
            <p className="text-sm text-muted-foreground mt-1">{video.channel_title}</p>
          </div>
          <div className="flex items-center gap-2 mt-2">
            {video.viral_grade && <GradeBadge grade={video.viral_grade} />}
            <Badge variant="secondary">{formatNumber(video.view_count)} views</Badge>
            {video.viral_score && (
              <Badge variant="outline">Score: {video.viral_score.toFixed(1)}</Badge>
            )}
          </div>
        </div>
      </div>
    </Card>
  )
}

export function Dashboard() {
  const [selectedCategoryId, setSelectedCategoryId] = useState<number | undefined>()

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
  })

  const { data: stats } = useQuery({
    queryKey: ["stats"],
    queryFn: getStats,
  })

  const { data: topVideos } = useQuery({
    queryKey: ["videos", "top", selectedCategoryId],
    queryFn: () => getVideos({
      category_id: selectedCategoryId,
      sort_by: "viral_score",
      sort_order: "desc",
      size: 10
    }),
  })

  const totalCategories = categories?.length ?? 0
  const totalVideos = stats?.total_videos ?? 0
  const avgScore = stats?.avg_viral_score ?? 0
  const gradeCount = stats?.grade_distribution ?? {}

  // Calculate S/A count
  const highGradeCount = (gradeCount["S"] || 0) + (gradeCount["A"] || 0)

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">대시보드</h1>
        <p className="text-muted-foreground">YouTube Shorts 트렌드 분석 현황</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="분석 카테고리"
          value={totalCategories}
          description="활성 카테고리 수"
          icon={BarChart3}
        />
        <StatCard
          title="수집된 영상"
          value={formatNumber(totalVideos)}
          description="전체 분석 영상"
          icon={Video}
        />
        <StatCard
          title="평균 바이럴 점수"
          value={avgScore.toFixed(1)}
          description="전체 영상 평균"
          icon={TrendingUp}
        />
        <StatCard
          title="S/A등급 영상"
          value={highGradeCount}
          description="고성과 콘텐츠"
          icon={Star}
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>카테고리별 현황</CardTitle>
            <CardDescription>각 카테고리의 활성 상태</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3 max-h-[400px] overflow-y-auto">
              {categories?.map((category) => {
                const categoryCount = stats?.category_stats?.find(
                  (s) => s.category_id === category.id
                )?.count ?? 0
                return (
                  <div
                    key={category.id}
                    className="flex items-center justify-between rounded-lg border p-3"
                  >
                    <div>
                      <p className="font-medium">{category.name}</p>
                      <p className="text-sm text-muted-foreground">
                        키워드: {category.keywords.slice(0, 3).join(", ")}
                        {category.keywords.length > 3 && "..."}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant="outline">{categoryCount}개</Badge>
                      <Badge variant={category.is_active ? "success" : "secondary"}>
                        {category.is_active ? "활성" : "비활성"}
                      </Badge>
                    </div>
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>등급 분포</CardTitle>
                <CardDescription>바이럴 등급별 영상 수</CardDescription>
              </div>
              <div className="group relative">
                <Info className="h-4 w-4 text-muted-foreground cursor-help" />
                <div className="absolute right-0 top-6 z-50 w-64 rounded-lg border bg-popover p-3 text-sm shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all">
                  <p className="font-medium mb-2">바이럴 점수 계산 방식:</p>
                  <ul className="space-y-1 text-muted-foreground text-xs">
                    <li>• 시간당 조회수 (40%)</li>
                    <li>• 구독자 대비 조회수 (35%)</li>
                    <li>• 참여율 (좋아요+댓글)/조회수 (25%)</li>
                  </ul>
                  <p className="mt-2 text-xs">
                    <span className="text-purple-600">S</span>: 90+ /
                    <span className="text-red-500"> A</span>: 70-89 /
                    <span className="text-orange-500"> B</span>: 50-69 /
                    <span className="text-yellow-600"> C</span>: 30-49 /
                    <span className="text-gray-500"> D</span>: &lt;30
                  </p>
                </div>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {["S", "A", "B", "C", "D"].map((grade) => {
                const count = gradeCount[grade] || 0
                const maxCount = Math.max(...Object.values(gradeCount), 1)
                return (
                  <div key={grade} className="flex items-center gap-3">
                    <GradeBadge grade={grade} />
                    <div className="flex-1">
                      <div className="h-2 rounded-full bg-secondary overflow-hidden">
                        <div
                          className={`h-full rounded-full transition-all ${
                            grade === "S"
                              ? "bg-purple-600"
                              : grade === "A"
                              ? "bg-red-500"
                              : grade === "B"
                              ? "bg-orange-500"
                              : grade === "C"
                              ? "bg-yellow-500"
                              : "bg-gray-400"
                          }`}
                          style={{
                            width: `${(count / maxCount) * 100}%`,
                          }}
                        />
                      </div>
                    </div>
                    <span className="text-sm font-medium w-12 text-right">
                      {count}개
                    </span>
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Top 바이럴 영상</CardTitle>
              <CardDescription>바이럴 점수 상위 영상</CardDescription>
            </div>
          </div>
          <div className="flex flex-wrap gap-2 pt-2">
            <button
              onClick={() => setSelectedCategoryId(undefined)}
              className={`px-3 py-1.5 text-sm rounded-full transition-colors ${
                selectedCategoryId === undefined
                  ? "bg-primary text-primary-foreground"
                  : "bg-muted hover:bg-muted/80 text-muted-foreground"
              }`}
            >
              전체
            </button>
            {categories?.map((category) => (
              <button
                key={category.id}
                onClick={() => setSelectedCategoryId(category.id)}
                className={`px-3 py-1.5 text-sm rounded-full transition-colors ${
                  selectedCategoryId === category.id
                    ? "bg-primary text-primary-foreground"
                    : "bg-muted hover:bg-muted/80 text-muted-foreground"
                }`}
              >
                {category.name}
              </button>
            ))}
          </div>
        </CardHeader>
        <CardContent>
          {topVideos?.items && topVideos.items.length > 0 ? (
            <div className="grid gap-4 md:grid-cols-2">
              {topVideos.items.slice(0, 6).map((video) => (
                <VideoCard key={video.id} video={video} />
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-muted-foreground">
              수집된 영상이 없습니다. 카테고리 페이지에서 영상을 수집해주세요.
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
