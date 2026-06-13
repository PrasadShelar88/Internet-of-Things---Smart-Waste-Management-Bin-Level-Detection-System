# API Endpoints

Backend URL: `http://127.0.0.1:8000`

Core endpoints:

- `GET /health`
- `GET /latest`
- `GET /latest-status`
- `GET /readings`
- `GET /logs`
- `POST /reading`
- `POST /manual-reading`
- `POST /add-reading`
- `GET /simulate/{mode}`
- `POST /simulate/{mode}`
- `POST /simulate`
- `GET /dashboard-data`
- `GET /stats`
- `GET /bins`
- `GET /report/csv`
- `GET /report/pdf`
- `GET /thresholds`
- `POST /thresholds`
- `DELETE /clear`

All common endpoints also work with `/api/...`, for example:

- `/api/health`
- `/api/latest`
- `/api/readings`
- `/api/simulate/full`
- `/api/report/csv`

Simulation modes: `empty`, `half`, `nearly_full`, `full`, `random`.
