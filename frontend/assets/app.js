const DEFAULT_BACKEND = "http://127.0.0.1:8000";
const STORAGE_KEY = "smartWasteBackendUrl";
let latestReadings = [];

const el = (id) => document.getElementById(id);

function getBackendUrl() {
  return (el("backendUrl").value || DEFAULT_BACKEND).trim().replace(/\/$/, "");
}

function setBackendStatus(ok, message) {
  const node = el("connectionText");
  node.textContent = message;
  node.className = ok ? "status-empty" : "status-full";
}

async function api(path, options = {}) {
  const url = `${getBackendUrl()}${path}`;
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const data = await response.json();
      detail = data.detail || JSON.stringify(data);
    } catch (_) {}
    throw new Error(detail);
  }

  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) return response.json();
  return response.text();
}

function numberValue(value, fallback = 0) {
  const n = Number(value);
  return Number.isFinite(n) ? n : fallback;
}

function statusClass(status) {
  const s = String(status || "").toUpperCase();
  if (s === "FULL") return "status-full";
  if (s === "NEARLY_FULL") return "status-nearly";
  if (s === "HALF_FULL") return "status-half";
  return "status-empty";
}

function prettyStatus(status) {
  return String(status || "--").replace(/_/g, " ");
}

function liquidColor(fill) {
  if (fill >= 80) return "linear-gradient(180deg, #f87171, #dc2626)";
  if (fill >= 60) return "linear-gradient(180deg, #fbbf24, #f59e0b)";
  return "linear-gradient(180deg, #60a5fa, #2563eb)";
}

function updateLatest(latest, stats) {
  const fill = numberValue(latest.fill_percent);
  const distance = numberValue(latest.distance_cm);
  const odor = numberValue(latest.odor);
  const temp = numberValue(latest.temperature_c);
  const humidity = numberValue(latest.humidity_percent);
  const status = prettyStatus(latest.status);
  const alertText = latest.alert || "No alert";

  el("statusValue").textContent = status;
  el("statusValue").className = statusClass(latest.status);
  el("alertText").textContent = alertText;
  el("fillValue").textContent = `${fill.toFixed(1)}%`;
  el("distanceValue").textContent = `${distance.toFixed(1)} cm`;
  el("odorValue").textContent = odor.toFixed(0);
  el("tempValue").textContent = `${temp.toFixed(1)} °C`;
  el("humidityValue").textContent = `${humidity.toFixed(1)}%`;
  el("totalValue").textContent = stats?.total_readings ?? latestReadings.length;
  el("alertsValue").textContent = stats?.alerts ?? latestReadings.filter((r) => String(r.alert || "").startsWith("ALERT")).length;

  el("fillBig").textContent = `${fill.toFixed(1)}%`;
  el("locationText").textContent = `Location: ${latest.location || "--"}`;
  el("timestampText").textContent = `Last updated: ${latest.timestamp || "--"}`;
  el("sourceText").textContent = `Source: ${latest.source || "--"}`;
  el("binBadge").textContent = latest.bin_id || "BIN-001";

  const liquid = el("binLiquid");
  liquid.style.height = `${Math.max(0, Math.min(100, fill))}%`;
  liquid.style.background = liquidColor(fill);
}

function updateThresholdForm(thresholds = {}) {
  if (thresholds.bin_height_cm !== undefined) el("binHeight").value = thresholds.bin_height_cm;
  if (thresholds.warning_percent !== undefined) el("warningPercent").value = thresholds.warning_percent;
  if (thresholds.full_alert_percent !== undefined) el("fullPercent").value = thresholds.full_alert_percent;
  if (thresholds.odor_alert !== undefined) el("odorAlert").value = thresholds.odor_alert;
  if (thresholds.temperature_alert_c !== undefined) el("temperatureAlert").value = thresholds.temperature_alert_c;
  if (thresholds.humidity_alert_percent !== undefined) el("humidityAlert").value = thresholds.humidity_alert_percent;
}

function updateLogs(readings) {
  const body = el("logsBody");
  if (!Array.isArray(readings) || readings.length === 0) {
    body.innerHTML = `<tr><td colspan="7">No readings yet</td></tr>`;
    return;
  }

  body.innerHTML = readings.slice().reverse().map((r) => {
    const fill = numberValue(r.fill_percent).toFixed(1);
    const distance = numberValue(r.distance_cm).toFixed(1);
    const status = prettyStatus(r.status);
    return `
      <tr>
        <td>${r.timestamp || "--"}</td>
        <td>${r.bin_id || "--"}</td>
        <td>${r.location || "--"}</td>
        <td>${distance} cm</td>
        <td>${fill}%</td>
        <td class="${statusClass(r.status)}"><strong>${status}</strong></td>
        <td>${r.alert || "--"}</td>
      </tr>`;
  }).join("");
}

function drawChart(readings) {
  const canvas = el("trendChart");
  const ctx = canvas.getContext("2d");
  const width = canvas.width;
  const height = canvas.height;
  const pad = 44;

  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "#fbfdff";
  ctx.fillRect(0, 0, width, height);

  ctx.strokeStyle = "#d9e2ec";
  ctx.lineWidth = 1;
  ctx.font = "14px system-ui";
  ctx.fillStyle = "#637083";

  for (let i = 0; i <= 4; i++) {
    const y = pad + ((height - pad * 2) * i) / 4;
    ctx.beginPath();
    ctx.moveTo(pad, y);
    ctx.lineTo(width - pad, y);
    ctx.stroke();
    const label = `${100 - i * 25}%`;
    ctx.fillText(label, 8, y + 4);
  }

  const data = (readings || []).slice(-25).map((r) => numberValue(r.fill_percent));
  if (data.length === 0) {
    ctx.fillText("No readings available", pad, height / 2);
    return;
  }

  function xAt(i) {
    if (data.length === 1) return width / 2;
    return pad + ((width - pad * 2) * i) / (data.length - 1);
  }

  function yAt(value) {
    return height - pad - ((height - pad * 2) * Math.max(0, Math.min(100, value))) / 100;
  }

  ctx.strokeStyle = "#2563eb";
  ctx.lineWidth = 4;
  ctx.beginPath();
  data.forEach((value, i) => {
    const x = xAt(i);
    const y = yAt(value);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  data.forEach((value, i) => {
    const x = xAt(i);
    const y = yAt(value);
    ctx.beginPath();
    ctx.fillStyle = value >= 80 ? "#dc2626" : value >= 60 ? "#f59e0b" : "#2563eb";
    ctx.arc(x, y, 5, 0, Math.PI * 2);
    ctx.fill();
  });
}

async function testBackend() {
  try {
    await api("/health");
    setBackendStatus(true, "Backend connected");
    return true;
  } catch (error) {
    setBackendStatus(false, `Backend error: ${error.message}`);
    return false;
  }
}

async function refreshDashboard() {
  try {
    const data = await api("/dashboard-data");
    latestReadings = data.readings || [];
    updateLatest(data.latest || {}, data.stats || {});
    updateLogs(latestReadings);
    updateThresholdForm(data.thresholds || {});
    drawChart(latestReadings);
    setBackendStatus(true, "Backend connected");
  } catch (error) {
    setBackendStatus(false, `Backend error: ${error.message}`);
    drawChart(latestReadings);
  }
}

async function simulate(mode) {
  el("simulationNotice").textContent = `Creating ${mode.replace("_", " ")} simulation...`;
  try {
    const reading = await api(`/simulate/${mode}`);
    el("simulationNotice").textContent = `Saved ${prettyStatus(reading.status)} reading for ${reading.bin_id}.`;
    await refreshDashboard();
  } catch (error) {
    el("simulationNotice").textContent = `Simulation failed: ${error.message}`;
  }
}

function collectNumber(id) {
  const value = Number(el(id).value);
  if (!Number.isFinite(value)) throw new Error(`Invalid value in ${id}`);
  return value;
}

async function submitManual(event) {
  event.preventDefault();
  const payload = {
    bin_id: el("manualBinId").value.trim() || "BIN-001",
    location: el("manualLocation").value.trim() || "Campus Gate",
    distance_cm: collectNumber("manualDistance"),
    odor: collectNumber("manualOdor"),
    temperature_c: collectNumber("manualTemp"),
    humidity_percent: collectNumber("manualHumidity"),
    source: "manual"
  };

  try {
    await api("/manual-reading", { method: "POST", body: JSON.stringify(payload) });
    await refreshDashboard();
  } catch (error) {
    window.alert(`Manual reading failed: ${error.message}`);
  }
}

async function submitThresholds(event) {
  event.preventDefault();
  const payload = {
    bin_height_cm: collectNumber("binHeight"),
    warning_percent: collectNumber("warningPercent"),
    full_alert_percent: collectNumber("fullPercent"),
    odor_alert: collectNumber("odorAlert"),
    temperature_alert_c: collectNumber("temperatureAlert"),
    humidity_alert_percent: collectNumber("humidityAlert")
  };

  if (payload.warning_percent >= payload.full_alert_percent) {
    window.alert("Warning percentage must be less than full alert percentage.");
    return;
  }

  try {
    await api("/thresholds", { method: "POST", body: JSON.stringify(payload) });
    await refreshDashboard();
  } catch (error) {
    window.alert(`Threshold update failed: ${error.message}`);
  }
}

async function clearLogs() {
  if (!window.confirm("Clear all backend CSV readings?")) return;
  try {
    await api("/clear", { method: "DELETE" });
    latestReadings = [];
    await refreshDashboard();
  } catch (error) {
    window.alert(`Clear failed: ${error.message}`);
  }
}

function openReport(path) {
  window.open(`${getBackendUrl()}${path}`, "_blank");
}

function setupEvents() {
  const stored = localStorage.getItem(STORAGE_KEY);
  el("backendUrl").value = stored || DEFAULT_BACKEND;

  el("saveBackendBtn").addEventListener("click", () => {
    localStorage.setItem(STORAGE_KEY, getBackendUrl());
    refreshDashboard();
  });
  el("testBackendBtn").addEventListener("click", testBackend);
  el("refreshBtn").addEventListener("click", refreshDashboard);
  el("csvBtn").addEventListener("click", () => openReport("/report/csv"));
  el("pdfBtn").addEventListener("click", () => openReport("/report/pdf"));
  el("clearBtn").addEventListener("click", clearLogs);

  document.querySelectorAll("[data-mode]").forEach((button) => {
    button.addEventListener("click", () => simulate(button.dataset.mode));
  });

  el("manualForm").addEventListener("submit", submitManual);
  el("thresholdForm").addEventListener("submit", submitThresholds);
}

setupEvents();
refreshDashboard();
setInterval(refreshDashboard, 5000);
