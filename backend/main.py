"""
Smart Waste Management & Bin Level Detection System - FastAPI Backend

Features:
- Manual bin readings
- Virtual simulation readings
- Latest status endpoint
- Threshold update endpoint
- CSV report download
- PDF report download
- CORS enabled for frontend dashboards

Run:
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python main.py

Open:
    http://127.0.0.1:8000
    http://127.0.0.1:8000/docs
"""

from __future__ import annotations

import csv
import io
import json
import math
import random
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Literal, Optional

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel, Field


APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
OUTPUTS_DIR = APP_DIR / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUTPUTS_DIR.mkdir(exist_ok=True)

READINGS_CSV = DATA_DIR / "readings.csv"
THRESHOLDS_JSON = DATA_DIR / "thresholds.json"

DEFAULT_THRESHOLDS = {
    "bin_height_cm": 30.0,
    "full_alert_percent": 80.0,
    "warning_percent": 60.0,
    "odor_alert": 700.0,
    "temperature_alert_c": 45.0,
    "humidity_alert_percent": 85.0,
}

CSV_FIELDS = [
    "id",
    "timestamp",
    "bin_id",
    "location",
    "distance_cm",
    "fill_percent",
    "status",
    "alert",
    "odor",
    "temperature_c",
    "humidity_percent",
    "source",
]


def load_thresholds() -> Dict[str, float]:
    if not THRESHOLDS_JSON.exists():
        save_thresholds(DEFAULT_THRESHOLDS.copy())
    try:
        with THRESHOLDS_JSON.open("r", encoding="utf-8") as f:
            data = json.load(f)
        merged = DEFAULT_THRESHOLDS.copy()
        for key, value in data.items():
            if key in merged:
                merged[key] = float(value)
        return merged
    except Exception:
        save_thresholds(DEFAULT_THRESHOLDS.copy())
        return DEFAULT_THRESHOLDS.copy()


def save_thresholds(thresholds: Dict[str, float]) -> None:
    THRESHOLDS_JSON.write_text(json.dumps(thresholds, indent=2), encoding="utf-8")


def ensure_csv_exists() -> None:
    if not READINGS_CSV.exists():
        with READINGS_CSV.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()


def read_all_readings() -> List[Dict[str, object]]:
    ensure_csv_exists()
    rows: List[Dict[str, object]] = []
    with READINGS_CSV.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            parsed: Dict[str, object] = dict(row)
            for key in ["id"]:
                try:
                    parsed[key] = int(parsed[key])
                except Exception:
                    pass
            for key in [
                "distance_cm",
                "fill_percent",
                "odor",
                "temperature_c",
                "humidity_percent",
            ]:
                try:
                    parsed[key] = float(parsed[key])
                except Exception:
                    parsed[key] = None
            rows.append(parsed)
    return rows


def next_reading_id() -> int:
    rows = read_all_readings()
    if not rows:
        return 1
    try:
        return int(rows[-1]["id"]) + 1
    except Exception:
        return len(rows) + 1


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def calculate_fill_percent(distance_cm: float, bin_height_cm: float) -> float:
    """
    Fill % = ((Bin Height - Measured Distance) / Bin Height) * 100
    A lower distance means a fuller bin.
    """
    if bin_height_cm <= 0:
        raise ValueError("bin_height_cm must be greater than 0")
    fill = ((bin_height_cm - distance_cm) / bin_height_cm) * 100.0
    return round(clamp(fill, 0.0, 100.0), 2)


def classify_status(fill_percent: float, warning_percent: float, full_alert_percent: float) -> str:
    if fill_percent >= full_alert_percent:
        return "FULL"
    if fill_percent >= warning_percent:
        return "NEARLY_FULL"
    if fill_percent >= 35:
        return "HALF_FULL"
    return "EMPTY"


def build_alert(
    fill_percent: float,
    status: str,
    odor: float,
    temperature_c: float,
    humidity_percent: float,
    thresholds: Dict[str, float],
) -> str:
    alerts = []
    if fill_percent >= thresholds["full_alert_percent"]:
        alerts.append(f"Fill level {fill_percent:.1f}% >= {thresholds['full_alert_percent']:.1f}%")
    if odor >= thresholds["odor_alert"]:
        alerts.append(f"Odor {odor:.0f} >= {thresholds['odor_alert']:.0f}")
    if temperature_c >= thresholds["temperature_alert_c"]:
        alerts.append(f"Temperature {temperature_c:.1f}°C >= {thresholds['temperature_alert_c']:.1f}°C")
    if humidity_percent >= thresholds["humidity_alert_percent"]:
        alerts.append(f"Humidity {humidity_percent:.1f}% >= {thresholds['humidity_alert_percent']:.1f}%")
    if alerts:
        return "ALERT: " + "; ".join(alerts)
    return f"NORMAL: Bin status is {status.replace('_', ' ').title()}"


def append_reading(row: Dict[str, object]) -> Dict[str, object]:
    ensure_csv_exists()
    with READINGS_CSV.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writerow({field: row.get(field, "") for field in CSV_FIELDS})
    return row


class ReadingCreate(BaseModel):
    bin_id: str = Field(default="BIN-001", description="Unique bin identifier")
    location: str = Field(default="Campus Gate", description="Bin location")
    distance_cm: Optional[float] = Field(default=None, ge=0, description="Distance from sensor to waste surface")
    fill_percent: Optional[float] = Field(default=None, ge=0, le=100, description="Direct fill percentage if distance is not available")
    odor: float = Field(default=250, ge=0, description="Optional odor/gas sensor value")
    temperature_c: float = Field(default=30, description="Temperature in Celsius")
    humidity_percent: float = Field(default=55, ge=0, le=100, description="Humidity percentage")
    source: str = Field(default="manual", description="manual, esp32, simulation")


class ThresholdUpdate(BaseModel):
    bin_height_cm: Optional[float] = Field(default=None, gt=0)
    full_alert_percent: Optional[float] = Field(default=None, ge=1, le=100)
    warning_percent: Optional[float] = Field(default=None, ge=1, le=100)
    odor_alert: Optional[float] = Field(default=None, ge=0)
    temperature_alert_c: Optional[float] = Field(default=None)
    humidity_alert_percent: Optional[float] = Field(default=None, ge=0, le=100)


class SimulationRequest(BaseModel):
    mode: Literal["empty", "half", "nearly_full", "full", "random"] = "random"
    bin_id: str = "BIN-001"
    location: str = "Campus Gate"


app = FastAPI(
    title="Smart Waste Management Backend",
    description="Backend API for IoT Smart Waste Management & Bin Level Detection System.",
    version="1.0.0",
)

# Allows HTML/JS frontend running on 127.0.0.1:5500, localhost, Vite, etc.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def create_reading(payload: ReadingCreate) -> Dict[str, object]:
    thresholds = load_thresholds()

    if payload.distance_cm is None and payload.fill_percent is None:
        raise HTTPException(status_code=400, detail="Provide distance_cm or fill_percent")

    if payload.fill_percent is not None:
        fill_percent = round(clamp(payload.fill_percent, 0.0, 100.0), 2)
        distance_cm = round(thresholds["bin_height_cm"] * (1 - fill_percent / 100.0), 2)
    else:
        distance_cm = round(float(payload.distance_cm), 2)
        fill_percent = calculate_fill_percent(distance_cm, thresholds["bin_height_cm"])

    status = classify_status(
        fill_percent,
        thresholds["warning_percent"],
        thresholds["full_alert_percent"],
    )
    alert = build_alert(
        fill_percent,
        status,
        payload.odor,
        payload.temperature_c,
        payload.humidity_percent,
        thresholds,
    )

    row = {
        "id": next_reading_id(),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "bin_id": payload.bin_id,
        "location": payload.location,
        "distance_cm": distance_cm,
        "fill_percent": fill_percent,
        "status": status,
        "alert": alert,
        "odor": round(float(payload.odor), 2),
        "temperature_c": round(float(payload.temperature_c), 2),
        "humidity_percent": round(float(payload.humidity_percent), 2),
        "source": payload.source,
    }
    return append_reading(row)


@app.get("/")
def root() -> Dict[str, object]:
    latest = get_latest_reading()
    return {
        "message": "Smart Waste Management Backend is running",
        "status": "ok",
        "docs": "/docs",
        "health": "/health",
        "latest": latest,
        "endpoints": {
            "latest": "/latest",
            "readings": "/readings",
            "simulate": "/simulate/{mode}",
            "csv_report": "/report/csv",
            "pdf_report": "/report/pdf",
            "thresholds": "/thresholds",
        },
    }


@app.get("/health")
@app.get("/api/health")
def health() -> Dict[str, object]:
    return {
        "status": "ok",
        "service": "smart-waste-backend",
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


@app.get("/thresholds")
@app.get("/api/thresholds")
def get_thresholds() -> Dict[str, float]:
    return load_thresholds()


@app.post("/thresholds")
@app.post("/api/thresholds")
def update_thresholds(payload: ThresholdUpdate) -> Dict[str, float]:
    thresholds = load_thresholds()
    updates = payload.model_dump(exclude_none=True)
    for key, value in updates.items():
        thresholds[key] = float(value)

    if thresholds["warning_percent"] >= thresholds["full_alert_percent"]:
        raise HTTPException(
            status_code=400,
            detail="warning_percent must be less than full_alert_percent",
        )

    save_thresholds(thresholds)
    return thresholds


@app.get("/latest")
@app.get("/api/latest")
def get_latest_reading() -> Dict[str, object]:
    rows = read_all_readings()
    if not rows:
        # Create a safe default starting reading so frontend never shows Not Found.
        return create_reading(
            ReadingCreate(
                bin_id="BIN-001",
                location="Campus Gate",
                distance_cm=24.0,
                odor=250,
                temperature_c=30,
                humidity_percent=55,
                source="default",
            )
        )
    return rows[-1]


@app.get("/readings")
@app.get("/api/readings")
def get_readings(limit: int = Query(default=50, ge=1, le=500)) -> List[Dict[str, object]]:
    rows = read_all_readings()
    return rows[-limit:]


@app.post("/reading")
@app.post("/readings")
@app.post("/api/reading")
@app.post("/api/readings")
def add_reading(payload: ReadingCreate) -> Dict[str, object]:
    return create_reading(payload)


@app.post("/manual-reading")
@app.post("/api/manual-reading")
def manual_reading(payload: ReadingCreate) -> Dict[str, object]:
    payload.source = "manual"
    return create_reading(payload)


def simulation_payload(mode: str, bin_id: str = "BIN-001", location: str = "Campus Gate") -> ReadingCreate:
    thresholds = load_thresholds()
    height = thresholds["bin_height_cm"]

    # Distance from lid/sensor to waste surface.
    if mode == "empty":
        distance = random.uniform(height * 0.78, height * 0.98)
        odor = random.uniform(120, 280)
    elif mode == "half":
        distance = random.uniform(height * 0.42, height * 0.60)
        odor = random.uniform(250, 450)
    elif mode == "nearly_full":
        distance = random.uniform(height * 0.12, height * 0.25)
        odor = random.uniform(420, 760)
    elif mode == "full":
        distance = random.uniform(1.0, height * 0.12)
        odor = random.uniform(700, 1000)
    else:
        distance = random.uniform(1.0, height * 0.98)
        odor = random.uniform(120, 950)

    return ReadingCreate(
        bin_id=bin_id,
        location=location,
        distance_cm=round(distance, 2),
        odor=round(odor, 2),
        temperature_c=round(random.uniform(26, 39), 2),
        humidity_percent=round(random.uniform(45, 84), 2),
        source="simulation",
    )


@app.post("/simulate")
@app.post("/api/simulate")
def simulate_post(payload: SimulationRequest = SimulationRequest()) -> Dict[str, object]:
    return create_reading(simulation_payload(payload.mode, payload.bin_id, payload.location))


@app.get("/simulate")
@app.get("/api/simulate")
def simulate_get(mode: str = Query(default="random")) -> Dict[str, object]:
    allowed = {"empty", "half", "nearly_full", "full", "random"}
    if mode not in allowed:
        raise HTTPException(status_code=400, detail=f"mode must be one of {sorted(allowed)}")
    return create_reading(simulation_payload(mode))


@app.get("/simulate/{mode}")
@app.get("/api/simulate/{mode}")
def simulate_mode(mode: Literal["empty", "half", "nearly_full", "full", "random"]) -> Dict[str, object]:
    return create_reading(simulation_payload(mode))


@app.get("/stats")
@app.get("/api/stats")
def stats() -> Dict[str, object]:
    rows = read_all_readings()
    if not rows:
        return {"total_readings": 0, "average_fill_percent": 0, "full_bins": 0, "alerts": 0}

    fills = [float(r["fill_percent"]) for r in rows if r.get("fill_percent") is not None]
    alerts = [r for r in rows if str(r.get("alert", "")).startswith("ALERT")]
    full_bins = [r for r in rows if str(r.get("status", "")) == "FULL"]
    latest_by_bin: Dict[str, Dict[str, object]] = {}
    for row in rows:
        latest_by_bin[str(row.get("bin_id", "UNKNOWN"))] = row

    return {
        "total_readings": len(rows),
        "average_fill_percent": round(sum(fills) / len(fills), 2) if fills else 0,
        "full_bins": len(full_bins),
        "alerts": len(alerts),
        "latest_by_bin": latest_by_bin,
    }


@app.get("/report/csv")
@app.get("/api/report/csv")
def csv_report() -> FileResponse:
    ensure_csv_exists()
    return FileResponse(
        str(READINGS_CSV),
        media_type="text/csv",
        filename="smart_waste_readings.csv",
    )


def escape_pdf_text(text: object) -> str:
    value = str(text)
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_simple_pdf(rows: List[Dict[str, object]]) -> bytes:
    """
    Minimal valid PDF using only Python standard library.
    Keeps the backend working even if reportlab is not installed.
    """
    lines = [
        "Smart Waste Management Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "Recent Readings:",
    ]
    recent = rows[-25:] if rows else []
    if not recent:
        lines.append("No readings available.")
    for row in recent:
        lines.append(
            f"{row.get('timestamp')} | {row.get('bin_id')} | "
            f"{row.get('fill_percent')}% | {row.get('status')} | {row.get('alert')}"
        )

    # PDF text operators
    y = 790
    content_parts = ["BT", "/F1 11 Tf"]
    for line in lines[:42]:
        content_parts.append(f"50 {y} Td ({escape_pdf_text(line[:95])}) Tj")
        content_parts.append(f"-50 -16 Td")
        y -= 16
    content_parts.append("ET")
    content = "\n".join(content_parts).encode("latin-1", errors="replace")

    objects = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objects.append(
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
    )
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"\nendstream")

    pdf = io.BytesIO()
    pdf.write(b"%PDF-1.4\n")
    xref_positions = [0]
    for i, obj in enumerate(objects, start=1):
        xref_positions.append(pdf.tell())
        pdf.write(f"{i} 0 obj\n".encode())
        pdf.write(obj)
        pdf.write(b"\nendobj\n")
    xref_start = pdf.tell()
    pdf.write(f"xref\n0 {len(objects)+1}\n".encode())
    pdf.write(b"0000000000 65535 f \n")
    for pos in xref_positions[1:]:
        pdf.write(f"{pos:010d} 00000 n \n".encode())
    pdf.write(
        f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\n"
        f"startxref\n{xref_start}\n%%EOF".encode()
    )
    return pdf.getvalue()


@app.get("/report/pdf")
@app.get("/api/report/pdf")
def pdf_report() -> Response:
    rows = read_all_readings()

    # Try reportlab for nicer PDF if available. Otherwise use simple stdlib PDF.
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas

        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        y = height - 50

        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, y, "Smart Waste Management Report")
        y -= 25
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        y -= 25

        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Time")
        c.drawString(160, y, "Bin")
        c.drawString(235, y, "Fill")
        c.drawString(290, y, "Status")
        c.drawString(390, y, "Alert")
        y -= 14

        c.setFont("Helvetica", 8)
        for row in rows[-35:]:
            if y < 50:
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 8)
            c.drawString(50, y, str(row.get("timestamp", ""))[:18])
            c.drawString(160, y, str(row.get("bin_id", ""))[:10])
            c.drawString(235, y, f"{row.get('fill_percent', '')}%")
            c.drawString(290, y, str(row.get("status", ""))[:16])
            c.drawString(390, y, str(row.get("alert", ""))[:42])
            y -= 14

        c.save()
        pdf_data = buffer.getvalue()
    except Exception:
        pdf_data = build_simple_pdf(rows)

    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=smart_waste_report.pdf"},
    )


@app.delete("/clear")
@app.delete("/api/clear")
def clear_readings() -> Dict[str, object]:
    ensure_csv_exists()
    with READINGS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
    return {"message": "All readings cleared", "status": "ok"}


# Extra compatibility endpoints for simple frontends that call these names.
@app.post("/generate-simulation")
@app.post("/api/generate-simulation")
def generate_simulation() -> Dict[str, object]:
    return create_reading(simulation_payload("random"))


@app.get("/dashboard-data")
@app.get("/api/dashboard-data")
def dashboard_data() -> Dict[str, object]:
    return {
        "latest": get_latest_reading(),
        "readings": get_readings(limit=25),
        "stats": stats(),
        "thresholds": get_thresholds(),
    }


# More compatibility routes for different frontend naming styles.
@app.get("/latest-status")
@app.get("/api/latest-status")
@app.get("/data/latest")
@app.get("/api/data/latest")
def latest_status_alias() -> Dict[str, object]:
    return get_latest_reading()


@app.get("/logs")
@app.get("/api/logs")
def logs_alias(limit: int = Query(default=50, ge=1, le=500)) -> List[Dict[str, object]]:
    return get_readings(limit=limit)


@app.post("/add-reading")
@app.post("/add_reading")
@app.post("/api/add-reading")
@app.post("/api/add_reading")
def add_reading_alias(payload: ReadingCreate) -> Dict[str, object]:
    return create_reading(payload)


@app.post("/simulate/{mode}")
@app.post("/api/simulate/{mode}")
def simulate_mode_post(mode: Literal["empty", "half", "nearly_full", "full", "random"]) -> Dict[str, object]:
    return create_reading(simulation_payload(mode))


@app.get("/bins")
@app.get("/api/bins")
def bins_summary() -> Dict[str, object]:
    rows = read_all_readings()
    latest_by_bin: Dict[str, Dict[str, object]] = {}
    for row in rows:
        latest_by_bin[str(row.get("bin_id", "UNKNOWN"))] = row
    return {
        "count": len(latest_by_bin),
        "bins": list(latest_by_bin.values()),
    }



if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
