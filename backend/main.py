from __future__ import annotations

"""
足迹寻旅·中国 后端服务

功能：
- 提供 /api/analyze 接口，接收前端传来的已游览城市列表
- 调用 SiliconFlow Chat API 进行偏好分析与目的地推荐
- 缓存前端依赖的地图与城市数据，降低对外网资源的直接依赖
- 处理网络异常、密钥缺失等错误场景，并返回友好中文错误信息
"""

import asyncio
import json
import logging
import os
from pathlib import Path
from typing import List, Optional

import httpx
from backend.ai_features import router as ai_phase1_router
from backend.storage import init_database
from backend.storage_api import router as storage_router
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)
from pydantic import BaseModel

logger = logging.getLogger("smartjourneymap.backend")
if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

CITY_INFO_REMOTE_URL = "https://raw.githubusercontent.com/zhChuXiao/ChinaGeoJson/master/info.json"
CHINA_MAP_REMOTE_URL = "https://cdn.jsdelivr.net/npm/echarts@4.9.0/map/json/china-cities.json"
CHINA_OUTLINE_REMOTE_URL = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"


def get_siliconflow_api_key() -> Optional[str]:
    return os.getenv("SILICONFLOW_API_KEY")


def get_siliconflow_api_base_url() -> str:
    return os.getenv("SILICONFLOW_API_BASE_URL", "https://api.siliconflow.cn/v1")


def get_siliconflow_model() -> str:
    return os.getenv("SILICONFLOW_MODEL", "Qwen/Qwen2.5-72B-Instruct")


class AnalyzeRequest(BaseModel):
    visited_cities: List[str]


class AnalyzeResponse(BaseModel):
    result: str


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


def build_analysis_prompt(visited_cities: List[str]) -> str:
    city_list_str = "、".join(visited_cities)
    return f"""用户已游览过中国的以下城市：{city_list_str}。
请完成两个任务：
1. 精准分析用户的旅游偏好（仅限：自然风光、人文历史、都市休闲、民族风情、边境体验、海滨度假、山野徒步）；
2. 推荐3-5个用户未去过、匹配度最高的城市（精确到市，标注省份），每个推荐附带简短匹配理由和特色。
要求：语言简洁友好，纯中文输出，分点清晰，无多余格式。
"""


def call_siliconflow_chat(prompt: str) -> str:
    client = OpenAI(
        api_key=get_siliconflow_api_key(),
        base_url=get_siliconflow_api_base_url(),
        timeout=40.0,
        http_client=httpx.Client(timeout=40.0, trust_env=False),
    )
    completion = client.chat.completions.create(
        model=get_siliconflow_model(),
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
        stream=False,
    )
    if not completion.choices:
        raise ValueError("SiliconFlow API 返回内容为空。")

    message = completion.choices[0].message
    result_text = message.content if message else None
    if not result_text:
        raise ValueError("SiliconFlow API 未返回有效文本内容。")

    return result_text


async def load_cached_json(cache_name: str, remote_url: str) -> dict:
    cache_path = CACHE_DIR / cache_name
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))

    try:
        async with httpx.AsyncClient(timeout=20.0, trust_env=False) as client:
            response = await client.get(remote_url)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"远程资源拉取失败：{remote_url}，请检查网络连接。错误详情：{exc}",
        ) from exc

    cache_path.write_text(response.text, encoding="utf-8")
    return response.json()


app = FastAPI(title="足迹寻旅·中国 后端服务", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(ai_phase1_router)
app.include_router(storage_router)


@app.on_event("startup")
async def startup_event() -> None:
    init_database()


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}


@app.get("/api/config")
async def get_runtime_config() -> dict:
    return {
        "asset_endpoints": {
            "city_info": "/api/assets/city-info",
            "china_map": "/api/assets/china-map",
            "china_outline": "/api/assets/china-outline",
        },
        "analysis_model": get_siliconflow_model(),
    }


@app.get("/api/assets/city-info")
async def get_city_info() -> dict:
    return await load_cached_json("city-info.json", CITY_INFO_REMOTE_URL)


@app.get("/api/assets/china-map")
async def get_china_map() -> dict:
    return await load_cached_json("china-map.json", CHINA_MAP_REMOTE_URL)


@app.get("/api/assets/china-outline")
async def get_china_outline() -> dict:
    return await load_cached_json("china-outline.json", CHINA_OUTLINE_REMOTE_URL)


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_travel_preferences(payload: AnalyzeRequest) -> AnalyzeResponse:
    visited_cities = normalize_visited_cities(payload.visited_cities)
    if not visited_cities:
        raise HTTPException(status_code=400, detail="请至少提供一个已游览城市。")

    logger.info("收到 AI 分析请求，城市数量=%s", len(visited_cities))

    if not get_siliconflow_api_key():
        raise HTTPException(
            status_code=500,
            detail="服务器未配置 SiliconFlow API 密钥，请先在 .env 中设置 SILICONFLOW_API_KEY。",
        )

    prompt = build_analysis_prompt(visited_cities)

    last_error: Optional[Exception] = None
    for attempt in range(3):
        try:
            logger.info(
                "准备请求 SiliconFlow，attempt=%s, base_url=%s, model=%s",
                attempt + 1,
                get_siliconflow_api_base_url(),
                get_siliconflow_model(),
            )
            result_text = await asyncio.to_thread(call_siliconflow_chat, prompt)
            logger.info("SiliconFlow 响应完成，attempt=%s", attempt + 1)
            return AnalyzeResponse(result=result_text)
        except AuthenticationError as exc:
            raise HTTPException(
                status_code=502,
                detail="SiliconFlow API 鉴权失败，请检查 .env 中的 SILICONFLOW_API_KEY 是否正确且仍然有效。",
            ) from exc
        except RateLimitError as exc:
            raise HTTPException(
                status_code=502,
                detail="SiliconFlow API 当前限流或请求过于频繁，请稍后重试。",
            ) from exc
        except APIConnectionError as exc:
            last_error = exc
            logger.warning("请求 SiliconFlow 失败，attempt=%s, error=%s", attempt + 1, exc)
        except APIStatusError as exc:
            last_error = exc
            if exc.status_code and exc.status_code < 500:
                short_text = str(exc)[:200]
                raise HTTPException(
                    status_code=502,
                    detail=f"SiliconFlow API 返回错误（HTTP {exc.status_code}）：{short_text}",
                ) from exc
            logger.warning("SiliconFlow 上游错误，attempt=%s, error=%s", attempt + 1, exc)
        except ValueError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            last_error = exc
            logger.warning("请求 SiliconFlow 未知异常，attempt=%s, error=%s", attempt + 1, exc)

        if attempt < 2:
            await asyncio.sleep(1.2 * (attempt + 1))

    raise HTTPException(
        status_code=502,
        detail=f"无法连接 SiliconFlow API，请检查服务器网络。错误详情：{last_error}",
    )


if __name__ == "__main__":
    import uvicorn

    backend_port = int(os.getenv("BACKEND_PORT", "18080"))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=backend_port, reload=True)
