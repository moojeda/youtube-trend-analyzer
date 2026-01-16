import { useState, useEffect } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import {
  RefreshCw,
  CheckCircle,
  AlertCircle,
  Globe,
  Filter,
  Users,
  Eye,
  ThumbsUp,
  Clock,
  Search,
} from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Select } from "@/components/ui/select"
import { getCategories, triggerCollection, getStats, updateCategory } from "@/lib/api"
import type { DiscoveryFilters } from "@/types"

const COUNTRIES = [
  { code: "KR", name: "한국", flag: "🇰🇷" },
  { code: "US", name: "미국", flag: "🇺🇸" },
  { code: "JP", name: "일본", flag: "🇯🇵" },
  { code: "GB", name: "영국", flag: "🇬🇧" },
  { code: "DE", name: "독일", flag: "🇩🇪" },
  { code: "FR", name: "프랑스", flag: "🇫🇷" },
  { code: "CA", name: "캐나다", flag: "🇨🇦" },
  { code: "AU", name: "호주", flag: "🇦🇺" },
  { code: "BR", name: "브라질", flag: "🇧🇷" },
  { code: "IN", name: "인도", flag: "🇮🇳" },
  { code: "MX", name: "멕시코", flag: "🇲🇽" },
  { code: "ES", name: "스페인", flag: "🇪🇸" },
  { code: "IT", name: "이탈리아", flag: "🇮🇹" },
  { code: "TW", name: "대만", flag: "🇹🇼" },
  { code: "VN", name: "베트남", flag: "🇻🇳" },
  { code: "TH", name: "태국", flag: "🇹🇭" },
  { code: "ID", name: "인도네시아", flag: "🇮🇩" },
  { code: "PH", name: "필리핀", flag: "🇵🇭" },
]

const DEFAULT_FILTERS: DiscoveryFilters = {
  min_subscribers: null,
  max_subscribers: null,
  min_views: null,
  max_views: null,
  min_likes: null,
  min_engagement_rate: null,
  max_days_old: 7,
  max_duration_seconds: 60,
}

// Slider + Input 조합 컴포넌트
function SliderInput({
  label,
  icon: Icon,
  value,
  onChange,
  min,
  max,
  step = 1,
  suffix,
  formatValue,
}: {
  label: string
  icon: React.ElementType
  value: number | null | undefined
  onChange: (value: number | null) => void
  min: number
  max: number
  step?: number
  suffix?: string
  formatValue?: (v: number) => string
}) {
  const numValue = value ?? min

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <label className="text-sm font-medium flex items-center gap-2">
          <Icon className="h-4 w-4 text-muted-foreground" />
          {label}
        </label>
        <div className="flex items-center gap-2">
          <input
            type="number"
            value={value ?? ""}
            onChange={(e) => onChange(e.target.value ? Number(e.target.value) : null)}
            placeholder="-"
            className="w-24 px-2 py-1 text-sm text-right border rounded bg-background focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
          {suffix && <span className="text-sm text-muted-foreground">{suffix}</span>}
        </div>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={numValue}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full h-2 bg-muted rounded-lg appearance-none cursor-pointer accent-primary"
      />
      <div className="flex justify-between text-xs text-muted-foreground">
        <span>{formatValue ? formatValue(min) : min.toLocaleString()}</span>
        <span>{formatValue ? formatValue(max) : max.toLocaleString()}</span>
      </div>
    </div>
  )
}

// 범위 슬라이더 (min ~ max)
function RangeSliderInput({
  label,
  icon: Icon,
  minValue,
  maxValue,
  onMinChange,
  onMaxChange,
  min,
  max,
  step = 1,
  suffix,
  formatValue,
}: {
  label: string
  icon: React.ElementType
  minValue: number | null | undefined
  maxValue: number | null | undefined
  onMinChange: (value: number | null) => void
  onMaxChange: (value: number | null) => void
  min: number
  max: number
  step?: number
  suffix?: string
  formatValue?: (v: number) => string
}) {
  const numMin = minValue ?? min
  const numMax = maxValue ?? max

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <label className="text-sm font-medium flex items-center gap-2">
          <Icon className="h-4 w-4 text-muted-foreground" />
          {label}
        </label>
        <div className="flex items-center gap-1">
          <input
            type="number"
            value={minValue ?? ""}
            onChange={(e) => onMinChange(e.target.value ? Number(e.target.value) : null)}
            placeholder="최소"
            className="w-20 px-2 py-1 text-sm text-right border rounded bg-background focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
          <span className="text-muted-foreground">~</span>
          <input
            type="number"
            value={maxValue ?? ""}
            onChange={(e) => onMaxChange(e.target.value ? Number(e.target.value) : null)}
            placeholder="최대"
            className="w-20 px-2 py-1 text-sm text-right border rounded bg-background focus:outline-none focus:ring-2 focus:ring-primary/20"
          />
          {suffix && <span className="text-sm text-muted-foreground ml-1">{suffix}</span>}
        </div>
      </div>
      <div className="flex gap-2">
        <div className="flex-1">
          <input
            type="range"
            min={min}
            max={max}
            step={step}
            value={numMin}
            onChange={(e) => onMinChange(Number(e.target.value))}
            className="w-full h-2 bg-muted rounded-lg appearance-none cursor-pointer accent-primary"
          />
        </div>
        <div className="flex-1">
          <input
            type="range"
            min={min}
            max={max}
            step={step}
            value={numMax}
            onChange={(e) => onMaxChange(Number(e.target.value))}
            className="w-full h-2 bg-muted rounded-lg appearance-none cursor-pointer accent-blue-500"
          />
        </div>
      </div>
      <div className="flex justify-between text-xs text-muted-foreground">
        <span>{formatValue ? formatValue(min) : min.toLocaleString()}</span>
        <span>{formatValue ? formatValue(max) : max.toLocaleString()}</span>
      </div>
    </div>
  )
}

export function Categories() {
  const queryClient = useQueryClient()
  const [selectedCategories, setSelectedCategories] = useState<Set<number>>(new Set())
  const [regionCode, setRegionCode] = useState("KR")
  const [filters, setFilters] = useState<DiscoveryFilters>({ ...DEFAULT_FILTERS })
  const [isCollecting, setIsCollecting] = useState(false)
  const [collectResult, setCollectResult] = useState<{
    success: boolean
    message: string
  } | null>(null)

  const { data: categories, isLoading } = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
  })

  const { data: stats } = useQuery({
    queryKey: ["stats"],
    queryFn: getStats,
  })

  // 카테고리 로드 시 선택하지 않음 (사용자가 직접 선택)

  const collectMutation = useMutation({
    mutationFn: async (categoryIds: number[]) => {
      // 선택된 카테고리들에 필터 저장 후 수집
      const cleanedFilters = cleanFilters(filters)

      for (const id of categoryIds) {
        await updateCategory(id, {
          region_code: regionCode,
          discovery_filters: cleanedFilters,
        })
      }

      // 각 카테고리 수집
      const results = []
      for (const id of categoryIds) {
        const result = await triggerCollection(id)
        results.push(result)
      }
      return results
    },
    onMutate: () => {
      setIsCollecting(true)
      setCollectResult(null)
    },
    onSuccess: (results) => {
      queryClient.invalidateQueries({ queryKey: ["categories"] })
      queryClient.invalidateQueries({ queryKey: ["videos"] })
      queryClient.invalidateQueries({ queryKey: ["stats"] })

      const totalCollected = results.reduce(
        (sum, r) => sum + (r.result?.videos_collected ?? 0),
        0
      )
      setCollectResult({
        success: true,
        message: `${selectedCategories.size}개 카테고리에서 총 ${totalCollected}개 영상 수집 완료`,
      })
      setIsCollecting(false)
    },
    onError: () => {
      setCollectResult({
        success: false,
        message: "수집 중 오류가 발생했습니다",
      })
      setIsCollecting(false)
    },
  })

  const cleanFilters = (f: DiscoveryFilters): DiscoveryFilters | null => {
    const cleaned: DiscoveryFilters = {}
    Object.entries(f).forEach(([key, value]) => {
      if (value !== null && value !== undefined) {
        cleaned[key as keyof DiscoveryFilters] = value as number
      }
    })
    return Object.keys(cleaned).length > 0 ? cleaned : null
  }

  const toggleCategory = (id: number) => {
    const newSelected = new Set(selectedCategories)
    if (newSelected.has(id)) {
      newSelected.delete(id)
    } else {
      newSelected.add(id)
    }
    setSelectedCategories(newSelected)
  }

  const selectAll = () => {
    if (categories) {
      setSelectedCategories(new Set(categories.filter(c => c.is_active).map((c) => c.id)))
    }
  }

  const selectNone = () => {
    setSelectedCategories(new Set())
  }

  const getCategoryVideoCount = (categoryId: number) => {
    return stats?.category_stats?.find((s) => s.category_id === categoryId)?.count ?? 0
  }

  const countryOptions = COUNTRIES.map((c) => ({
    value: c.code,
    label: `${c.flag} ${c.name}`,
  }))

  const handleCollect = () => {
    if (selectedCategories.size === 0) return
    collectMutation.mutate(Array.from(selectedCategories))
  }

  const resetFilters = () => {
    setFilters({ ...DEFAULT_FILTERS })
  }

  const formatSubscribers = (v: number) => {
    if (v >= 1000000) return `${(v / 1000000).toFixed(0)}M`
    if (v >= 1000) return `${(v / 1000).toFixed(0)}K`
    return v.toString()
  }

  const formatViews = (v: number) => {
    if (v >= 1000000) return `${(v / 1000000).toFixed(0)}M`
    if (v >= 1000) return `${(v / 1000).toFixed(0)}K`
    return v.toString()
  }

  const activeFilterCount = Object.values(filters).filter(
    (v) => v !== null && v !== undefined
  ).length

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">영상 발굴</h1>
        <p className="text-muted-foreground">
          카테고리를 선택하고 조건을 설정하여 영상을 발굴합니다
        </p>
      </div>

      {/* 카테고리 선택 */}
      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg">카테고리 선택</CardTitle>
            <div className="flex gap-2">
              <Button variant="ghost" size="sm" onClick={selectAll}>
                전체 선택
              </Button>
              <Button variant="ghost" size="sm" onClick={selectNone}>
                선택 해제
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-4">
              <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-primary"></div>
            </div>
          ) : (
            <div className="flex flex-wrap gap-2">
              {categories?.map((category) => {
                const isSelected = selectedCategories.has(category.id)
                const videoCount = getCategoryVideoCount(category.id)

                return (
                  <button
                    key={category.id}
                    onClick={() => toggleCategory(category.id)}
                    disabled={!category.is_active}
                    className={`
                      px-4 py-2 rounded-full text-sm font-medium transition-all
                      flex items-center gap-2
                      ${
                        isSelected
                          ? "bg-primary text-primary-foreground shadow-md"
                          : "bg-muted hover:bg-muted/80 text-muted-foreground"
                      }
                      ${!category.is_active && "opacity-50 cursor-not-allowed"}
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
          )}
          <div className="mt-3 text-sm text-muted-foreground">
            {selectedCategories.size}개 카테고리 선택됨
          </div>
        </CardContent>
      </Card>

      {/* 수집 국가 & 발굴 조건 */}
      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg flex items-center gap-2">
              <Filter className="h-5 w-5" />
              발굴 조건
            </CardTitle>
            <div className="flex items-center gap-3">
              {activeFilterCount > 0 && (
                <Badge variant="secondary">{activeFilterCount}개 조건 설정됨</Badge>
              )}
              <Button variant="ghost" size="sm" onClick={resetFilters}>
                초기화
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* 수집 국가 */}
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 text-sm font-medium">
              <Globe className="h-4 w-4 text-muted-foreground" />
              수집 국가
            </div>
            <Select
              options={countryOptions}
              value={regionCode}
              onChange={(e) => setRegionCode(e.target.value)}
              className="w-48"
            />
          </div>

          <div className="border-t pt-4 space-y-6">
            {/* 구독자 범위 */}
            <RangeSliderInput
              label="구독자 수"
              icon={Users}
              minValue={filters.min_subscribers}
              maxValue={filters.max_subscribers}
              onMinChange={(v) => setFilters((f) => ({ ...f, min_subscribers: v }))}
              onMaxChange={(v) => setFilters((f) => ({ ...f, max_subscribers: v }))}
              min={0}
              max={1000000}
              step={1000}
              suffix="명"
              formatValue={formatSubscribers}
            />

            {/* 조회수 범위 */}
            <RangeSliderInput
              label="조회수"
              icon={Eye}
              minValue={filters.min_views}
              maxValue={filters.max_views}
              onMinChange={(v) => setFilters((f) => ({ ...f, min_views: v }))}
              onMaxChange={(v) => setFilters((f) => ({ ...f, max_views: v }))}
              min={0}
              max={10000000}
              step={10000}
              suffix="회"
              formatValue={formatViews}
            />

            {/* 좋아요 & 참여율 */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <SliderInput
                label="최소 좋아요"
                icon={ThumbsUp}
                value={filters.min_likes}
                onChange={(v) => setFilters((f) => ({ ...f, min_likes: v }))}
                min={0}
                max={100000}
                step={100}
                suffix="개"
                formatValue={formatViews}
              />
              <SliderInput
                label="최소 참여율"
                icon={ThumbsUp}
                value={filters.min_engagement_rate}
                onChange={(v) => setFilters((f) => ({ ...f, min_engagement_rate: v }))}
                min={0}
                max={20}
                step={0.5}
                suffix="%"
              />
            </div>

            {/* 업로드 기간 & 영상 길이 */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <SliderInput
                label="업로드 기간"
                icon={Clock}
                value={filters.max_days_old}
                onChange={(v) => setFilters((f) => ({ ...f, max_days_old: v }))}
                min={1}
                max={30}
                step={1}
                suffix="일 이내"
              />
              <SliderInput
                label="최대 영상 길이"
                icon={Clock}
                value={filters.max_duration_seconds}
                onChange={(v) => setFilters((f) => ({ ...f, max_duration_seconds: v }))}
                min={10}
                max={180}
                step={5}
                suffix="초"
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* 결과 메시지 */}
      {collectResult && (
        <div
          className={`flex items-center gap-2 p-4 rounded-lg ${
            collectResult.success
              ? "bg-green-50 text-green-700 border border-green-200"
              : "bg-red-50 text-red-700 border border-red-200"
          }`}
        >
          {collectResult.success ? (
            <CheckCircle className="h-5 w-5" />
          ) : (
            <AlertCircle className="h-5 w-5" />
          )}
          {collectResult.message}
        </div>
      )}

      {/* 발굴 버튼 */}
      <Card className="bg-gradient-to-r from-primary/5 to-primary/10 border-primary/20">
        <CardContent className="py-6">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div>
              <h3 className="font-semibold text-lg">
                {selectedCategories.size > 0
                  ? `${selectedCategories.size}개 카테고리에서 영상 발굴`
                  : "카테고리를 선택해주세요"}
              </h3>
              <p className="text-sm text-muted-foreground">
                설정한 조건에 맞는 영상만 수집됩니다
              </p>
            </div>
            <Button
              size="lg"
              onClick={handleCollect}
              disabled={isCollecting || selectedCategories.size === 0}
              className="min-w-[180px]"
            >
              {isCollecting ? (
                <>
                  <RefreshCw className="mr-2 h-5 w-5 animate-spin" />
                  발굴 중...
                </>
              ) : (
                <>
                  <Search className="mr-2 h-5 w-5" />
                  영상 발굴 시작
                </>
              )}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
