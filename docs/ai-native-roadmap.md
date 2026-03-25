# SmartJourneyMap AI Native Roadmap

## 1. Repositioning

Current positioning is still:

- city footprint map
- one-shot AI preference analysis
- one-shot city recommendation

This is useful, but too shallow for an AI-era open-source project.

The new positioning should be:

**An AI-native travel operating system for memory, recommendation, planning, and sharing.**

It should evolve from a single-page demo into a project with:

- persistent traveler profile
- structured AI outputs
- itinerary generation
- multimodal travel memory ingestion
- pluggable model providers and data sources
- reusable APIs and open-source extension points

## 2. Product Goals

The project should satisfy four goals at once:

1. It must be immediately usable as a personal travel tool.
2. It must show clear AI-native value beyond static maps.
3. It must have a modular architecture that open-source contributors can extend.
4. It must produce outputs worth sharing publicly, so the project has传播性 and star potential.

## 3. Core Product Pillars

### 3.1 Travel Memory

Turn raw visited cities into a durable travel knowledge base.

Key capabilities:

- city/province footprint tracking
- trip timeline with visit date ranges
- notes, tags, budget, companions, ratings
- photo attachment and memory snippets
- import/export of personal travel archive

Why it matters:

- gives AI long-term context
- turns the app from a toy into a real personal system

### 3.2 AI Traveler Profile

AI should not only produce one paragraph of analysis. It should maintain a structured traveler profile.

Suggested profile schema:

- interest dimensions
  - nature
  - culture
  - food
  - city leisure
  - border experience
  - hiking
  - seaside
  - nightlife
- behavior dimensions
  - budget sensitivity
  - travel pace
  - comfort vs exploration
  - solo vs social
  - short-trip vs long-route preference
- geographic coverage
  - visited regions
  - missing regions
  - repeated preference patterns

Why it matters:

- AI becomes cumulative, not disposable
- recommendations become explainable and reusable

### 3.3 AI Recommendation Engine

The project should upgrade from “recommend 3-5 cities” to a recommendation engine.

Each recommendation should become a structured object:

- city
- province
- matching score
- why it matches
- best travel season
- ideal stay duration
- estimated budget band
- difference from cities already visited
- top highlights

Why it matters:

- easier to render as cards
- easier to share
- easier to evaluate and improve

### 3.4 AI Itinerary Generator

This should become the flagship capability.

Inputs:

- departure city
- trip length
- budget
- season
- travel style
- must-have and must-avoid preferences

Outputs:

- multi-day itinerary
- daily route
- transportation suggestions
- stay-area suggestions
- backup plan for bad weather / crowds
- packing or planning notes

Suggested scenarios:

- weekend escape
- 3-day city break
- 5-day long weekend
- national holiday reverse travel
- budget student route
- premium slow-travel route

### 3.5 AI Travel Content

To become a strong open-source product, the app should generate outputs users actually want to keep or share.

Suggested outputs:

- annual travel report
- personal travel persona card
- unexplored region map
- “next year travel wishlist”
- AI-generated trip recap
- shareable social cards / posters / markdown summaries

## 4. AI Native Features To Add

The next major version should add these capabilities.

### 4.1 Multimodal Footprint Ingestion

Allow users to upload photos or screenshots.

AI can help infer:

- likely city
- likely landmark / scene
- travel theme
- possible trip date clues

Value:

- easier onboarding
- lower manual input burden

### 4.2 Conversational Planning

The core interaction should move from button-clicking to dialogue.

Example:

- user: “I want a 4-day trip in May, cooler weather, not too crowded, budget under 4000.”
- system: asks follow-up questions
- system: outputs candidate routes and lets the user refine them

Value:

- feels AI-native
- enables iterative travel planning

### 4.3 Long-Term Memory

The backend should persist:

- user profile summary
- historical recommendations
- rejected recommendations
- previous trip plans
- stated dislikes and constraints

Value:

- enables smarter future sessions
- makes the assistant feel personalized

### 4.4 Structured Output Everywhere

Do not let the model return only free-form text.

Every major AI capability should support structured JSON output:

- profile summary
- city recommendation list
- itinerary plan
- trip recap
- travel report

Value:

- better frontend rendering
- easier testing
- easier provider switching

## 5. Information Architecture

The product should evolve from one page into a small but coherent product structure.

Suggested top-level pages:

1. `Map`
   - city and province footprint
   - quick mark / search / explore
2. `Profile`
   - traveler persona
   - preference dimensions
   - coverage analysis
3. `Recommend`
   - destination cards
   - match explanations
   - saved wishlist
4. `Plan`
   - itinerary generator
   - route editor
   - budget and transport breakdown
5. `Memories`
   - trip timeline
   - notes
   - photos
   - generated recap
6. `Reports`
   - annual report
   - shareable visuals
   - open export

## 6. System Architecture

## 6.1 Frontend

Recommended stack upgrade:

- React + Vite
- TypeScript
- ECharts or MapLibre for map rendering
- componentized UI instead of a single HTML file

Suggested modules:

- `map-shell`
- `footprint-store`
- `profile-dashboard`
- `recommendation-cards`
- `planner-workbench`
- `memory-timeline`
- `report-generator-view`

## 6.2 Backend

Recommended backend split:

- `api`
  - HTTP routes
- `services`
  - profile service
  - recommendation service
  - itinerary service
  - report service
- `providers`
  - model provider adapters
  - map/data adapters
- `repositories`
  - persistence layer

Suggested Python backend stack:

- FastAPI
- SQLModel or SQLAlchemy
- Pydantic models for all contracts
- Celery / background workers optional for heavy tasks

## 6.3 Persistence

Current app mostly relies on localStorage. That is not enough for a serious project.

Recommended storage:

- SQLite for local-first single-user mode
- PostgreSQL for hosted / multi-user mode
- object storage or local file storage for images

Core entities:

- User
- Trip
- Visit
- City
- PreferenceProfile
- Recommendation
- Itinerary
- MemoryAsset
- Report

## 6.4 Model Provider Layer

This should become provider-agnostic.

Recommended provider abstraction:

- SiliconFlow
- OpenAI
- Gemini
- OpenRouter
- local models

Every provider should implement:

- text generation
- structured JSON generation
- optional multimodal analysis

## 7. API Design Direction

The backend should move from one endpoint to a real application API.

Suggested endpoints:

- `POST /api/profile/refresh`
- `GET /api/profile`
- `POST /api/recommendations/generate`
- `GET /api/recommendations/history`
- `POST /api/itineraries/generate`
- `POST /api/itineraries/refine`
- `POST /api/memories/extract`
- `POST /api/reports/generate`
- `GET /api/cities`
- `POST /api/footprints/toggle`
- `GET /api/footprints`

Key rule:

- AI endpoints should support both `text` and `structured` responses.

## 8. Open Source Strategy

To become an excellent open-source project, the repo should be designed for contributors, not only end users.

Must-have open-source strengths:

- clear project vision
- modular code layout
- provider abstraction
- documented extension points
- sample data and local demo mode
- evaluation datasets / prompt test cases
- roadmap with phases and good first issues

Suggested extension points:

- custom model providers
- custom map data providers
- custom prompt packs
- custom travel report templates
- custom recommendation scoring strategies

## 9. Phase Roadmap

### Phase 1: Demo to Product

Goal:

- turn the current demo into a usable AI travel assistant

Scope:

- merge “analyze” and “recommend” into one structured workflow
- add traveler profile JSON schema
- add recommendation cards with score, reason, season, duration
- persist travel history beyond localStorage
- add project docs and modular backend services

### Phase 2: Product to Workbench

Goal:

- build a real planning workspace

Scope:

- itinerary generator
- route refinement loop
- saved recommendation history
- wishlist management
- trip timeline and notes

### Phase 3: Workbench to Platform

Goal:

- make it extensible and star-worthy as an open-source project

Scope:

- model provider abstraction
- multimodal ingestion
- public share cards and reports
- plugin-style data adapters
- import/export and reproducible demo datasets

## 10. Recommended MVP For The Next Iteration

If the team wants the highest leverage next step, build this MVP first:

1. traveler profile generation
2. structured recommendation cards
3. itinerary generation
4. persistence layer
5. new README and architecture docs

This combination is strong because:

- it upgrades AI depth
- it upgrades product value
- it upgrades open-source credibility

## 11. Immediate Repo Actions

The next concrete repo changes should be:

1. Split the current single-page frontend into componentized views.
2. Split backend logic into service modules and provider adapters.
3. Introduce a database layer and persist footprints, profile, and recommendation history.
4. Replace free-form AI text with structured response contracts.
5. Add `docs/` for roadmap, architecture, API contracts, and contribution guide.

## 12. Recommended README Rewrite

The README should stop describing only a map demo.

The new README should present the project as:

- what problem it solves
- why AI changes the experience
- what features exist now
- what roadmap is coming next
- how contributors can extend it

Suggested tagline:

**SmartJourneyMap is an AI-native travel memory and planning system that turns your footprints into traveler insight, destination recommendations, and executable itineraries.**
