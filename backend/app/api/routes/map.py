"""地图服务API路由"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ...models.schemas import (
    POISearchRequest,
    POISearchResponse,
    WeatherResponse
)
from ...services.amap_service import get_amap_service

router = APIRouter(prefix="/map", tags=["地图服务"])


@router.get(
    "/poi",
    response_model=POISearchResponse,
    summary="搜索POI",
    description="根据关键词搜索POI(兴趣点)，可用于搜索餐厅、美食等"
)
async def search_poi(
    keywords: str = Query(..., description="搜索关键词", example="火锅"),
    city: str = Query(..., description="城市", example="成都"),
    citylimit: bool = Query(True, description="是否限制在城市范围内")
):
    """
    搜索POI

    Args:
        keywords: 搜索关键词
        city: 城市
        citylimit: 是否限制在城市范围内

    Returns:
        POI搜索结果
    """
    try:
        # 获取服务实例
        service = await get_amap_service()

        # 搜索POI
        pois = await service.search_poi(keywords, city, citylimit)

        return POISearchResponse(
            success=True,
            message="POI搜索成功",
            data=pois
        )

    except Exception as e:
        print(f"❌ POI搜索失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"POI搜索失败: {str(e)}"
        )


@router.get(
    "/weather",
    response_model=WeatherResponse,
    summary="查询天气",
    description="查询指定城市的天气信息"
)
async def get_weather(
    city: str = Query(..., description="城市名称", example="成都")
):
    """
    查询天气

    Args:
        city: 城市名称

    Returns:
        天气信息
    """
    try:
        # 获取服务实例
        service = await get_amap_service()

        # 查询天气
        weather_info = await service.get_weather(city)

        return WeatherResponse(
            success=True,
            message="天气查询成功",
            data=weather_info
        )

    except Exception as e:
        print(f"❌ 天气查询失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"天气查询失败: {str(e)}"
        )


@router.get(
    "/health",
    summary="健康检查",
    description="检查地图服务是否正常"
)
async def health_check():
    """健康检查"""
    try:
        # 检查服务是否可用
        service = await get_amap_service()

        return {
            "status": "healthy",
            "service": "map-service",
            "tools_count": len(service.mcp_tool)
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"服务不可用: {str(e)}"
        )
