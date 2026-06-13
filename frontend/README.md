# Smart Waste Management Frontend

This is the frontend dashboard for the **Smart Waste Management & Bin Level Detection System** IoT course project.

## Features

- Backend connection test
- Live bin fill percentage
- Ultrasonic distance display
- Odor/gas, temperature, humidity metrics
- Empty / Half Full / Nearly Full / Full status
- Alert display
- Virtual simulation buttons
- Manual reading form
- Threshold settings form
- Recent logs table
- Fill-level trend chart
- CSV and PDF report download

## Required backend

Start the backend first. The dashboard expects this URL:

```text
http://127.0.0.1:8000
```

Backend health check:

```text
http://127.0.0.1:8000/health
```

## Run frontend on Windows

Open PowerShell:

```powershell
cd "C:\Projects\IOT\smart_waste_frontend"
.\run_frontend.bat
```

Then open:

```text
http://127.0.0.1:5500
```

## Direct command if BAT file is blocked

```powershell
cd "C:\Projects\IOT\smart_waste_frontend"
py -m http.server 5500 --bind 127.0.0.1
```

Keep both backend and frontend terminal windows open.
