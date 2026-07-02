"""数据模型定义 — 美食探店规划"""

from typing import List, Optional, Union
from pydantic import BaseModel, Field, field_validator
from datetime import date


# ============ 通用基础模型 ============

class Location(BaseModel):
    """地理位置"""
    longitude: float = Field(..., description="经度")
    latitude: float = Field(..., description="纬度")


class WeatherInfo(BaseModel):
    """天气信息"""
    date: str = Field(..., description="日期 YYYY-MM-DD")
    day_weather: str = Field(default="", description="白天天气")
    night_weather: str = Field(default="", description="夜间天气")
    day_temp: Union[int, str] = Field(default=0, description="白天温度")
    night_temp: Union[int, str] = Field(default=0, description="夜间温度")
    wind_direction: str = Field(default="", description="风向")
    wind_power: str = Field(default="", description="风力")

    @field_validator('day_temp', 'night_temp', mode='before')
    @classmethod
    def parse_temperature(cls, v):
        """解析温度,移除°C等单位"""
        if isinstance(v, str):
            v = v.replace('°C', '').replace('℃', '').replace('°', '').strip()
            try:
                return int(v)
            except ValueError:
                return 0
        return v


# ============ 请求模型 ============

class FoodPlanRequest(BaseModel):
    """美食探店规划请求"""
    location: str = Field(..., description="探店地点（城市/商圈/区域）", example="成都春熙路")
    start_date: date = Field(..., description="开始日期 YYYY-MM-DD")
    end_date: date = Field(..., description="结束日期 YYYY-MM-DD")
    explore_days: int = Field(1, description="探店天数", ge=1, le=7, example=2)
    meal_period: List[str] = Field(
        default=["午餐", "晚餐"],
        description="用餐时段：早餐/午餐/下午茶/晚餐/夜宵"
    )
    taste_preferences: List[str] = Field(
        default=[],
        description="口味偏好：川菜/粤菜/湘菜/日料/韩料/烧烤/火锅/甜品/小吃/西餐/东南亚/海鲜/素食/其他"
    )
    budget_per_person: Optional[int] = Field(default=None, description="人均预算（元）")
    free_text_input: Optional[str] = Field(default="", description="额外要求")

    class Config:
        json_schema_extra = {
            "example": {
                "location": "成都春熙路",
                "start_date": "2025-06-01",
                "end_date": "2025-06-02",
                "explore_days": 2,
                "meal_period": ["午餐", "晚餐", "夜宵"],
                "taste_preferences": ["川菜", "火锅", "小吃"],
                "budget_per_person": 150,
                "free_text_input": "想去一些本地人常去的老店"
            }
        }


class POISearchRequest(BaseModel):
    """POI搜索请求"""
    keywords: str = Field(..., description="搜索关键词", example="火锅")
    city: str = Field(..., description="城市", example="成都")
    citylimit: bool = Field(default=True, description="是否限制在城市范围内")


# ============ 响应模型 ============

class Restaurant(BaseModel):
    """餐厅信息"""
    name: str = Field(..., description="餐厅名称")
    address: str = Field(..., description="地址")
    location: Location = Field(..., description="经纬度坐标")
    meal_period: str = Field(..., description="适用用餐时段", example="晚餐")
    taste_tag: str = Field(..., description="口味标签", example="川菜")
    description: str = Field(..., description="简介")
    estimated_cost: Optional[str] = Field(default=None, description="预估人均")
    rating: Optional[str] = Field(default=None, description="评分")
    image_url: Optional[str] = Field(default=None, description="图片URL")


class DayFoodPlan(BaseModel):
    """每日探店计划"""
    date: str = Field(..., description="日期 YYYY-MM-DD")
    day_index: int = Field(..., description="第几天(从0开始)")
    description: str = Field(..., description="当日概述")
    restaurants: List[Restaurant] = Field(default=[], description="按用餐时段分配的餐厅列表")


class FoodPlan(BaseModel):
    """完整探店计划"""
    location: str = Field(..., description="探店地点")
    start_date: str = Field(..., description="开始日期")
    end_date: str = Field(..., description="结束日期")
    meal_periods: List[str] = Field(default=[], description="用餐时段")
    taste_preferences: List[str] = Field(default=[], description="口味偏好")
    days: List[DayFoodPlan] = Field(..., description="每日探店计划")
    weather_info: Optional[List[WeatherInfo]] = Field(default=None, description="天气信息")
    overall_suggestions: str = Field(..., description="总体建议")


class FoodPlanResponse(BaseModel):
    """探店计划响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: Optional[FoodPlan] = Field(default=None, description="探店计划数据")


class POIInfo(BaseModel):
    """POI信息"""
    id: str = Field(..., description="POI ID")
    name: str = Field(..., description="名称")
    type: str = Field(..., description="类型")
    address: str = Field(..., description="地址")
    location: Location = Field(..., description="经纬度坐标")
    tel: Optional[str] = Field(default=None, description="电话")


class POISearchResponse(BaseModel):
    """POI搜索响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: List[POIInfo] = Field(default=[], description="POI列表")


class WeatherResponse(BaseModel):
    """天气查询响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: List[WeatherInfo] = Field(default=[], description="天气信息")


# ============ 错误响应 ============

class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = Field(default=False, description="是否成功")
    message: str = Field(..., description="错误消息")
    error_code: Optional[str] = Field(default=None, description="错误代码")
