# UiPath BOM — Better Orchestrator Monitor

A web-based dashboard for monitoring UiPath Orchestrator in real-time. Provides a unified view across all folders without clicking through the Orchestrator UI.

## Features

- **Jobs**: Running, pending, and faulted jobs across all folders
- **Transactions**: Queue items with Status and Queue filters
- **Triggers**: Weekly calendar view of scheduled processes (30-min slots, timezone support)
- **Failed Transactions**: Failed queue items from the last 7 days with full exception detail and JSON viewer
- **Machines**: Per-hostname status using live license runtime data (Available, In Use, Not available, Disconnected)

## Requirements

- Python 3.8+
- Node.js 18+
- Access to UiPath Orchestrator API (ROPC authentication)

## Setup

**1. Configure credentials**

Copy the config file from config\config.example.json

```bash
copy config\config.example.json config\config.json
```


Edit `config/config.json`:

```json
{
  "orchestrator": {
    "url": "https://your-orchestrator-url.com",
    "tenancy_name": "Default",
    "username": "your_username",
    "password": "your_password"
  },
  "ui": {
    "default_folder_id": null,
    "timezone": "UTC",
    "refresh_interval_seconds": 30
  }
}
```

**2. Install dependencies**

```bash
pip install -r requirements-server.txt
cd web && npm install && cd ..
```

## DEBUG

Two terminals, hot-reload on frontend changes.

**Terminal 1 — backend:**
```bash
uvicorn server.app:app --reload --port 8000
```

**Terminal 2 — frontend:**
```bash
cd web && npm run dev
```

- Frontend: `http://localhost:5173`
- API + interactive docs: `http://localhost:8000/docs`

## RUN

Build the process and run it using

```bash
cd web && npm run build && cd ..
uvicorn server.app:app --host 0.0.0.0 --port 8000
```


App served at `http://localhost:8000`.

## Configuration

| Field | Description |
|---|---|
| `orchestrator.url` | Orchestrator base URL |
| `orchestrator.tenancy_name` | Tenant name (`"Default"` or leave empty) |
| `orchestrator.username` | API username |
| `orchestrator.password` | API password |
| `ui.default_folder_id` | Default folder context (`null` = user default) |
| `ui.timezone` | Display timezone for triggers and timestamps |
| `ui.refresh_interval_seconds` | Auto-refresh interval (default: 30) |

## Architecture

```
config/config.json
       ↓
api/auth.py          AuthHandler (ROPC token)
api/client.py        OrchestratorClient (OData queries)
api/endpoints/       JobsAPI, QueuesAPI, SchedulesAPI, MachinesAPI, FoldersAPI
       ↓
server/              FastAPI adapter (uvicorn)
       ↓
web/                 React 18 + Vite + TypeScript SPA
```

## Troubleshooting

- **Auth failed**: Check `url`, `username`, `password` in `config.json`
- **Empty data**: Check user permissions; set `default_folder_id: null` to query all folders
- **SSL errors**: Self-signed certs are handled — `verify=False` is intentional
- **Triggers slow to load**: Normal on first load — schedules are fetched across all folders in parallel
