// 类型定义 — 美食探店规划

export interface Location {
  longitude: number
  latitude: number
}

export interface Restaurant {
  name: string
  address: string
  location: Location
  meal_period: string       // 适用用餐时段：早餐/午餐/下午茶/晚餐/夜宵
  taste_tag: string         // 口味标签：川菜/粤菜/日料/火锅...
  description: string       // 简介
  estimated_cost?: string   // 预估人均
  rating?: string           // 评分
  image_url?: string        // 图片URL
}

export interface DayFoodPlan {
  date: string
  day_index: number
  description: string           // 当日概述
  restaurants: Restaurant[]     // 按用餐时段分配的餐厅列表
}

export interface WeatherInfo {
  date: string
  day_weather: string
  night_weather: string
  day_temp: number
  night_temp: number
  wind_direction: string
  wind_power: string
}

export interface FoodPlan {
  location: string
  start_date: string
  end_date: string
  meal_periods: string[]          // 用餐时段
  taste_preferences: string[]     // 口味偏好
  days: DayFoodPlan[]             // 每日探店计划
  weather_info?: WeatherInfo[]    // 天气信息
  overall_suggestions: string     // 总体建议
}

export interface FoodFormData {
  location: string                // 探店地点（城市/商圈/区域）
  start_date: string              // 开始日期 YYYY-MM-DD
  end_date: string                // 结束日期 YYYY-MM-DD
  explore_days: number            // 探店天数
  meal_period: string[]           // 用餐时段多选
  taste_preferences: string[]     // 口味偏好多选
  budget_per_person?: number      // 人均预算
  free_text_input: string         // 额外要求
}

export interface FoodPlanResponse {
  success: boolean
  message: string
  data?: FoodPlan
}
