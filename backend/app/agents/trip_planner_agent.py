"""多智能体美食探店规划系统"""

from .prompt import RESTAURANT_AGENT_PROMPT, SUPERVISOR_FOOD_PROMPT, WEATHER_AGENT_PROMPT
import json
from typing import List, TypedDict
from ..services.llm_service import get_llm
from ..services.amap_service import get_amap_service, get_all_amap_tools
from ..models.schemas import FoodPlanRequest, FoodPlan, DayFoodPlan, Restaurant, WeatherInfo, Location
from ..config import get_settings
from langgraph.prebuilt import create_react_agent
from langgraph_supervisor import create_supervisor
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage

class MultiAgentTripPlanner:
    """基于LangGraph的多智能体美食探店规划系统"""

    # 定义状态结构：保存对话和任务上下文
    class TripPlannerState(TypedDict):
        request: FoodPlanRequest
        restaurants: str
        weather: str
        plan: str
        messages: List[BaseMessage]

    def __init__(self):
        """初始化多智能体系统"""
        print("🔄 开始初始化多智能体美食探店规划系统...")

        try:
            self.settings = None
            self.llm = None
            self.restaurant_agent = None
            self.weather_agent = None
            self.planner_agent = None
        except Exception as e:
            print(f"❌ 多智能体系统初始化失败: {str(e)}")
            raise

    async def init(self):
        """异步初始化方法"""
        try:
            # 创建共享的MCP工具(只创建一次)
            print("  - 创建共享MCP工具...")
            self.amap_service = await get_amap_service()
            self.amap_tool = self.amap_service.mcp_tool
            self.settings = get_settings()
            self.llm = get_llm()

            # 实例化子Agent
            self.restaurant_agent = create_react_agent(
                model=self.llm,
                tools=self.amap_tool,
                prompt=RESTAURANT_AGENT_PROMPT,
                name="restaurant_expert",
            )
            self.weather_agent = create_react_agent(
                model=self.llm,
                tools=self.amap_tool,
                prompt=WEATHER_AGENT_PROMPT,
                name="weather_expert",
            )
            self.planner_agent = create_supervisor(
                agents=[self.restaurant_agent, self.weather_agent],
                model=self.llm,
                prompt=SUPERVISOR_FOOD_PROMPT,
                name="planner_supervisor",
                output_mode="last_message"
            )

            self.planner_agent = self.planner_agent.compile()
            print("✅ 多智能体美食探店系统初始化完成")

        except Exception as e:
            print(f"❌ 多智能体系统初始化失败: {str(e)}")
            raise

    async def plan_trip(self, request: FoodPlanRequest) -> FoodPlan:
        """
        使用多智能体协作生成美食探店计划

        Args:
            request: 探店请求

        Returns:
            探店计划
        """
        try:
            print(f"\n{'='*60}")
            print(f"🚀 开始多智能体协作规划探店...")
            print(f"地点: {request.location}")
            print(f"日期: {request.start_date} 至 {request.end_date}")
            print(f"天数: {request.explore_days}天")
            print(f"用餐时段: {', '.join(request.meal_period) if request.meal_period else '无'}")
            print(f"口味偏好: {', '.join(request.taste_preferences) if request.taste_preferences else '无'}")
            print(f"{'='*60}\n")

            food_plan = await self._build_planner_query(request)
            final_plan = self._parse_response(food_plan, request)

            print(f"{'='*60}")
            print(f"✅ 探店计划生成完成!")
            print(f"{'='*60}\n")

            return final_plan

        except Exception as e:
            print(f"❌ 生成探店计划失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return self._create_fallback_plan(request)

    def _build_restaurant_query(self, request: FoodPlanRequest) -> str:
        """构建餐厅搜索查询 - 直接包含工具调用"""
        taste = request.taste_preferences[0] if request.taste_preferences else "美食"

        query = (
            f"请使用amap_poi_search工具搜索{request.location}的{taste}相关餐厅。\n"
            f"参数: keywords={taste}, city={request.location}"
        )
        return query

    async def _build_planner_query(self, request: FoodPlanRequest) -> str:
        """
        使用 supervisor 多智能体系统自动生成探店计划
        """
        if self.planner_agent is None:
            raise RuntimeError("请先运行 await init() 初始化")

        restaurant_query = self._build_restaurant_query(request)

        query = f"""你是一个美食探店规划协调专家，你可以指挥两个子智能体：
        - 餐厅搜索专家：负责根据地点、口味偏好和用餐时段搜索合适的餐厅。
        - 天气查询专家：负责查询该地点的天气，为用餐出行提供参考。

        请协调它们完成以下任务：
        1. {restaurant_query}；
        2. 查询当地未来{request.explore_days}天的天气；
        3. 综合所有结果，规划出{request.explore_days}天的探店计划，每天按用餐时段推荐餐厅；
        4. 输出完整 JSON 格式结果（含餐厅坐标、人均消费、评分等信息）。

        **基本信息:**
        - 探店地点: {request.location}
        - 日期: {request.start_date} 至 {request.end_date}
        - 探店天数: {request.explore_days}天
        - 用餐时段: {', '.join(request.meal_period) if request.meal_period else '午餐, 晚餐'}
        - 口味偏好: {', '.join(request.taste_preferences) if request.taste_preferences else '无特别偏好'}
"""

        if request.budget_per_person:
            query += f"        - 人均预算: {request.budget_per_person}元\n"

        query += """
        **要求:**
        1. 每天为每个用餐时段推荐1-2家餐厅
        2. 同一时段有多家餐厅时，口味和风格应有差异
        3. 考虑餐厅之间的距离，避免同天推荐过于分散的餐厅
        4. 注意用餐时段与实际营业时间的匹配
        5. 返回完整的JSON格式数据
        6. 餐厅的经纬度坐标要真实准确
        """
        if request.free_text_input:
            query += f"\n**额外要求:** {request.free_text_input}"

        config = {
            "configurable": {
                "verbose": True,
                "thread_id": 2,
            }
        }
        print("\n📋 启动多智能体协作生成探店计划...\n")
        # 🧠 用于存储最终planner输出
        final_output = None
        async for chunk in self.planner_agent.astream(
                {"messages": [HumanMessage(content=query)]},
                stream_mode=["values"],
                config=config
        ):
            if "messages" in chunk[1]:
                message = chunk[1]["messages"][-1]
                role = message.__class__.__name__
                content = message.content
                print(f"[{role}] {content[:]}...\n")
                final_output = content  # 🔥 保留最后一次AI输出

        return final_output

    def _parse_response(self, response: str, request: FoodPlanRequest) -> FoodPlan:
        """
        解析Agent响应

        Args:
            response: Agent响应文本
            request: 原始请求

        Returns:
            探店计划
        """
        try:
            # 尝试从响应中提取JSON
            # 查找JSON代码块
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
            elif "```" in response:
                json_start = response.find("```") + 3
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
            elif "{" in response and "}" in response:
                # 直接查找JSON对象
                json_start = response.find("{")
                json_end = response.rfind("}") + 1
                json_str = response[json_start:json_end]
            else:
                raise ValueError("响应中未找到JSON数据")

            # 解析JSON
            data = json.loads(json_str)

            # 转换为FoodPlan对象
            food_plan = FoodPlan(**data)

            return food_plan

        except Exception as e:
            print(f"⚠️  解析响应失败: {str(e)}")
            print(f"   将使用备用方案生成计划")
            return self._create_fallback_plan(request)

    def _create_fallback_plan(self, request: FoodPlanRequest) -> FoodPlan:
        """创建备用探店计划(当Agent失败时)"""
        from datetime import timedelta

        # start_date 是 date 类型，转换为字符串
        start_date_str = request.start_date.isoformat() if hasattr(request.start_date, 'isoformat') else str(request.start_date)
        end_date_str = request.end_date.isoformat() if hasattr(request.end_date, 'isoformat') else str(request.end_date)

        # 准备用餐时段
        periods = request.meal_period if request.meal_period else ["午餐", "晚餐"]
        tastes = request.taste_preferences if request.taste_preferences else ["当地美食"]

        # 创建每日探店计划
        days = []
        for i in range(request.explore_days):
            day_date = request.start_date + timedelta(days=i) if hasattr(request.start_date, '__add__') else request.start_date

            # 为每个用餐时段创建餐厅
            restaurants = []
            for j, period in enumerate(periods):
                taste = tastes[j % len(tastes)]
                restaurants.append(Restaurant(
                    name=f"{request.location}{taste}推荐餐厅{j+1}",
                    address=f"{request.location}市区",
                    location=Location(
                        longitude=104.065735 + i * 0.01 + j * 0.005,
                        latitude=30.659462 + i * 0.01 + j * 0.005
                    ),
                    meal_period=period,
                    taste_tag=taste,
                    description=f"这是{request.location}的{taste}推荐餐厅，适合{period}用餐",
                    estimated_cost="50-100元",
                    rating="4.0"
                ))

            day_plan = DayFoodPlan(
                date=day_date.isoformat() if hasattr(day_date, 'isoformat') else str(day_date),
                day_index=i,
                description=f"第{i+1}天探店：{request.location}{'/'.join(tastes[:2])}之旅",
                restaurants=restaurants
            )
            days.append(day_plan)

        return FoodPlan(
            location=request.location,
            start_date=start_date_str,
            end_date=end_date_str,
            meal_periods=periods,
            taste_preferences=tastes,
            days=days,
            weather_info=None,
            overall_suggestions=f"这是为您规划的{request.location}{request.explore_days}日美食探店行程，建议提前查看各餐厅的营业时间和排队情况。"
        )


# 全局多智能体系统实例
_food_planner = None


async def get_trip_planner_agent() -> MultiAgentTripPlanner:
    """获取多智能体美食探店规划系统实例(单例模式)"""
    global _food_planner

    if _food_planner is None:
        _food_planner = MultiAgentTripPlanner()
        await _food_planner.init()

    return _food_planner
