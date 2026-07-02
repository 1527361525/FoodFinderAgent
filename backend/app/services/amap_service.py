"""高德地图服务 —— 直接调用 HTTP API（替代 MCP 服务器）"""

from typing import List, Dict, Any, Optional
import json
import httpx
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo


AMAP_BASE = "https://restapi.amap.com/v3"


# ============================================================
# LangChain Tool 定义（供 Agent 调用）
# ============================================================

class AmapPOISearchInput(BaseModel):
    keywords: str = Field(description="搜索关键词，如'日料'、'火锅'")
    city: str = Field(description="城市名称，如'杭州'、'北京'")
    citylimit: str = Field(default="true", description="是否限制在城市范围内：true/false")
    offset: str = Field(default="10", description="返回条数，最大25")
    page: str = Field(default="1", description="页码")


class AmapPOISearchTool(BaseTool):
    name: str = "amap_poi_search"
    description: str = "搜索高德地图POI（餐厅、景点等）。参数：keywords(关键词)、city(城市)、citylimit(是否限制城市，默认true)"
    args_schema: type = AmapPOISearchInput

    def _run(self, keywords: str, city: str, citylimit: str = "true", offset: str = "10", page: str = "1") -> str:
        """同步调用（不会被Agent使用，但必须实现）"""
        return "请使用异步调用"

    async def _arun(self, keywords: str, city: str, citylimit: str = "true", offset: str = "10", page: str = "1") -> str:
        settings = get_settings()
        params = {
            "key": settings.amap_api_key,
            "keywords": keywords,
            "city": city,
            "citylimit": citylimit,
            "offset": offset,
            "page": page,
            "extensions": "all",
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(f"{AMAP_BASE}/place/text", params=params)
            data = resp.json()
            if data.get("status") != "1":
                return json.dumps({"error": data.get("info", "搜索失败"), "infocode": data.get("infocode")}, ensure_ascii=False)
            pois = data.get("pois", [])
            result = []
            for p in pois:
                loc = p.get("location", "0,0").split(",")
                result.append({
                    "id": p.get("id", ""),
                    "name": p.get("name", ""),
                    "type": p.get("type", ""),
                    "address": p.get("address", ""),
                    "location": {"longitude": float(loc[0]), "latitude": float(loc[1])} if len(loc) == 2 else {},
                    "tel": p.get("tel", ""),
                    "rating": p.get("biz_ext", {}).get("rating", ""),
                    "cost": p.get("biz_ext", {}).get("cost", ""),
                    "photos": [ph.get("url", "") for ph in p.get("photos", [])[:3]],
                })
            return json.dumps({"count": data.get("count", 0), "pois": result}, ensure_ascii=False)


class AmapPOIAroundInput(BaseModel):
    location: str = Field(description="中心点坐标，格式：'经度,纬度'，如'120.16,30.24'")
    keywords: str = Field(default="", description="搜索关键词")
    radius: str = Field(default="3000", description="搜索半径（米），最大50000")
    offset: str = Field(default="10", description="返回条数")


class AmapPOIAroundTool(BaseTool):
    name: str = "amap_poi_around"
    description: str = "周边搜索POI。参数：location(坐标'经度,纬度')、keywords(关键词)、radius(半径米，默认3000)"
    args_schema: type = AmapPOIAroundInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, location: str, keywords: str = "", radius: str = "3000", offset: str = "10") -> str:
        settings = get_settings()
        params = {
            "key": settings.amap_api_key,
            "location": location,
            "keywords": keywords,
            "radius": radius,
            "offset": offset,
            "extensions": "all",
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(f"{AMAP_BASE}/place/around", params=params)
            data = resp.json()
            if data.get("status") != "1":
                return json.dumps({"error": data.get("info", "周边搜索失败")}, ensure_ascii=False)
            pois = data.get("pois", [])
            result = []
            for p in pois:
                loc = p.get("location", "0,0").split(",")
                result.append({
                    "id": p.get("id", ""),
                    "name": p.get("name", ""),
                    "type": p.get("type", ""),
                    "address": p.get("address", ""),
                    "location": {"longitude": float(loc[0]), "latitude": float(loc[1])} if len(loc) == 2 else {},
                    "rating": p.get("biz_ext", {}).get("rating", ""),
                })
            return json.dumps({"count": len(result), "pois": result}, ensure_ascii=False)


class AmapPOIRankingInput(BaseModel):
    keywords: str = Field(default="", description="搜索关键词")
    city: str = Field(description="城市名称")
    type: str = Field(default="050000", description="POI类型编码，如餐饮:050000")


class AmapPOIRankingTool(BaseTool):
    name: str = "amap_poi_ranking"
    description: str = "POI评分榜单搜索。参数：keywords(关键词)、city(城市)、type(POI类型编码)"
    args_schema: type = AmapPOIRankingInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, keywords: str = "", city: str = "", type: str = "050000") -> str:
        # 复用文本搜索，按评分排序即为榜单
        settings = get_settings()
        params = {
            "key": settings.amap_api_key,
            "keywords": keywords,
            "city": city,
            "types": type,
            "offset": "10",
            "page": "1",
            "extensions": "all",
            "sortrule": "rating",  # 按评分排序
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(f"{AMAP_BASE}/place/text", params=params)
            data = resp.json()
            if data.get("status") != "1":
                return json.dumps({"error": data.get("info", "榜单查询失败")}, ensure_ascii=False)
            pois = data.get("pois", [])
            result = []
            for p in pois:
                loc = p.get("location", "0,0").split(",")
                result.append({
                    "id": p.get("id", ""),
                    "name": p.get("name", ""),
                    "address": p.get("address", ""),
                    "location": {"longitude": float(loc[0]), "latitude": float(loc[1])} if len(loc) == 2 else {},
                    "rating": p.get("biz_ext", {}).get("rating", ""),
                })
            return json.dumps({"count": len(result), "ranking": result}, ensure_ascii=False)


class AmapWeatherInput(BaseModel):
    city: str = Field(description="城市名称或adcode，如'杭州'或'330100'")


class AmapWeatherTool(BaseTool):
    name: str = "amap_weather"
    description: str = "查询城市天气。参数：city(城市名或adcode)"
    args_schema: type = AmapWeatherInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, city: str) -> str:
        settings = get_settings()
        params = {
            "key": settings.amap_api_key,
            "city": city,
            "extensions": "all",  # 预报天气
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(f"{AMAP_BASE}/weather/weatherInfo", params=params)
            data = resp.json()
            if data.get("status") != "1":
                return json.dumps({"error": data.get("info", "天气查询失败")}, ensure_ascii=False)
            forecasts = data.get("forecasts", [])
            result = []
            for fc in forecasts:
                for cast in fc.get("casts", []):
                    result.append({
                        "date": cast.get("date", ""),
                        "day_weather": cast.get("dayweather", ""),
                        "night_weather": cast.get("nightweather", ""),
                        "day_temp": cast.get("daytemp", ""),
                        "night_temp": cast.get("nighttemp", ""),
                        "day_wind": cast.get("daywind", ""),
                        "night_wind": cast.get("nightwind", ""),
                        "day_power": cast.get("daypower", ""),
                        "night_power": cast.get("nightpower", ""),
                    })
            return json.dumps({"city": city, "forecasts": result}, ensure_ascii=False)


class AmapGeocodeInput(BaseModel):
    address: str = Field(description="详细地址")
    city: str = Field(default="", description="城市（可选，提高准确度）")


class AmapGeocodeTool(BaseTool):
    name: str = "amap_geocode"
    description: str = "地理编码：地址转经纬度。参数：address(地址)、city(城市，可选)"
    args_schema: type = AmapGeocodeInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, address: str, city: str = "") -> str:
        settings = get_settings()
        params = {"key": settings.amap_api_key, "address": address}
        if city:
            params["city"] = city
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(f"{AMAP_BASE}/geocode/geo", params=params)
            data = resp.json()
            if data.get("status") != "1":
                return json.dumps({"error": data.get("info", "地理编码失败")}, ensure_ascii=False)
            geocodes = data.get("geocodes", [])
            result = []
            for g in geocodes:
                loc = g.get("location", "0,0").split(",")
                result.append({
                    "formatted_address": g.get("formatted_address", ""),
                    "location": {"longitude": float(loc[0]), "latitude": float(loc[1])} if len(loc) == 2 else {},
                    "adcode": g.get("adcode", ""),
                })
            return json.dumps({"geocodes": result}, ensure_ascii=False)


class AmapDirectionWalkingInput(BaseModel):
    origin_address: str = Field(description="起点地址")
    destination_address: str = Field(description="终点地址")
    origin_city: str = Field(default="", description="起点城市（可选）")
    destination_city: str = Field(default="", description="终点城市（可选）")


class AmapDirectionWalkingTool(BaseTool):
    name: str = "amap_direction_walking"
    description: str = "步行路线规划。参数：origin_address(起点地址)、destination_address(终点地址)"
    args_schema: type = AmapDirectionWalkingInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, origin_address: str, destination_address: str,
                    origin_city: str = "", destination_city: str = "") -> str:
        settings = get_settings()
        # 先用地理编码获取坐标
        async with httpx.AsyncClient(timeout=15) as client:
            # 编码起点
            o_params = {"key": settings.amap_api_key, "address": origin_address}
            if origin_city:
                o_params["city"] = origin_city
            o_resp = await client.get(f"{AMAP_BASE}/geocode/geo", params=o_params)
            o_data = o_resp.json()

            # 编码终点
            d_params = {"key": settings.amap_api_key, "address": destination_address}
            if destination_city:
                d_params["city"] = destination_city
            d_resp = await client.get(f"{AMAP_BASE}/geocode/geo", params=d_params)
            d_data = d_resp.json()

            if o_data.get("status") != "1" or not o_data.get("geocodes"):
                return json.dumps({"error": f"起点地址'{origin_address}'无法解析"}, ensure_ascii=False)
            if d_data.get("status") != "1" or not d_data.get("geocodes"):
                return json.dumps({"error": f"终点地址'{destination_address}'无法解析"}, ensure_ascii=False)

            origin = o_data["geocodes"][0]["location"]
            destination = d_data["geocodes"][0]["location"]

            # 路线规划
            r_params = {
                "key": settings.amap_api_key,
                "origin": origin,
                "destination": destination,
            }
            r_resp = await client.get(f"{AMAP_BASE}/direction/walking", params=r_params)
            r_data = r_resp.json()
            if r_data.get("status") != "1":
                return json.dumps({"error": r_data.get("info", "路线规划失败")}, ensure_ascii=False)

            route = r_data.get("route", {})
            paths = route.get("paths", [])
            if paths:
                path = paths[0]
                return json.dumps({
                    "distance": path.get("distance", ""),
                    "duration": path.get("duration", ""),
                    "origin": origin_address,
                    "destination": destination_address,
                    "steps": [s.get("instruction", "") for s in path.get("steps", [])[:5]],
                }, ensure_ascii=False)
            return json.dumps({"error": "未找到路线"}, ensure_ascii=False)


class AmapDirectionDrivingInput(AmapDirectionWalkingInput):
    pass


class AmapDirectionDrivingTool(BaseTool):
    name: str = "amap_direction_driving"
    description: str = "驾车路线规划。参数：origin_address(起点地址)、destination_address(终点地址)"
    args_schema: type = AmapDirectionDrivingInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, origin_address: str, destination_address: str,
                    origin_city: str = "", destination_city: str = "") -> str:
        settings = get_settings()
        async with httpx.AsyncClient(timeout=15) as client:
            o_params = {"key": settings.amap_api_key, "address": origin_address}
            if origin_city: o_params["city"] = origin_city
            o_resp = await client.get(f"{AMAP_BASE}/geocode/geo", params=o_params)
            o_data = o_resp.json()

            d_params = {"key": settings.amap_api_key, "address": destination_address}
            if destination_city: d_params["city"] = destination_city
            d_resp = await client.get(f"{AMAP_BASE}/geocode/geo", params=d_params)
            d_data = d_resp.json()

            if o_data.get("status") != "1" or not o_data.get("geocodes"):
                return json.dumps({"error": f"起点地址'{origin_address}'无法解析"}, ensure_ascii=False)
            if d_data.get("status") != "1" or not d_data.get("geocodes"):
                return json.dumps({"error": f"终点地址'{destination_address}'无法解析"}, ensure_ascii=False)

            origin = o_data["geocodes"][0]["location"]
            destination = d_data["geocodes"][0]["location"]

            r_params = {"key": settings.amap_api_key, "origin": origin, "destination": destination}
            r_resp = await client.get(f"{AMAP_BASE}/direction/driving", params=r_params)
            r_data = r_resp.json()
            if r_data.get("status") != "1":
                return json.dumps({"error": r_data.get("info", "驾车路线规划失败")}, ensure_ascii=False)

            route = r_data.get("route", {})
            paths = route.get("paths", [])
            if paths:
                path = paths[0]
                return json.dumps({
                    "distance": path.get("distance", ""),
                    "duration": path.get("duration", ""),
                    "origin": origin_address,
                    "destination": destination_address,
                }, ensure_ascii=False)
            return json.dumps({"error": "未找到驾车路线"}, ensure_ascii=False)


class AmapDirectionTransitInput(AmapDirectionWalkingInput):
    pass


class AmapDirectionTransitTool(BaseTool):
    name: str = "amap_direction_transit"
    description: str = "公交路线规划。参数：origin_address(起点地址)、destination_address(终点地址)、origin_city(起点城市)、destination_city(终点城市)"
    args_schema: type = AmapDirectionTransitInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, origin_address: str, destination_address: str,
                    origin_city: str = "", destination_city: str = "") -> str:
        settings = get_settings()
        city = origin_city or destination_city or ""
        async with httpx.AsyncClient(timeout=15) as client:
            o_params = {"key": settings.amap_api_key, "address": origin_address}
            if origin_city: o_params["city"] = origin_city
            o_resp = await client.get(f"{AMAP_BASE}/geocode/geo", params=o_params)
            o_data = o_resp.json()

            d_params = {"key": settings.amap_api_key, "address": destination_address}
            if destination_city: d_params["city"] = destination_city
            d_resp = await client.get(f"{AMAP_BASE}/geocode/geo", params=d_params)
            d_data = d_resp.json()

            if o_data.get("status") != "1" or not o_data.get("geocodes"):
                return json.dumps({"error": f"起点地址'{origin_address}'无法解析"}, ensure_ascii=False)
            if d_data.get("status") != "1" or not d_data.get("geocodes"):
                return json.dumps({"error": f"终点地址'{destination_address}'无法解析"}, ensure_ascii=False)

            origin = o_data["geocodes"][0]["location"]
            destination = d_data["geocodes"][0]["location"]

            r_params = {
                "key": settings.amap_api_key,
                "origin": origin,
                "destination": destination,
                "city": city if city else o_data["geocodes"][0].get("citycode", ""),
            }
            r_resp = await client.get(f"{AMAP_BASE}/direction/transit/integrated", params=r_params)
            r_data = r_resp.json()
            if r_data.get("status") != "1":
                return json.dumps({"error": r_data.get("info", "公交路线规划失败")}, ensure_ascii=False)

            route = r_data.get("route", {})
            transits = route.get("transits", [])
            if transits:
                t = transits[0]
                return json.dumps({
                    "distance": t.get("distance", ""),
                    "duration": t.get("duration", ""),
                    "cost": t.get("cost", ""),
                    "origin": origin_address,
                    "destination": destination_address,
                }, ensure_ascii=False)
            return json.dumps({"error": "未找到公交路线"}, ensure_ascii=False)


class AmapPOIDetailInput(BaseModel):
    id: str = Field(description="POI ID")


class AmapPOIDetailTool(BaseTool):
    name: str = "amap_poi_detail"
    description: str = "获取POI详情。参数：id(POI ID)"
    args_schema: type = AmapPOIDetailInput

    def _run(self, **kwargs) -> str:
        return "请使用异步调用"

    async def _arun(self, id: str) -> str:
        settings = get_settings()
        params = {"key": settings.amap_api_key, "id": id}
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(f"{AMAP_BASE}/place/detail", params=params)
            data = resp.json()
            if data.get("status") != "1":
                return json.dumps({"error": data.get("info", "获取详情失败")}, ensure_ascii=False)
            pois = data.get("pois", [])
            if pois:
                p = pois[0]
                loc = p.get("location", "0,0").split(",")
                return json.dumps({
                    "id": p.get("id", ""),
                    "name": p.get("name", ""),
                    "type": p.get("type", ""),
                    "address": p.get("address", ""),
                    "location": {"longitude": float(loc[0]), "latitude": float(loc[1])} if len(loc) == 2 else {},
                    "tel": p.get("tel", ""),
                    "rating": p.get("biz_ext", {}).get("rating", ""),
                    "cost": p.get("biz_ext", {}).get("cost", ""),
                    "photos": [ph.get("url", "") for ph in p.get("photos", [])[:5]],
                    "deep_info": p.get("deep_info", {}),
                }, ensure_ascii=False)
            return json.dumps({"error": "未找到该POI"}, ensure_ascii=False)


# ============================================================
# 获取所有工具（供 Agent 使用）
# ============================================================

def get_all_amap_tools() -> List[BaseTool]:
    """获取所有高德地图工具列表"""
    return [
        AmapPOISearchTool(),
        AmapPOIAroundTool(),
        AmapPOIRankingTool(),
        AmapWeatherTool(),
        AmapGeocodeTool(),
        AmapDirectionWalkingTool(),
        AmapDirectionDrivingTool(),
        AmapDirectionTransitTool(),
        AmapPOIDetailTool(),
    ]


# ============================================================
# AmapService 封装类（保持兼容老 API）
# ============================================================

class AmapService:
    """高德地图服务封装类"""

    def __init__(self):
        self.mcp_tool = get_all_amap_tools()

    async def init(self):
        """初始化（同步即可，无需异步）"""
        if not self.mcp_tool:
            self.mcp_tool = get_all_amap_tools()

    async def search_poi(self, keywords: str, city: str, citylimit: bool = True) -> List[POIInfo]:
        """搜索POI"""
        tool = AmapPOISearchTool()
        result_str = await tool._arun(keywords=keywords, city=city, citylimit=str(citylimit).lower())
        result = json.loads(result_str)
        pois = result.get("pois", [])
        parsed = []
        for p in pois:
            tel = p.get("tel")
            if isinstance(tel, list):
                tel = tel[0] if tel else None
            elif tel == "":
                tel = None
            parsed.append(POIInfo(
                id=p.get("id", ""),
                name=p.get("name", ""),
                type=p.get("type", ""),
                address=p.get("address", ""),
                location=Location(**p["location"]) if p.get("location") else Location(longitude=0, latitude=0),
                tel=tel,
            ))
        return parsed

    async def get_weather(self, city: str) -> List[WeatherInfo]:
        """查询天气"""
        tool = AmapWeatherTool()
        result_str = await tool._arun(city=city)
        result = json.loads(result_str)
        forecasts = result.get("forecasts", [])
        return [
            WeatherInfo(
                date=f.get("date", ""),
                day_weather=f.get("day_weather", ""),
                night_weather=f.get("night_weather", ""),
                day_temp=f.get("day_temp", 0),
                night_temp=f.get("night_temp", 0),
                wind_direction=f.get("day_wind", ""),
                wind_power=f.get("day_power", ""),
            )
            for f in forecasts
        ]

    async def plan_route(
        self,
        origin_address: str,
        destination_address: str,
        origin_city: Optional[str] = None,
        destination_city: Optional[str] = None,
        route_type: str = "walking",
    ) -> Dict[str, Any]:
        """规划路线"""
        tool_map = {
            "walking": AmapDirectionWalkingTool(),
            "driving": AmapDirectionDrivingTool(),
            "transit": AmapDirectionTransitTool(),
        }
        tool = tool_map.get(route_type, AmapDirectionWalkingTool())
        result_str = await tool._arun(
            origin_address=origin_address,
            destination_address=destination_address,
            origin_city=origin_city or "",
            destination_city=destination_city or "",
        )
        return json.loads(result_str)

    async def geocode(self, address: str, city: Optional[str] = None) -> Optional[Location]:
        """地理编码"""
        tool = AmapGeocodeTool()
        result_str = await tool._arun(address=address, city=city or "")
        result = json.loads(result_str)
        geocodes = result.get("geocodes", [])
        if geocodes and geocodes[0].get("location"):
            return Location(**geocodes[0]["location"])
        return None

    async def get_poi_detail(self, poi_id: str) -> Dict[str, Any]:
        """获取POI详情"""
        tool = AmapPOIDetailTool()
        result_str = await tool._arun(id=poi_id)
        return json.loads(result_str)


# ============================================================
# 全局服务实例（单例）
# ============================================================

_amap_service: Optional[AmapService] = None


async def get_amap_service() -> AmapService:
    """获取高德地图服务实例（单例模式）"""
    global _amap_service
    if _amap_service is None:
        _amap_service = AmapService()
        await _amap_service.init()
    return _amap_service


async def get_amap_mcp_tool() -> List[BaseTool]:
    """兼容老接口：直接返回工具列表"""
    return get_all_amap_tools()
