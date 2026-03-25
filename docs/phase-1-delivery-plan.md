# SmartJourneyMap Phase 1 Delivery Plan

## 1. Goal

Phase 1 should turn the current project from:

- map-based footprint collection
- one-shot AI analysis
- one-shot city recommendation

into a usable **AI travel assistant** with four concrete additions:

1. persistent traveler profile
2. structured recommendation cards
3. basic itinerary generator
4. server-side persistence layer

This phase should optimize for **shipping**, not for a full rewrite.

## 2. Delivery Strategy

Do **not** start Phase 1 with a frontend framework migration.

The current codebase is still:

- `frontend/index.html`
- `backend/main.py`

So the practical Phase 1 approach is:

1. keep the current FastAPI backend
2. keep the current static frontend entry
3. extract frontend logic into smaller JS modules only if needed
4. add a lightweight database and structured APIs first

This keeps the team moving without blocking on React/Vite refactors.

## 3. Phase 1 Scope

### 3.1 Traveler Profile

Add a persistent, structured profile derived from visited places and AI analysis.

Minimum output:

- interest scores
  - nature
  - culture
  - food
  - city_leisure
  - border_experience
  - hiking
  - seaside
- behavior scores
  - budget_sensitivity
  - pace
  - comfort_vs_exploration
  - solo_vs_social
  - short_trip_vs_long_route
- summary text
- missing region hints
- updated_at timestamp

### 3.2 Recommendation Cards

Upgrade recommendation output from free-form text to structured objects.

Each recommendation should include:

- `city_name`
- `province_name`
- `match_score`
- `match_reasons`
- `best_season`
- `stay_days`
- `budget_band`
- `highlights`
- `difference_from_visited`

### 3.3 Basic Itinerary Generator

Support one practical planning scenario first:

- departure city
- trip length
- budget range
- preferred themes

Output:

- trip title
- target city or route
- daily itinerary list
- transport suggestion
- stay-area suggestion
- notes

### 3.4 Persistence Layer

Move key state out of browser-only storage.

Persist:

- visited city records
- traveler profile snapshots
- recommendation history
- itinerary generation history

## 4. Suggested Module Boundaries

## 4.1 Frontend

Keep one page for now, but split responsibilities conceptually:

- map workspace
  - mark visited cities
  - city search
  - coverage stats
- profile panel
  - render structured traveler profile
  - show region gaps and preference tags
- recommendation panel
  - render recommendation cards
  - support refresh/save
- itinerary panel
  - collect planning inputs
  - render generated itinerary

## 4.2 Backend

Stay on one FastAPI service in Phase 1, but separate logic by module:

- `profile`
  - generate and fetch traveler profile
- `recommendation`
  - generate structured destination recommendations
- `planner`
  - generate structured itinerary plans
- `travel_data`
  - visited city persistence
  - history queries

## 5. API Boundary Proposal

## 5.1 Travel Data

### `GET /api/visited-cities`

Response:

```json
{
  "visited_cities": [
    {
      "city_name": "大理市",
      "province_name": "云南省",
      "visited_at": "2025-10-03",
      "source": "manual"
    }
  ]
}
```

### `PUT /api/visited-cities`

Request:

```json
{
  "visited_cities": [
    {
      "city_name": "大理市",
      "province_name": "云南省",
      "visited_at": "2025-10-03",
      "source": "manual"
    }
  ]
}
```

## 5.2 Traveler Profile

### `POST /api/profile/generate`

Request:

```json
{
  "visited_cities": ["云南省-大理市", "四川省-成都市"]
}
```

Response:

```json
{
  "profile": {
    "summary": "偏好自然风光与城市休闲的平衡型旅行者",
    "interest_scores": {
      "nature": 0.86,
      "culture": 0.61,
      "food": 0.72,
      "city_leisure": 0.58,
      "border_experience": 0.34,
      "hiking": 0.67,
      "seaside": 0.22
    },
    "behavior_scores": {
      "budget_sensitivity": 0.48,
      "pace": 0.57,
      "comfort_vs_exploration": 0.64,
      "solo_vs_social": 0.42,
      "short_trip_vs_long_route": 0.51
    },
    "missing_regions": ["东北", "西北"],
    "updated_at": "2026-03-17T14:30:00Z"
  }
}
```

### `GET /api/profile/latest`

Return latest stored profile.

## 5.3 Recommendations

### `POST /api/recommendations/generate`

Request:

```json
{
  "visited_cities": ["云南省-大理市", "四川省-成都市"],
  "limit": 4
}
```

Response:

```json
{
  "recommendations": [
    {
      "city_name": "泉州市",
      "province_name": "福建省",
      "match_score": 0.84,
      "match_reasons": ["人文密度高", "适合慢节奏城市漫游"],
      "best_season": "10-12月",
      "stay_days": 3,
      "budget_band": "medium",
      "highlights": ["古城街巷", "闽南文化", "海边寺庙"],
      "difference_from_visited": "比你已去城市更偏海洋文化与宗教遗存"
    }
  ]
}
```

### `GET /api/recommendations/history`

Return historical recommendation runs.

## 5.4 Planner

### `POST /api/itineraries/generate`

Request:

```json
{
  "departure_city": "上海",
  "trip_days": 4,
  "budget_band": "medium",
  "themes": ["nature", "food"],
  "constraints": ["不想自驾"]
}
```

Response:

```json
{
  "itinerary": {
    "title": "4 天山海慢旅行",
    "target_city": "泉州",
    "days": [
      {
        "day": 1,
        "title": "抵达与老城漫游",
        "highlights": ["西街", "开元寺"]
      }
    ],
    "transport": "高铁优先",
    "stay_area": "古城周边",
    "notes": ["避开周末核心景区高峰"]
  }
}
```

### `GET /api/itineraries/history`

Return historical itinerary runs.

## 6. Data Model Minimum Set

Phase 1 should use a single relational database.

Recommended choice:

- SQLite for local development and early open-source onboarding
- schema designed so it can later move to Postgres

Minimum tables:

### `visited_places`

- `id`
- `city_name`
- `province_name`
- `visited_at`
- `source`
- `created_at`

### `traveler_profiles`

- `id`
- `summary`
- `interest_scores_json`
- `behavior_scores_json`
- `missing_regions_json`
- `raw_model_output_json`
- `created_at`

### `recommendation_runs`

- `id`
- `input_cities_json`
- `recommendations_json`
- `created_at`

### `itinerary_runs`

- `id`
- `input_payload_json`
- `itinerary_json`
- `created_at`

## 7. AI Output Contract

All new AI capabilities should generate **JSON first**, then optionally derive display text.

That means the backend prompt chain should:

1. instruct the model to return strict JSON
2. validate with Pydantic models
3. persist structured output
4. let the frontend render cards/panels from JSON

This is the most important Phase 1 engineering rule.

## 8. Parallel Task Breakdown

## 8.1 Backend Track

Task A:

- add persistence layer
- create database bootstrap
- add visited/profile/recommendation/itinerary history endpoints

Task B:

- add structured profile generation endpoint
- add structured recommendation endpoint
- add structured itinerary endpoint
- add Pydantic response models and validation

## 8.2 Frontend Track

Task C:

- redesign right-side AI panel into tabbed sections
  - profile
  - recommendations
  - itinerary
- render cards instead of raw paragraphs

Task D:

- add itinerary form
- wire new APIs
- add save/history interaction states

## 8.3 Coordination/Architecture Track

Task E:

- freeze JSON schemas before parallel development
- document API request/response examples
- define Phase 1 acceptance checklist

## 9. Acceptance Criteria

Phase 1 is complete when:

1. visited cities can be loaded from and saved to backend storage
2. traveler profile is generated as validated JSON and rendered in the UI
3. recommendations are generated as validated JSON and rendered as cards
4. itinerary generation works for at least one core scenario
5. all three AI outputs are persisted and retrievable
6. the README links to roadmap and Phase 1 delivery documentation

## 10. Recommended Next Step

The immediate team move should be:

1. freeze the JSON schemas in backend models
2. implement the three new structured endpoints
3. let frontend adapt to those schemas
4. only then decide whether a framework migration is necessary

This keeps Phase 1 focused on real product value instead of architecture churn.
