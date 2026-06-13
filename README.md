# Internet of Things - Smart Waste Management & Bin Level Detection System

## 📌 Project Overview

The **Smart Waste Management & Bin Level Detection System** is an IoT-based project that monitors garbage bin fill levels in real time. The system uses ultrasonic distance readings to calculate the bin fill percentage, detects full or nearly full bins, generates alerts, stores logs, and displays all data on a web dashboard.

This project is designed for smart cities, colleges, campuses, malls, railway stations, airports, and municipal waste collection systems. It helps reduce unnecessary waste collection trips, prevents bin overflow, improves hygiene, and supports efficient waste management.

The project supports both:

* **Hardware Implementation** using ESP32 and sensors
* **Virtual Simulation** for students without actual IoT hardware

---

## 🎯 Objective

The main objective of this project is to develop an IoT-enabled smart waste monitoring system that can:

* Monitor garbage bin fill level
* Calculate fill percentage using ultrasonic distance
* Display real-time bin status on a dashboard
* Generate alerts when the bin is nearly full or full
* Store waste bin readings in CSV format
* Generate CSV and PDF reports
* Support virtual simulation without hardware
* Help optimize waste collection decisions

---

## ❓ Problem Statement

Traditional waste collection systems usually follow fixed schedules. This creates several problems:

* Bins may overflow before collection
* Empty or half-filled bins may be collected unnecessarily
* Fuel and labor costs increase
* Manual checking of bins is time-consuming
* Poor waste collection affects cleanliness and hygiene
* Municipal waste collection becomes inefficient

This project solves these problems by providing real-time bin level monitoring and alert-based waste collection.

---

## 💡 Proposed Solution

The system uses an ultrasonic sensor to measure the distance between the bin lid and the waste surface.

As the bin fills, the measured distance decreases. Based on the bin height and measured distance, the system calculates the fill percentage.

### Fill Percentage Formula

```text
Fill Percentage = ((Bin Height - Measured Distance) / Bin Height) × 100
```

Based on the calculated fill percentage, the bin status is classified as:

```text
Empty
Half Full
Nearly Full
Full
```

When the fill percentage crosses the alert threshold, the system generates an alert on the dashboard.

---

## 🏗️ System Architecture

```text
Ultrasonic Sensor / Virtual Simulation
                ↓
ESP32 / FastAPI Backend
                ↓
Distance Measurement
                ↓
Fill Percentage Calculation
                ↓
Threshold Comparison
                ↓
Alert Generation
                ↓
CSV Data Logging
                ↓
Web Dashboard
                ↓
CSV / PDF Report Download
```

---

## ⚙️ Technologies Used

### Backend

* Python
* FastAPI
* Uvicorn
* Pydantic
* CSV file handling
* ReportLab for PDF reports

### Frontend

* HTML
* CSS
* JavaScript
* Chart.js
* REST API integration

### IoT Hardware

* ESP32
* HC-SR04 Ultrasonic Sensor
* MQ Gas Sensor
* DHT11 / DHT22 Sensor
* Buzzer
* LED indicators
* Power supply

---

## 🔩 Hardware Components

| Component                 | Description                                            |
| ------------------------- | ------------------------------------------------------ |
| ESP32                     | Wi-Fi enabled microcontroller used to send sensor data |
| HC-SR04 Ultrasonic Sensor | Measures distance from bin lid to waste surface        |
| MQ Gas Sensor             | Detects odor or gas level near the bin                 |
| DHT11 / DHT22 Sensor      | Measures temperature and humidity                      |
| Buzzer                    | Gives local alert when bin is full                     |
| LED Indicator             | Shows bin status visually                              |
| Power Supply              | Provides power to the circuit                          |

---

## 🔌 Circuit Connections

### HC-SR04 Ultrasonic Sensor with ESP32

| HC-SR04 Pin | ESP32 Pin |
| ----------- | --------- |
| VCC         | 5V        |
| GND         | GND       |
| TRIG        | GPIO 5    |
| ECHO        | GPIO 18   |

> Note: ESP32 works on 3.3V logic. Use a voltage divider on the ECHO pin when connecting the HC-SR04 sensor.

### Optional Sensor Connections

| Component        | ESP32 Pin |
| ---------------- | --------- |
| MQ Gas Sensor AO | GPIO 34   |
| DHT11 DATA       | GPIO 4    |
| Buzzer           | GPIO 23   |
| LED              | GPIO 2    |

---

## ✨ Features

* Real-time bin fill monitoring
* Ultrasonic distance calculation
* Fill percentage calculation
* Empty, Half Full, Nearly Full, and Full status detection
* Odor / gas level monitoring
* Temperature and humidity monitoring
* Threshold-based alert system
* Dashboard visualization
* Manual reading entry
* Virtual simulation support
* CSV log storage
* PDF report generation
* CSV report download
* Clear logs option
* Backend API documentation
* GitHub-ready project structure

---

## 📊 Dashboard Features

The dashboard displays:

* Backend connection status
* Bin status
* Fill level percentage
* Ultrasonic distance
* Odor / gas value
* Temperature
* Humidity
* Total readings
* Alert count
* Latest bin information
* Fill level trend chart
* Recent waste bin logs
* Simulation buttons
* Manual reading form
* Threshold settings
* CSV download button
* PDF download button
* Clear logs button

---

## 🧪 Virtual Simulation

This project includes virtual simulation for students who do not have actual hardware.

Available simulation modes:

```text
Empty Bin
Half Filled Bin
Nearly Full Bin
Full Bin
Random Reading
```

Each simulation creates a new reading, stores it in the backend CSV file, updates the dashboard, and generates alerts if needed.

---

## 📁 Project Folder Structure

```text
Internet-of-Things-Smart-Waste-Management-Bin-Level-Detection-System/
│
├── smart_waste_backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── run_backend.bat
│   ├── data/
│   │   └── waste_readings.csv
│   └── reports/
│
├── smart_waste_frontend/
│   ├── index.html
│   ├── run_frontend.bat
│   └── assets/
│       ├── styles.css
│       └── app.js
│
├── arduino_code/
│   └── smart_waste_esp32.ino
│
├── images/
│   ├── dashboard.png
│   ├── backend_running.png
│   ├── api_docs.png
│   ├── full_bin_alert.png
│   └── circuit_diagram.png
│
├── docs/
│   └── project_report.pdf
│
├── LICENSE
└── README.md
```

---

## 🚀 Backend Setup and Execution

### Step 1: Install Python 3.12

Python 3.12 is recommended for this project.

### Step 2: Open PowerShell and run the backend

```powershell
cd "C:\Projects\IOT\smart_waste_backend"

py -3.12 -m venv .venv

.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Backend will run at:

```text
http://127.0.0.1:8000
```

API documentation will be available at:

```text
http://127.0.0.1:8000/docs
```

---

## 🌐 Frontend Setup and Execution

Open a new PowerShell window and run:

```powershell
cd "C:\Projects\IOT\smart_waste_frontend"

py -m http.server 5500 --bind 127.0.0.1
```

Open the frontend in your browser:

```text
http://127.0.0.1:5500
```

Make sure the backend is already running at:

```text
http://127.0.0.1:8000
```

---

## 🔗 API Endpoints

| Method | Endpoint                | Description                  |
| ------ | ----------------------- | ---------------------------- |
| GET    | `/health`               | Checks backend connection    |
| GET    | `/latest`               | Gets latest bin reading      |
| GET    | `/readings`             | Gets all stored readings     |
| GET    | `/dashboard-data`       | Gets complete dashboard data |
| GET    | `/bins`                 | Gets bin information         |
| POST   | `/reading`              | Adds manual sensor reading   |
| POST   | `/simulate/empty`       | Simulates empty bin          |
| POST   | `/simulate/half`        | Simulates half-filled bin    |
| POST   | `/simulate/nearly-full` | Simulates nearly full bin    |
| POST   | `/simulate/full`        | Simulates full bin           |
| POST   | `/simulate/random`      | Simulates random bin reading |
| GET    | `/report/csv`           | Downloads CSV report         |
| GET    | `/report/pdf`           | Downloads PDF report         |
| DELETE | `/clear-logs`           | Clears stored logs           |

---

## 📄 Sample Output

```text
Bin ID: BIN-003
Location: Canteen Area
Distance: 4.0 cm
Fill Level: 86.7%
Status: FULL
Alert: ALERT: Fill level 86.7% >= 80.0%
Odor/Gas: 780
Temperature: 33.0 °C
Humidity: 68.0%
```

---

## 📈 Sample Dashboard Status

```text
Backend connected
Bin Status: FULL
Fill Level: 86.7%
Distance: 4.0 cm
Alert Count: 1
Total Readings: 4
```

---

## 🧾 Report Generation

The system can generate:

* CSV report
* PDF report

Reports include:

* Timestamp
* Bin ID
* Location
* Distance reading
* Fill percentage
* Bin status
* Alert message
* Odor / gas value
* Temperature
* Humidity

---


## 🧠 IoT Concepts Demonstrated

This project demonstrates the following IoT concepts:

* Sensor data collection
* Distance measurement
* Fill level calculation
* Microcontroller-based monitoring
* Real-time dashboard integration
* REST API communication
* Threshold-based alert system
* Data logging
* Report generation
* Virtual IoT simulation

---

## 🏭 Industry Relevance

Smart waste monitoring systems are used in:

* Smart cities
* Municipal corporations
* Airports
* Railway stations
* Shopping malls
* Smart campuses
* Corporate parks
* Waste collection companies

Such systems help reduce waste collection cost, prevent overflow, improve cleanliness, and support smart city development.

---

## 🔮 Future Improvements

* Add GPS location for each bin
* Add route optimization for garbage trucks
* Add mobile app notifications
* Add SMS and email alerts
* Add cloud database storage
* Add multiple smart bin monitoring
* Add map-based dashboard
* Add AI-based fill prediction
* Add solar-powered smart bin unit
* Add camera-based waste classification

---

## 🎤 Interview Questions and Answers

### 1. Explain your Smart Waste Management project.

This project is an IoT-based Smart Waste Management System that monitors garbage bin fill levels using ultrasonic sensor readings. The system calculates the fill percentage, shows the bin status on a dashboard, stores logs, and generates alerts when the bin is nearly full or full. It also supports virtual simulation for students who do not have actual IoT hardware.

### 2. What problem does this project solve?

This project solves the problem of inefficient waste collection. Instead of collecting waste on fixed schedules, authorities can collect bins only when they are nearly full, reducing fuel cost, labor cost, and overflow problems.

### 3. Which sensor is used for bin level detection?

The HC-SR04 ultrasonic sensor is used to measure the distance between the sensor mounted on the bin lid and the waste surface inside the bin.

### 4. Why is ESP32 used in this project?

ESP32 is used because it has built-in Wi-Fi, low cost, good processing power, and is suitable for IoT applications that require wireless data transmission.

### 5. How is the fill percentage calculated?

The system uses the total bin height and the measured distance from the ultrasonic sensor.

```text
Fill Percentage = ((Bin Height - Measured Distance) / Bin Height) × 100
```

### 6. What happens when the bin becomes full?

When the fill percentage crosses the full alert threshold, the dashboard displays an alert. In hardware implementation, a buzzer or LED can also be activated.

### 7. How does IoT help in this project?

IoT helps by collecting sensor data from the bin and sending it to a dashboard where users can monitor bin status remotely in real time.

### 8. What outputs does the system generate?

The system generates distance readings, fill percentage, bin status, alert messages, CSV logs, PDF reports, and dashboard charts.

### 9. What challenges can occur in this project?

Challenges include ultrasonic sensor calibration, irregular waste surfaces, false reflections, Wi-Fi connectivity issues, power supply problems, and selecting proper alert thresholds.

### 10. How can this project be improved in the future?

This project can be improved by adding GPS tracking, route optimization, mobile app alerts, cloud database storage, AI-based fill prediction, and multi-bin monitoring.

---

## ✅ Conclusion

The **Smart Waste Management & Bin Level Detection System** is a practical IoT project that solves a real-world waste collection problem. It combines sensors, backend APIs, dashboard visualization, alerts, logs, reports, and simulation. The project is beginner-friendly, hardware-compatible, simulation-ready, GitHub-ready, and suitable for college submission and interviews.

---


---

## 👨‍💻 Author

**Prasad Shelar**



## 📜 License

This project is created for educational and academic purposes. You are free to use, modify, and distribute this project for educational and personal learning purposes.


---


---

