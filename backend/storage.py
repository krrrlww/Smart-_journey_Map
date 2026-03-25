from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Optional

from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "smartjourneymap.db"


class VisitedCityRecord(BaseModel):
    city_name: str
    province_name: str
    visited_at: Optional[str] = None
    source: str = "manual"


class VisitedCitiesResponse(BaseModel):
    visited_cities: list[VisitedCityRecord]


class VisitedCitiesUpdateRequest(BaseModel):
    visited_cities: list[VisitedCityRecord] = Field(default_factory=list)


class StoredTravelerProfile(BaseModel):
    id: int
    summary: str
    payload: dict[str, Any]
    created_at: str


class StoredRecommendationRun(BaseModel):
    id: int
    input_cities: list[str]
    payload: dict[str, Any]
    created_at: str


class StoredItineraryRun(BaseModel):
    id: int
    input_payload: dict[str, Any]
    payload: dict[str, Any]
    created_at: str


class RecommendationHistoryResponse(BaseModel):
    runs: list[StoredRecommendationRun]


class ItineraryHistoryResponse(BaseModel):
    runs: list[StoredItineraryRun]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_database() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    with sqlite_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS visited_places (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT NOT NULL,
                province_name TEXT NOT NULL,
                visited_at TEXT,
                source TEXT NOT NULL DEFAULT 'manual',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS traveler_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                summary TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS recommendation_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                input_cities_json TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS itinerary_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                input_payload_json TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


@contextmanager
def sqlite_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


class TravelStore:
    def list_visited_cities(self) -> list[VisitedCityRecord]:
        with sqlite_connection() as connection:
            rows = connection.execute(
                """
                SELECT city_name, province_name, visited_at, source
                FROM visited_places
                ORDER BY province_name ASC, city_name ASC
                """
            ).fetchall()
        return [VisitedCityRecord.model_validate(dict(row)) for row in rows]

    def replace_visited_cities(self, visited_cities: list[VisitedCityRecord]) -> list[VisitedCityRecord]:
        created_at = utc_now_iso()
        with sqlite_connection() as connection:
            connection.execute("DELETE FROM visited_places")
            connection.executemany(
                """
                INSERT INTO visited_places (city_name, province_name, visited_at, source, created_at)
                VALUES (:city_name, :province_name, :visited_at, :source, :created_at)
                """,
                [
                    {
                        "city_name": item.city_name,
                        "province_name": item.province_name,
                        "visited_at": item.visited_at,
                        "source": item.source,
                        "created_at": created_at,
                    }
                    for item in visited_cities
                ],
            )
        return self.list_visited_cities()

    def save_traveler_profile(self, summary: str, payload: dict[str, Any]) -> StoredTravelerProfile:
        created_at = utc_now_iso()
        with sqlite_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO traveler_profiles (summary, payload_json, created_at)
                VALUES (?, ?, ?)
                """,
                (summary, json.dumps(payload, ensure_ascii=False), created_at),
            )
            profile_id = int(cursor.lastrowid)
        return StoredTravelerProfile(
            id=profile_id,
            summary=summary,
            payload=payload,
            created_at=created_at,
        )

    def get_latest_traveler_profile(self) -> Optional[StoredTravelerProfile]:
        with sqlite_connection() as connection:
            row = connection.execute(
                """
                SELECT id, summary, payload_json, created_at
                FROM traveler_profiles
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()
        if row is None:
            return None
        return StoredTravelerProfile(
            id=int(row["id"]),
            summary=str(row["summary"]),
            payload=json.loads(str(row["payload_json"])),
            created_at=str(row["created_at"]),
        )

    def save_recommendation_run(
        self,
        input_cities: list[str],
        payload: dict[str, Any],
    ) -> StoredRecommendationRun:
        created_at = utc_now_iso()
        with sqlite_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO recommendation_runs (input_cities_json, payload_json, created_at)
                VALUES (?, ?, ?)
                """,
                (
                    json.dumps(input_cities, ensure_ascii=False),
                    json.dumps(payload, ensure_ascii=False),
                    created_at,
                ),
            )
            run_id = int(cursor.lastrowid)
        return StoredRecommendationRun(
            id=run_id,
            input_cities=input_cities,
            payload=payload,
            created_at=created_at,
        )

    def list_recommendation_runs(self, limit: int = 20) -> list[StoredRecommendationRun]:
        with sqlite_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, input_cities_json, payload_json, created_at
                FROM recommendation_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            StoredRecommendationRun(
                id=int(row["id"]),
                input_cities=json.loads(str(row["input_cities_json"])),
                payload=json.loads(str(row["payload_json"])),
                created_at=str(row["created_at"]),
            )
            for row in rows
        ]

    def save_itinerary_run(
        self,
        input_payload: dict[str, Any],
        payload: dict[str, Any],
    ) -> StoredItineraryRun:
        created_at = utc_now_iso()
        with sqlite_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO itinerary_runs (input_payload_json, payload_json, created_at)
                VALUES (?, ?, ?)
                """,
                (
                    json.dumps(input_payload, ensure_ascii=False),
                    json.dumps(payload, ensure_ascii=False),
                    created_at,
                ),
            )
            run_id = int(cursor.lastrowid)
        return StoredItineraryRun(
            id=run_id,
            input_payload=input_payload,
            payload=payload,
            created_at=created_at,
        )

    def list_itinerary_runs(self, limit: int = 20) -> list[StoredItineraryRun]:
        with sqlite_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, input_payload_json, payload_json, created_at
                FROM itinerary_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            StoredItineraryRun(
                id=int(row["id"]),
                input_payload=json.loads(str(row["input_payload_json"])),
                payload=json.loads(str(row["payload_json"])),
                created_at=str(row["created_at"]),
            )
            for row in rows
        ]


_STORE = TravelStore()


def get_travel_store() -> TravelStore:
    return _STORE
