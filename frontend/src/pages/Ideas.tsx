import { useState } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Sparkles, Clock, Target, Zap, Video, RefreshCw } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Select } from "@/components/ui/select"
import { getCategories, getIdeas, generateIdea } from "@/lib/api"
import { formatDate } from "@/lib/utils"

export function Ideas() {
  const [selectedCategory, setSelectedCategory] = useState<number | null>(null)
  const queryClient = useQueryClient()

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
  })

  const { data: ideas, isLoading: ideasLoading } = useQuery({
    queryKey: ["ideas", selectedCategory],
    queryFn: () => (selectedCategory ? getIdeas(selectedCategory) : Promise.resolve([])),
    enabled: !!selectedCategory,
  })

  const generateMutation = useMutation({
    mutationFn: (categoryId: number) => generateIdea(categoryId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ideas", selectedCategory] })
    },
  })

  const categoryOptions = [
    { value: "", label: "카테고리 선택" },
    ...(categories?.map((c) => ({ value: c.id, label: c.name })) ?? []),
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI 아이디어</h1>
          <p className="text-muted-foreground">AI가 생성한 콘텐츠 아이디어</p>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>아이디어 생성</CardTitle>
          <CardDescription>카테고리를 선택하고 AI 아이디어를 생성하세요</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <Select
              options={categoryOptions}
              value={selectedCategory ?? ""}
              onChange={(e) =>
                setSelectedCategory(e.target.value ? Number(e.target.value) : null)
              }
              className="w-64"
            />
            <Button
              onClick={() => selectedCategory && generateMutation.mutate(selectedCategory)}
              disabled={!selectedCategory || generateMutation.isPending}
            >
              {generateMutation.isPending ? (
                <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <Sparkles className="mr-2 h-4 w-4" />
              )}
              아이디어 생성
            </Button>
          </div>
        </CardContent>
      </Card>

      {selectedCategory && (
        <div className="space-y-4">
          {ideasLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
            </div>
          ) : ideas && ideas.length > 0 ? (
            ideas.map((idea) => (
              <Card key={idea.id}>
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div>
                      <CardTitle className="text-xl">{idea.title}</CardTitle>
                      <CardDescription>{formatDate(idea.created_at)}</CardDescription>
                    </div>
                    <div className="flex gap-2">
                      <Badge variant="info">
                        <Clock className="mr-1 h-3 w-3" />
                        {idea.estimated_duration}초
                      </Badge>
                      <Badge variant="secondary">
                        <Target className="mr-1 h-3 w-3" />
                        {idea.target_emotion}
                      </Badge>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <h4 className="font-semibold text-sm mb-2 flex items-center gap-2">
                      <Zap className="h-4 w-4 text-yellow-500" />
                      후킹 멘트
                    </h4>
                    <p className="text-muted-foreground bg-muted p-3 rounded-lg">
                      "{idea.hook}"
                    </p>
                  </div>

                  <div>
                    <h4 className="font-semibold text-sm mb-2">주요 포인트</h4>
                    <ul className="space-y-1">
                      {idea.main_points.map((point, idx) => (
                        <li key={idx} className="flex items-start gap-2 text-sm">
                          <span className="bg-primary text-primary-foreground rounded-full w-5 h-5 flex items-center justify-center text-xs flex-shrink-0">
                            {idx + 1}
                          </span>
                          {point}
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div>
                    <h4 className="font-semibold text-sm mb-2">CTA (행동 유도)</h4>
                    <p className="text-sm text-muted-foreground">{idea.cta}</p>
                  </div>

                  <div>
                    <h4 className="font-semibold text-sm mb-2">바이럴 요소</h4>
                    <div className="flex flex-wrap gap-1">
                      {idea.viral_elements.map((element, idx) => (
                        <Badge key={idx} variant="outline">
                          {element}
                        </Badge>
                      ))}
                    </div>
                  </div>

                  {idea.reference_videos.length > 0 && (
                    <div>
                      <h4 className="font-semibold text-sm mb-2 flex items-center gap-2">
                        <Video className="h-4 w-4" />
                        참고 영상
                      </h4>
                      <div className="flex flex-wrap gap-2">
                        {idea.reference_videos.map((videoId, idx) => (
                          <a
                            key={idx}
                            href={`https://youtube.com/shorts/${videoId}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-sm text-primary hover:underline"
                          >
                            영상 {idx + 1}
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            ))
          ) : (
            <Card>
              <CardContent className="flex flex-col items-center justify-center py-12">
                <Sparkles className="h-12 w-12 text-muted-foreground mb-4" />
                <p className="text-muted-foreground text-center">
                  이 카테고리에 생성된 아이디어가 없습니다.
                  <br />
                  위의 버튼을 눌러 AI 아이디어를 생성해보세요.
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  )
}
