import { useState } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import {
  TreePine,
  Tag,
  TrendingUp,
  Users,
  Eye,
  Sparkles,
  ChevronDown,
  ChevronRight,
  Loader2,
  RefreshCw,
} from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import {
  getNicheTree,
  getTaggingStatus,
  tagVideos,
  getBlueOceanNiches,
  type NicheItem,
  type NicheTree as NicheTreeType,
} from "@/lib/api"
import { formatNumber } from "@/lib/utils"

function BlueOceanBadge({ score }: { score: number }) {
  if (score >= 40) {
    return <Badge className="bg-blue-500 hover:bg-blue-600">블루오션</Badge>
  } else if (score >= 25) {
    return <Badge variant="secondary">유망</Badge>
  }
  return <Badge variant="outline">일반</Badge>
}

function NicheTreeView({ tree }: { tree: NicheTreeType["tree"] }) {
  const [expandedFormats, setExpandedFormats] = useState<Set<string>>(new Set())
  const [expandedTopics, setExpandedTopics] = useState<Set<string>>(new Set())

  const toggleFormat = (format: string) => {
    const newSet = new Set(expandedFormats)
    if (newSet.has(format)) {
      newSet.delete(format)
    } else {
      newSet.add(format)
    }
    setExpandedFormats(newSet)
  }

  const toggleTopic = (key: string) => {
    const newSet = new Set(expandedTopics)
    if (newSet.has(key)) {
      newSet.delete(key)
    } else {
      newSet.add(key)
    }
    setExpandedTopics(newSet)
  }

  return (
    <div className="space-y-2">
      {Object.entries(tree).map(([format, formatData]) => (
        <div key={format} className="border rounded-lg">
          <button
            onClick={() => toggleFormat(format)}
            className="w-full flex items-center justify-between p-3 hover:bg-muted/50 transition-colors"
          >
            <div className="flex items-center gap-2">
              {expandedFormats.has(format) ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
              <span className="font-medium">{format}</span>
              <Badge variant="outline">{formatData.video_count}개</Badge>
            </div>
          </button>

          {expandedFormats.has(format) && (
            <div className="border-t">
              {Object.entries(formatData.topics).map(([topic, topicData]) => {
                const topicKey = `${format}-${topic}`
                return (
                  <div key={topicKey} className="ml-4 border-l">
                    <button
                      onClick={() => toggleTopic(topicKey)}
                      className="w-full flex items-center justify-between p-2 hover:bg-muted/30 transition-colors"
                    >
                      <div className="flex items-center gap-2">
                        {expandedTopics.has(topicKey) ? (
                          <ChevronDown className="h-3 w-3" />
                        ) : (
                          <ChevronRight className="h-3 w-3" />
                        )}
                        <span className="text-sm">{topic}</span>
                        <Badge variant="secondary" className="text-xs">
                          {topicData.video_count}개
                        </Badge>
                      </div>
                    </button>

                    {expandedTopics.has(topicKey) && (
                      <div className="ml-6 border-l py-1">
                        {Object.entries(topicData.targets).map(([target, targetData]) => (
                          <div
                            key={`${topicKey}-${target}`}
                            className="flex items-center justify-between p-2 text-sm hover:bg-muted/20"
                          >
                            <div className="flex items-center gap-2">
                              <Users className="h-3 w-3 text-muted-foreground" />
                              <span>{target}</span>
                            </div>
                            <div className="flex items-center gap-3">
                              <span className="text-muted-foreground text-xs">
                                {targetData.video_count}개
                              </span>
                              <span className="text-muted-foreground text-xs">
                                성공률 {targetData.small_channel_success_rate}%
                              </span>
                              <BlueOceanBadge score={targetData.blue_ocean_score} />
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

function NicheCard({ niche }: { niche: NicheItem }) {
  return (
    <div className="p-4 border rounded-lg hover:border-primary/50 transition-colors">
      <div className="flex items-start justify-between mb-2">
        <div className="flex flex-wrap gap-1">
          <Badge>{niche.format}</Badge>
          <Badge variant="secondary">{niche.topic}</Badge>
          <Badge variant="outline">{niche.target}</Badge>
        </div>
        <BlueOceanBadge score={niche.blue_ocean_score} />
      </div>

      <div className="grid grid-cols-2 gap-2 mt-3 text-sm">
        <div className="flex items-center gap-1 text-muted-foreground">
          <Eye className="h-3 w-3" />
          <span>평균 {formatNumber(niche.avg_views)}회</span>
        </div>
        <div className="flex items-center gap-1 text-muted-foreground">
          <TrendingUp className="h-3 w-3" />
          <span>바이럴 {niche.avg_viral_score}점</span>
        </div>
        <div className="flex items-center gap-1 text-muted-foreground">
          <Tag className="h-3 w-3" />
          <span>영상 {niche.video_count}개</span>
        </div>
        <div className="flex items-center gap-1 text-green-600">
          <Sparkles className="h-3 w-3" />
          <span>소형채널 성공 {niche.small_channel_success_rate}%</span>
        </div>
      </div>
    </div>
  )
}

export function Niches() {
  const queryClient = useQueryClient()

  const { data: status } = useQuery({
    queryKey: ["niche-status"],
    queryFn: getTaggingStatus,
  })

  const { data: tree, isLoading: isLoadingTree } = useQuery({
    queryKey: ["niche-tree"],
    queryFn: getNicheTree,
  })

  const { data: blueOcean, isLoading: isLoadingBlueOcean } = useQuery({
    queryKey: ["blue-ocean"],
    queryFn: () => getBlueOceanNiches(10, 2),
  })

  const tagMutation = useMutation({
    mutationFn: () => tagVideos(undefined, 30),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["niche-status"] })
      queryClient.invalidateQueries({ queryKey: ["niche-tree"] })
      queryClient.invalidateQueries({ queryKey: ["blue-ocean"] })
    },
  })

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">니치 탐색</h1>
        <p className="text-muted-foreground">
          AI가 분류한 니치별 통계를 확인하고 블루오션을 찾아보세요
        </p>
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2">
              <Tag className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground">전체 영상</span>
            </div>
            <p className="text-2xl font-bold mt-1">{status?.total_videos ?? 0}</p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground">태깅 완료</span>
            </div>
            <p className="text-2xl font-bold mt-1">{status?.tagged_videos ?? 0}</p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2">
              <RefreshCw className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground">미태깅</span>
            </div>
            <p className="text-2xl font-bold mt-1">{status?.untagged_videos ?? 0}</p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2">
              <TreePine className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground">발견된 니치</span>
            </div>
            <p className="text-2xl font-bold mt-1">{tree?.total_niches ?? 0}</p>
          </CardContent>
        </Card>
      </div>

      {/* Tagging Action */}
      {status && status.untagged_videos > 0 && (
        <Card className="border-blue-200 bg-blue-50/50">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">
                  {status.untagged_videos}개의 영상이 아직 분류되지 않았습니다
                </p>
                <p className="text-sm text-muted-foreground">
                  AI 태깅을 실행하여 니치 트리를 확장하세요 (Claude API 사용)
                </p>
              </div>
              <Button
                onClick={() => tagMutation.mutate()}
                disabled={tagMutation.isPending}
              >
                {tagMutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    태깅 중...
                  </>
                ) : (
                  <>
                    <Sparkles className="mr-2 h-4 w-4" />
                    AI 태깅 실행 (30개)
                  </>
                )}
              </Button>
            </div>
            {tagMutation.isSuccess && (
              <p className="text-sm text-green-600 mt-2">
                {tagMutation.data.tagged_count}개 영상 태깅 완료!
              </p>
            )}
          </CardContent>
        </Card>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Blue Ocean Niches */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-blue-500" />
              블루오션 니치 TOP 10
            </CardTitle>
            <CardDescription>
              소형채널 성공률이 높고 경쟁이 적은 니치
            </CardDescription>
          </CardHeader>
          <CardContent>
            {isLoadingBlueOcean ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="h-6 w-6 animate-spin" />
              </div>
            ) : blueOcean?.niches && blueOcean.niches.length > 0 ? (
              <div className="space-y-3">
                {blueOcean.niches.map((niche) => (
                  <NicheCard key={niche.niche_key} niche={niche} />
                ))}
              </div>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                <TreePine className="h-12 w-12 mx-auto mb-2 opacity-50" />
                <p>아직 분류된 니치가 없습니다</p>
                <p className="text-sm">AI 태깅을 실행하여 니치를 발견하세요</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Niche Tree */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TreePine className="h-5 w-5" />
              니치 트리
            </CardTitle>
            <CardDescription>
              형식 &gt; 주제 &gt; 타겟 계층 구조
            </CardDescription>
          </CardHeader>
          <CardContent>
            {isLoadingTree ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="h-6 w-6 animate-spin" />
              </div>
            ) : tree?.tree && Object.keys(tree.tree).length > 0 ? (
              <NicheTreeView tree={tree.tree} />
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                <TreePine className="h-12 w-12 mx-auto mb-2 opacity-50" />
                <p>아직 니치 트리가 없습니다</p>
                <p className="text-sm">영상을 태깅하면 자동으로 트리가 생성됩니다</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Legend */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">지표 설명</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 text-sm">
            <div>
              <p className="font-medium">소형채널 성공률</p>
              <p className="text-muted-foreground">
                구독자 10만 미만 채널 중 바이럴(50점+) 또는 10만뷰+ 달성 비율
              </p>
            </div>
            <div>
              <p className="font-medium">블루오션 점수</p>
              <p className="text-muted-foreground">
                성공률(50%) + 낮은 경쟁(30%) + 시장 검증(20%) 종합 점수
              </p>
            </div>
            <div>
              <p className="font-medium flex items-center gap-1">
                <Badge className="bg-blue-500">블루오션</Badge>
              </p>
              <p className="text-muted-foreground">점수 40점 이상, 진입 추천</p>
            </div>
            <div>
              <p className="font-medium flex items-center gap-1">
                <Badge variant="secondary">유망</Badge>
              </p>
              <p className="text-muted-foreground">점수 25-39점, 검토 필요</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
