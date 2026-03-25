from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.storage import (
    ItineraryHistoryResponse,
    RecommendationHistoryResponse,
    StoredTravelerProfile,
    TravelStore,
    VisitedCitiesResponse,
    VisitedCitiesUpdateRequest,
    get_travel_store,
)

router = APIRouter(prefix="/api", tags=["travel-data"])


@router.get("/visited-cities", response_model=VisitedCitiesResponse)
async def get_visited_cities(store: TravelStore = Depends(get_travel_store)) -> VisitedCitiesResponse:
    return VisitedCitiesResponse(visited_cities=store.list_visited_cities())


@router.put("/visited-cities", response_model=VisitedCitiesResponse)
async def replace_visited_cities(
    payload: VisitedCitiesUpdateRequest,
    store: TravelStore = Depends(get_travel_store),
) -> VisitedCitiesResponse:
    visited_cities = store.replace_visited_cities(payload.visited_cities)
    return VisitedCitiesResponse(visited_cities=visited_cities)


@router.get("/profile/latest", response_model=StoredTravelerProfile)
async def get_latest_profile(store: TravelStore = Depends(get_travel_store)) -> StoredTravelerProfile:
    profile = store.get_latest_traveler_profile()
    if profile is None:
        raise HTTPException(status_code=404, detail="当前还没有可用的旅行画像记录。")
    return profile


@router.get("/recommendations/history", response_model=RecommendationHistoryResponse)
async def get_recommendation_history(
    limit: int = Query(default=20, ge=1, le=100),
    store: TravelStore = Depends(get_travel_store),
) -> RecommendationHistoryResponse:
    return RecommendationHistoryResponse(runs=store.list_recommendation_runs(limit=limit))


@router.get("/itineraries/history", response_model=ItineraryHistoryResponse)
async def get_itinerary_history(
    limit: int = Query(default=20, ge=1, le=100),
    store: TravelStore = Depends(get_travel_store),
) -> ItineraryHistoryResponse:
    return ItineraryHistoryResponse(runs=store.list_itinerary_runs(limit=limit))
