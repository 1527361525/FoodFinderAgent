"""美食探店规划API路由"""

from fastapi import APIRouter, HTTPException
from ...models.schemas import (
    FoodPlanRequest,
    FoodPlanResponse,
    ErrorResponse
)
from ...agents.trip_planner_agent import get_trip_planner_agent

router = APIRouter(prefix="/trip", tags=["美食探店规划"])


@router.post(
    "/plan",
    response_model=FoodPlanResponse,
    summary="生成探店计划",
    description="根据用户输入的美食需求，生成详细的探店计划"
)
async def plan_trip(request: FoodPlanRequest):
    """
    生成探店计划

    Args:
        request: 探店请求参数

    Returns:
        探店计划响应
    """
    try:
        print(f"\n{'='*60}")
        print(f"📥 收到探店规划请求:")
        print(f"   地点: {request.location}")
        print(f"   日期: {request.start_date} - {request.end_date}")
        print(f"   天数: {request.explore_days}")
        print(f"   用餐时段: {', '.join(request.meal_period) if request.meal_period else '无'}")
        print(f"   口味偏好: {', '.join(request.taste_preferences) if request.taste_preferences else '无'}")
        print(f"{'='*60}\n")

        # 获取Agent实例
        print("🔄 获取多智能体系统实例...")
        agent = await get_trip_planner_agent()

        # 生成探店计划
        print("🚀 开始生成探店计划...")
        food_plan = await agent.plan_trip(request)

        print("✅ 探店计划生成成功,准备返回响应\n")

        return FoodPlanResponse(
            success=True,
            message="探店计划生成成功",
            data=food_plan
        )

    except Exception as e:
        print(f"❌ 生成探店计划失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"生成探店计划失败: {str(e)}"
        )


@router.get(
    "/health",
    summary="健康检查",
    description="检查探店规划服务是否正常"
)
async def health_check():
    """健康检查"""
    try:
        return {
            "status": "healthy",
            "service": "food-planner"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"服务不可用: {str(e)}"
        )
