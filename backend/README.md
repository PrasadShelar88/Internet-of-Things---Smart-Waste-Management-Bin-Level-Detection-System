# Smart Waste Management Backend

FastAPI backend for **Smart Waste Management & Bin Level Detection System**.

## Features

- Backend connection test endpoint
- Latest bin status endpoint
- Manual reading save endpoint
- Virtual simulation for empty, half, nearly full, and full bin
- Fill percentage calculation
- Alert generation
- CSV report download
- PDF report download
- Dashboard-compatible API endpoints
- CORS enabled for frontend integration

## Folder Structure

```text
smart_waste_backend/
├── main.py
├── requirements.txt
├── run_backend.bat
├── run_backend.ps1
├── data/
│   ├── readings.csv
│   └── thresholds.json
├── outputs/
└── tests/
```

## How to Run on Windows

### Option 1: Easy

Double-click:

```text
run_backend.bat
```

### Option 2: PowerShell Commands

```powershell
cd "C:\Projects\IOT\smart_waste_backend"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Then open:

```text
http://127.0.0.1:8000
```

API docs:

```text
http://127.0.0.1:8000/docs
```

## Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend connection check |
| GET | `/latest` | Latest bin reading |
| GET | `/readings` | Recent readings |
| POST | `/reading` | Save manual/ESP32 reading |
| POST | `/manual-reading` | Save manual dashboard reading |
| GET | `/simulate/empty` | Generate empty bin reading |
| GET | `/simulate/half` | Generate half-filled bin reading |
| GET | `/simulate/nearly_full` | Generate nearly full bin reading |
| GET | `/simulate/full` | Generate full bin reading |
| GET | `/report/csv` | Download CSV report |
| GET | `/report/pdf` | Download PDF report |
| DELETE | `/clear` | Clear all readings |

## Example Manual Reading

```bash
curl -X POST http://127.0.0.1:8000/reading ^
  -H "Content-Type: application/json" ^
  -d "{\"bin_id\":\"BIN-001\",\"location\":\"Campus Gate\",\"distance_cm\":8,\"odor\":650,\"temperature_c\":32,\"humidity_percent\":70}"
```

## Fill Percentage Formula

```text
Fill Percentage = ((Bin Height - Measured Distance) / Bin Height) × 100
```

Example:

```text
Bin Height = 30 cm
Measured Distance = 6 cm
Fill Percentage = ((30 - 6) / 30) × 100 = 80%
```

## Frontend Backend URL

Use this in your frontend:

```text
http://127.0.0.1:8000
```

## Notes

- Keep the backend terminal open while using the frontend.
- If port 8000 is already busy, close the old backend terminal and run again.
- The backend automatically creates `data/readings.csv` and `data/thresholds.json`.
