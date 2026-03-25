# Smart Journey Map · China

An AI-native travel system designed for travel scenarios across Chinese cities, covering the full experience from visited-city tracking to travel profiling, intelligent recommendations, and itinerary generation.

## Project Overview

Core product loop:

`Visited Cities -> Travel Profile -> Recommendations -> Itinerary -> Travel Memories`

The project is currently built with FastAPI, SQLite, and a vanilla frontend, making it suitable for local use, feature validation, and future extension.

This project was created entirely with **Claude Code + the Kimi model** in roughly one morning. At its core, it is an exercise in designing and implementing AI output contracts, and further iteration is welcome.

### Preview

![Light theme](./light.png)

![Dark theme](./dark.png)

## Quick Start

### 1. Clone the project

```bash
git clone https://github.com/yourusername/SmartJourneyMap.git
cd SmartJourneyMap
```

### 2. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Fill in the following value in `.env`:

```text
SILICONFLOW_API_KEY=sk-your-api-key-here
```

### 4. Start the project

```bash
chmod +x run_local.sh
./run_local.sh
```

Default URLs:

- Frontend: <http://127.0.0.1:5500/index.html>
- Backend: <http://127.0.0.1:18080/health>

Optional custom ports:

```bash
BACKEND_PORT=18080 FRONTEND_PORT=5500 ./run_local.sh
```

## Project Structure

```text
SmartJourneyMap/
├── backend/              # FastAPI backend
├── frontend/             # Frontend pages and static assets
├── scripts/              # Utility scripts
├── docs/                 # Project documentation
├── data/                 # Local data files
├── .env.example          # Environment variable template
├── README.md             # Project documentation
├── requirements.txt      # Python dependencies
├── run_local.sh          # Local startup script
├── light.png             # Light theme preview image
└── dark.png              # Dark theme preview image
```

## FAQ

### 1. The page is not accessible after startup

Check whether `run_local.sh` completed successfully and confirm that ports `5500` and `18080` are not already in use.

### 2. AI API calls fail

Check the following first:

- Whether `SILICONFLOW_API_KEY` is correctly configured in `.env`
- Whether the network can access the model provider
- Whether the backend service was restarted after changing the configuration

### 3. Map assets fail to load

This is usually related to network access to remote map resources. Check your current network environment first, and consider switching to locally cached assets if needed.

## License

This project is released under the [MIT License](LICENSE).
