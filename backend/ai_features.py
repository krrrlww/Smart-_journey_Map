from __future__ import annotations

import json
import os
from typing import List, Optional, TypeVar

import httpx
from backend.storage import get_travel_store
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from openai import OpenAI
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api", tags=["ai-phase1"])

load_dotenv()

T = TypeVar("T", bound=BaseModel)


def get_siliconflow_api_key() -> Optional[str]:
    return os.getenv("SILICONFLOW_API_KEY")


def get_siliconflow_api_base_url() -> str:
    return os.getenv("SILICONFLOW_API_BASE_URL", "https://api.siliconflow.cn/v1")


def get_siliconflow_model() -> str:
    return os.getenv("SILICONFLOW_MODEL", "Qwen/Qwen2.5-72B-Instruct")


def normalize_visited_cities(visited_cities: List[str]) -> List[str]:
    normalized: List[str] = []
    seen: set[str] = set()
    for city in visited_cities:
        item = city.strip()
        if not item or item in seen:
            continue
        seen.add(item)
        normalized.append(item)
    return normalized


class TagScore(BaseModel):
    name: str = Field(description="偏好或风格标签名")
    score: int = Field(ge=1, le=10, description="1-10 分")
    evidence: str = Field(description="一句中文解释")


class TravelerProfileRequest(BaseModel):
    visited_cities: List[str]


class TravelerProfileResponse(BaseModel):
    summary: str
    interests: List[TagScore]
    style_traits: List[TagScore]
    blind_spots: List[str]
    suggested_directions: List[str]


class RecommendationRequest(BaseModel):
    visited_cities: List[str]
    top_k: int = Field(default=4, ge=3, le=8)


class RecommendationCard(BaseModel):
    city: str
    province: str
    match_score: int = Field(ge=0, le=100)
    reason: str
    best_season: str
    suggested_days: int = Field(ge=1, le=10)
    budget_level: str
    highlights: List[str]


class RecommendationResponse(BaseModel):
    summary: str
    recommendations: List[RecommendationCard]


class ItineraryRequest(BaseModel):
    visited_cities: List[str]
    departure_city: str
    trip_length_days: int = Field(ge=2, le=14)
    budget_level: str = Field(default="中等")
    season: str = Field(default="全年")
    travel_style: str = Field(default="平衡型")
    constraints: List[str] = Field(default_factory=list)


class ItineraryDay(BaseModel):
    day: int
    city: str
    theme: str
    plan: List[str]
    stay_area: str
    transport_hint: str


class ItineraryResponse(BaseModel):
    title: str
    overview: str
    best_for: str
    estimated_budget: str
    route_cities: List[str]
    days: List[ItineraryDay]


def _build_client() -> OpenAI:
    return OpenAI(
        api_key=get_siliconflow_api_key(),
        base_url=get_siliconflow_api_base_url(),
        timeout=50.0,
        http_client=httpx.Client(timeout=50.0, trust_env=False),
    )


def _extract_json_block(content: str) -> str:
    content = content.strip()
    if content.startswith("{") and content.endswith("}"):
        return content

    fenced_start = content.find("{")
    fenced_end = content.rfind("}")
    if fenced_start == -1 or fenced_end == -1 or fenced_end <= fenced_start:
        raise ValueError("模型未返回有效 JSON。")
    return content[fenced_start:fenced_end + 1]


def _call_structured(model_cls: type[T], user_prompt: str) -> T:
    if not get_siliconflow_api_key():
        raise HTTPException(
            status_code=500,
            detail="服务器未配置 SiliconFlow API 密钥，请先在 .env 中设置 SILICONFLOW_API_KEY。",
        )

    response_schema = model_cls.model_json_schema()
    system_prompt = (
        "你是一个中文旅行产品 AI。"
        "你必须只输出一个 JSON 对象，不要输出 markdown、解释、代码块或额外说明。"
        "输出 JSON 必须满足这个 schema："
        f"{json.dumps(response_schema, ensure_ascii=False)}"
    )

    client = _build_client()
    completion = client.chat.completions.create(
        model=get_siliconflow_model(),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.6,
        stream=False,
    )
    if not completion.choices or not completion.choices[0].message:
        raise ValueError("模型未返回内容。")

    content = completion.choices[0].message.content or ""
    return model_cls.model_validate_json(_extract_json_block(content))


def build_profile_prompt(visited_cities: List[str]) -> str:
    city_list = "、".join(visited_cities)
    return f"""请根据用户已去过的中国城市，生成一份结构化旅行画像。

已去城市：{city_list}

要求：
1. summary 用 2-3 句中文总结用户旅行风格。
2. interests 给出 4-6 个兴趣标签，名称必须是中文，分值 1-10。
3. style_traits 给出 3-5 个旅行方式标签，分值 1-10。
4. blind_spots 给出 3 个明显还没充分探索的方向。
5. suggested_directions 给出 3 个后续探索建议。
6. 必须只输出符合 schema 的 JSON。"""


def build_recommendation_prompt(visited_cities: List[str], top_k: int) -> str:
    city_list = "、".join(visited_cities)
    return f"""请根据用户已去城市生成结构化推荐。

已去城市：{city_list}
推荐数量：{top_k}

要求：
1. summary 用 2 句中文说明总体推荐逻辑。
2. recommendations 只保留 {top_k} 个城市。
3. match_score 为 0-100。
4. highlights 为 2-4 个简短中文亮点。
5. suggested_days 填整数。
6. 所有字段必须完整，且只输出 JSON。"""


def build_itinerary_prompt(payload: ItineraryRequest) -> str:
    visited = "、".join(payload.visited_cities)
    constraints = "、".join(payload.constraints) if payload.constraints else "无特别限制"
    return f"""请为用户生成一个结构化旅行计划。

已去城市：{visited}
出发地：{payload.departure_city}
行程天数：{payload.trip_length_days}
预算：{payload.budget_level}
季节：{payload.season}
旅行风格：{payload.travel_style}
限制条件：{constraints}

要求：
1. 输出一个 {payload.trip_length_days} 天的中文行程。
2. route_cities 体现整条线路涉及的城市。
3. days 数组长度必须等于 {payload.trip_length_days}。
4. 每天 plan 提供 3-5 条行动建议。
5. estimated_budget 用中文区间描述。
6. 只输出 JSON。"""


@router.post("/profile/refresh", response_model=TravelerProfileResponse)
async def refresh_profile(payload: TravelerProfileRequest) -> TravelerProfileResponse:
    visited_cities = normalize_visited_cities(payload.visited_cities)
    if not visited_cities:
        raise HTTPException(status_code=400, detail="请至少提供一个已游览城市。")

    try:
        response = _call_structured(TravelerProfileResponse, build_profile_prompt(visited_cities))
        get_travel_store().save_traveler_profile(
            summary=response.summary,
            payload=response.model_dump(),
        )
        return response
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"旅行画像生成失败：{exc}") from exc


@router.post("/recommendations/generate", response_model=RecommendationResponse)
async def generate_recommendations(payload: RecommendationRequest) -> RecommendationResponse:
    visited_cities = normalize_visited_cities(payload.visited_cities)
    if not visited_cities:
        raise HTTPException(status_code=400, detail="请至少提供一个已游览城市。")

    try:
        response = _call_structured(
            RecommendationResponse,
            build_recommendation_prompt(visited_cities, payload.top_k),
        )
        get_travel_store().save_recommendation_run(
            input_cities=visited_cities,
            payload=response.model_dump(),
        )
        return response
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"结构化推荐生成失败：{exc}") from exc


@router.post("/itineraries/generate", response_model=ItineraryResponse)
async def generate_itinerary(payload: ItineraryRequest) -> ItineraryResponse:
    visited_cities = normalize_visited_cities(payload.visited_cities)
    if not visited_cities:
        raise HTTPException(status_code=400, detail="请至少提供一个已游览城市。")

    try:
        request = payload.model_copy(update={"visited_cities": visited_cities})
        response = _call_structured(ItineraryResponse, build_itinerary_prompt(request))
        get_travel_store().save_itinerary_run(
            input_payload=request.model_dump(),
            payload=response.model_dump(),
        )
        return response
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"行程生成失败：{exc}") from exc
