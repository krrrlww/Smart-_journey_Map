from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import backend.ai_features as ai_features
import backend.storage as storage
from backend.main import app


def fake_call(model_cls, user_prompt):
    if model_cls is ai_features.TravelerProfileResponse:
        return ai_features.TravelerProfileResponse(
            summary="测试画像",
            interests=[
                ai_features.TagScore(name="自然", score=8, evidence="多次访问山水城市"),
            ],
            style_traits=[
                ai_features.TagScore(name="慢节奏", score=7, evidence="偏好多日停留"),
            ],
            blind_spots=["东北"],
            suggested_directions=["尝试冬季旅行"],
        )

    if model_cls is ai_features.RecommendationResponse:
        return ai_features.RecommendationResponse(
            summary="测试推荐",
            recommendations=[
                ai_features.RecommendationCard(
                    city="泉州",
                    province="福建省",
                    match_score=88,
                    reason="适合慢游",
                    best_season="秋季",
                    suggested_days=3,
                    budget_level="中等",
                    highlights=["古城", "闽南文化"],
                )
            ],
        )

    return ai_features.ItineraryResponse(
        title="测试行程",
        overview="测试总览",
        best_for="自然偏好用户",
        estimated_budget="3000-4000",
        route_cities=["泉州"],
        days=[
            ai_features.ItineraryDay(
                day=1,
                city="泉州",
                theme="老城漫游",
                plan=["西街", "开元寺", "古城夜游"],
                stay_area="古城周边",
                transport_hint="高铁优先",
            )
        ],
    )


def assert_ok(response, expected_status=200):
    assert response.status_code == expected_status, response.text


def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        storage.DATA_DIR = Path(temp_dir)
        storage.DB_PATH = Path(temp_dir) / "smartjourneymap-smoke.db"
        storage.init_database()

        ai_features._call_structured = fake_call

        client = TestClient(app)

        assert_ok(client.get("/health"))
        assert_ok(client.get("/api/config"))

        visited_payload = {
            "visited_cities": [
                {
                    "city_name": "大理市",
                    "province_name": "云南省",
                    "visited_at": "2025-10-03",
                    "source": "manual",
                },
                {
                    "city_name": "成都市",
                    "province_name": "四川省",
                    "source": "manual",
                },
            ]
        }

        assert_ok(client.put("/api/visited-cities", json=visited_payload))
        assert_ok(client.get("/api/visited-cities"))

        assert_ok(client.post("/api/profile/refresh", json={"visited_cities": ["云南省-大理市"]}))
        assert_ok(
            client.post(
                "/api/recommendations/generate",
                json={"visited_cities": ["云南省-大理市"], "top_k": 3},
            )
        )
        assert_ok(
            client.post(
                "/api/itineraries/generate",
                json={
                    "visited_cities": ["云南省-大理市"],
                    "departure_city": "上海",
                    "trip_length_days": 2,
                    "budget_level": "中等",
                    "season": "春季",
                    "travel_style": "平衡型",
                    "constraints": [],
                },
            )
        )

        assert_ok(client.get("/api/profile/latest"))
        assert_ok(client.get("/api/recommendations/history"))
        assert_ok(client.get("/api/itineraries/history"))

        print("Smoke test passed.")


if __name__ == "__main__":
    main()
