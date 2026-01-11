import { useQuery } from "@tanstack/react-query"
import { Server, Database, Clock } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { getHealth } from "@/lib/api"

export function Settings() {
  const { data: health, isLoading } = useQuery({
    queryKey: ["health"],
    queryFn: getHealth,
    refetchInterval: 30000,
  })

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">설정</h1>
        <p className="text-muted-foreground">시스템 상태 및 설정</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Server className="h-5 w-5" />
              API 서버
            </CardTitle>
            <CardDescription>백엔드 서버 상태</CardDescription>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="animate-pulse h-6 bg-muted rounded"></div>
            ) : (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm">상태</span>
                  <Badge variant={health?.status === "healthy" ? "success" : "destructive"}>
                    {health?.status === "healthy" ? "정상" : "오류"}
                  </Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">버전</span>
                  <span className="text-sm font-medium">{health?.version}</span>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              데이터베이스
            </CardTitle>
            <CardDescription>DB 연결 상태</CardDescription>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="animate-pulse h-6 bg-muted rounded"></div>
            ) : (
              <div className="flex items-center justify-between">
                <span className="text-sm">연결</span>
                <Badge variant={health?.database === "connected" ? "success" : "destructive"}>
                  {health?.database === "connected" ? "연결됨" : "연결 끊김"}
                </Badge>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Clock className="h-5 w-5" />
              스케줄러
            </CardTitle>
            <CardDescription>백그라운드 작업</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2 text-sm">
              <div className="flex items-center justify-between">
                <span>트렌딩 수집</span>
                <span className="text-muted-foreground">매 1시간</span>
              </div>
              <div className="flex items-center justify-between">
                <span>키워드 수집</span>
                <span className="text-muted-foreground">매 6시간</span>
              </div>
              <div className="flex items-center justify-between">
                <span>채널 추적</span>
                <span className="text-muted-foreground">매 3시간</span>
              </div>
              <div className="flex items-center justify-between">
                <span>일일 리포트</span>
                <span className="text-muted-foreground">매일 9AM</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>바이럴 점수 기준</CardTitle>
          <CardDescription>영상 바이럴 점수 계산 공식 및 등급 기준</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <h4 className="font-semibold mb-2">점수 공식</h4>
            <code className="block bg-muted p-3 rounded-lg text-sm">
              viral_score = (views_per_hour × 0.40) + (subscriber_ratio × 100 × 0.35) + (engagement_rate × 1000 × 0.25)
            </code>
          </div>
          <div>
            <h4 className="font-semibold mb-2">등급 기준</h4>
            <div className="grid grid-cols-5 gap-2 text-center">
              <div className="bg-purple-100 text-purple-700 p-2 rounded">
                <div className="font-bold">S</div>
                <div className="text-xs">90+</div>
              </div>
              <div className="bg-red-100 text-red-700 p-2 rounded">
                <div className="font-bold">A</div>
                <div className="text-xs">70-89</div>
              </div>
              <div className="bg-orange-100 text-orange-700 p-2 rounded">
                <div className="font-bold">B</div>
                <div className="text-xs">50-69</div>
              </div>
              <div className="bg-yellow-100 text-yellow-700 p-2 rounded">
                <div className="font-bold">C</div>
                <div className="text-xs">30-49</div>
              </div>
              <div className="bg-gray-100 text-gray-700 p-2 rounded">
                <div className="font-bold">D</div>
                <div className="text-xs">30 미만</div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
