# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SmartJourneyMap (足迹寻旅·中国) is an AI-native travel operating system for Chinese cities. It goes beyond simple map marking to provide:

- Travel memory tracking (visited cities with timestamps)
- AI traveler profile generation (interests, style traits, blind spots)
- Structured destination recommendations (scored cards with reasons, seasons, budgets)
- Itinerary generation (multi-day plans with daily activities)
- Persistent storage of all travel data

Core workflow: Footprint → Profile → Recommendations → Itinerary → Memory

## Architecture

### Backend (FastAPI)

**Entry Point:** `backend/main.py`
- FastAPI app with CORS middleware
- Serves map/city assets with local caching
- Health check and config endpoints

**AI Features:** `backend/ai_features.py`
- Three structured AI endpoints powered by SiliconFlow/OpenAI-compatible API:
  - `POST /api/profile/refresh` - Generates TravelerProfileResponse (interests, style_traits, blind_spots)
  - `POST /api/recommendations/generate` - Generates RecommendationResponse (scored destination cards)
  - `POST /api/itineraries/generate` - Generates ItineraryResponse (day-by-day plans)
- Uses Pydantic models for structured JSON output via LLM
- All AI responses are persisted to SQLite via storage layer

**Storage Layer:** `backend/storage.py`
- SQLite database at `data/smartjourneymap.db`
- Tables: visited_places, traveler_profiles, recommendation_runs, itinerary_runs
- Pydantic models for all data contracts (VisitedCityRecord, StoredTravelerProfile, etc.)
- Context manager `sqlite_connection()` for database access

**Storage API:** `backend/storage_api.py`
- REST endpoints for data operations:
  - `GET/PUT /api/visited-cities` - Manage visited cities
  - `GET /api/profile/latest` - Retrieve latest traveler profile
  - `GET /api/recommendations/history` - List recommendation history
  - `GET /api/itineraries/history` - List itinerary history

### Frontend

- Single-page vanilla HTML/JS/CSS in `frontend/index.html`
- ECharts for map visualization
- Static file server (Python http.server)

### Key Design Patterns

1. **Structured AI Output:** All AI endpoints return validated Pydantic models, not free-form text
2. **Persistence-First:** Every AI generation is saved to SQLite with full input/output
3. **Provider-Agnostic:** SiliconFlow API with OpenAI-compatible interface; configurable via env vars

## Environment Setup

Create `.env` in project root:

```text
SILICONFLOW_API_KEY=your_api_key_here
SILICONFLOW_API_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=Qwen/Qwen2.5-72B-Instruct
```

## Common Commands

### Run Development Server

```bash
./run_local.sh
```

- Backend: http://127.0.0.1:18080
- Frontend: http://127.0.0.1:5500/index.html
- Custom ports: `BACKEND_PORT=18080 FRONTEND_PORT=5500 ./run_local.sh`

### Run Tests

```bash
# Run smoke test (uses stubbed AI responses, no API key needed)
./.venv/bin/python scripts/smoke_test.py
```

### Manual Backend Start (without frontend)

```bash
./.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 18080 --reload
```

## Project Structure

```
backend/
  main.py           # FastAPI app, asset caching, legacy analyze endpoint
  ai_features.py    # Structured AI endpoints (profile, recommendations, itineraries)
  storage.py        # SQLite persistence layer with Pydantic models
  storage_api.py    # REST API for stored data
frontend/
  index.html        # Main UI (ECharts map + AI panels)
docs/
  ai-native-roadmap.md      # Long-term product vision
  phase-1-delivery-plan.md  # Current milestone scope
  integration-checklist.md  # Testing/acceptance criteria
scripts/
  smoke_test.py     # Integration test stub
data/               # SQLite database (created at runtime)
cache/              # Downloaded map assets (created at runtime)
```

## Important Notes

- **Python 3.9+ compatibility** is required
- **Never commit the `.env` file** - it contains API keys
- All AI features require `SILICONFLOW_API_KEY` to be set
- Database is initialized automatically on first startup
- Map assets are cached locally after first download
- Smoke test patches `_call_structured` to avoid real API calls

## Phase 1 Focus

The project is currently in Phase 1 (Demo → Product). Priorities:

1. Traveler profile generation and persistence
2. Structured recommendation cards
3. Itinerary generation
4. Frontend structured result display
5. README and contribution documentation

See `docs/phase-1-delivery-plan.md` for detailed scope.
