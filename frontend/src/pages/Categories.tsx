import { useState } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { RefreshCw, Tag, Users, CheckCircle, AlertCircle } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { getCategories, triggerCollection, getStats } from "@/lib/api"

export function Categories() {
  const queryClient = useQueryClient()
  const [collectingId, setCollectingId] = useState<number | "all" | null>(null)
  const [lastResult, setLastResult] = useState<{ id: number | "all"; success: boolean; message: string } | null>(null)

  const { data: categories, isLoading } = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
  })

  const { data: stats } = useQuery({
    queryKey: ["stats"],
    queryFn: getStats,
  })

  const collectMutation = useMutation({
    mutationFn: (categoryId?: number) => triggerCollection(categoryId),
    onMutate: (categoryId) => {
      setCollectingId(categoryId ?? "all")
      setLastResult(null)
    },
    onSuccess: (data, categoryId) => {
      queryClient.invalidateQueries({ queryKey: ["categories"] })
      queryClient.invalidateQueries({ queryKey: ["videos"] })
      queryClient.invalidateQueries({ queryKey: ["stats"] })
      setLastResult({
        id: categoryId ?? "all",
        success: true,
        message: `수집 완료: ${data.result?.videos_collected ?? 0}개 영상`,
      })
      setCollectingId(null)
    },
    onError: (error, categoryId) => {
      setLastResult({
        id: categoryId ?? "all",
        success: false,
        message: "수집 실패",
      })
      setCollectingId(null)
    },
  })

  const getCategoryVideoCount = (categoryId: number) => {
    return stats?.category_stats?.find((s) => s.category_id === categoryId)?.count ?? 0
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">카테고리</h1>
          <p className="text-muted-foreground">분석 대상 카테고리 관리</p>
        </div>
        <Button
          onClick={() => collectMutation.mutate(undefined)}
          disabled={collectingId !== null}
        >
          {collectingId === "all" ? (
            <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
          ) : (
            <RefreshCw className="mr-2 h-4 w-4" />
          )}
          전체 수집 실행
        </Button>
      </div>

      {lastResult?.id === "all" && (
        <div className={`flex items-center gap-2 p-3 rounded-lg ${lastResult.success ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"}`}>
          {lastResult.success ? <CheckCircle className="h-4 w-4" /> : <AlertCircle className="h-4 w-4" />}
          {lastResult.message}
        </div>
      )}

      {isLoading ? (
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {categories?.map((category) => {
            const isCollecting = collectingId === category.id
            const videoCount = getCategoryVideoCount(category.id)
            const result = lastResult?.id === category.id ? lastResult : null

            return (
              <Card key={category.id}>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-lg">{category.name}</CardTitle>
                    <Badge variant={category.is_active ? "success" : "secondary"}>
                      {category.is_active ? "활성" : "비활성"}
                    </Badge>
                  </div>
                  <CardDescription className="flex items-center justify-between">
                    <span>ID: {category.id}</span>
                    <span className="text-primary font-medium">{videoCount}개 영상</span>
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <div className="flex items-center gap-2 text-sm font-medium mb-2">
                      <Tag className="h-4 w-4" />
                      키워드
                    </div>
                    <div className="flex flex-wrap gap-1">
                      {category.keywords.map((keyword, idx) => (
                        <Badge key={idx} variant="outline" className="text-xs">
                          {keyword}
                        </Badge>
                      ))}
                    </div>
                  </div>

                  {category.target_channels.length > 0 && (
                    <div>
                      <div className="flex items-center gap-2 text-sm font-medium mb-2">
                        <Users className="h-4 w-4" />
                        타겟 채널
                      </div>
                      <div className="flex flex-wrap gap-1">
                        {category.target_channels.map((channel, idx) => (
                          <Badge key={idx} variant="secondary" className="text-xs">
                            {channel}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  {result && (
                    <div className={`flex items-center gap-2 text-sm p-2 rounded ${result.success ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"}`}>
                      {result.success ? <CheckCircle className="h-3 w-3" /> : <AlertCircle className="h-3 w-3" />}
                      {result.message}
                    </div>
                  )}

                  <div className="pt-2 border-t">
                    <Button
                      variant="outline"
                      size="sm"
                      className="w-full"
                      onClick={() => collectMutation.mutate(category.id)}
                      disabled={collectingId !== null || !category.is_active}
                    >
                      {isCollecting ? (
                        <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                      ) : (
                        <RefreshCw className="mr-2 h-4 w-4" />
                      )}
                      이 카테고리 수집
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}
