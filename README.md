# 🌊 Flood Monitoring & Prediction System

A real-time flood monitoring dashboard built using IoT, Firebase, and React, designed to track water levels, visualize trends, and support future flood prediction using machine learning.

🔴 **Live Demo:** [https://river-flood-monitoring.vercel.app](https://river-flood-monitoring.vercel.app)

---

## 📌 Overview

The Flood Monitoring System continuously collects water level data from sensors connected via a GSM/4G module.  
This data is stored in Firebase Realtime Database and visualized on a modern, single-screen React dashboard.

The system is designed to help in:
- Early flood detection
- Real-time monitoring
- Historical trend analysis
- Future flood risk prediction

---

## 🏗️ System Architecture

```
Float–Pulley–Encoder Sensor
         ↓
  ESP32 Microcontroller
         ↓
  4G / GSM Module
         ↓
  Firebase Realtime Database
         ↓
     React Dashboard
      (Vercel)
         ↓
  Random Forest ML Model
  (15-min ahead prediction)
```

---

## ⚙️ Tech Stack

### Frontend
- React.js
- Recharts (data visualization)
- Modern UI with single-screen layout

### Backend / Cloud
- Firebase Realtime Database

### IoT
- ESP32 Microcontroller
- GSM / 4G Module (EC200U-CN)
- Float–Timing Pulley Mechanism
- Incremental Rotary Encoder
- 10W Solar Panel + 12V 90Wh Battery

### Machine Learning
- Python
- Scikit-learn (Random Forest Regressor)
- Sliding Window Feature Engineering
- 15-minute ahead forecasting

---

## ✨ Features

### ✅ Implemented
- Real-time water level monitoring
- Automatic history logging
- Live trend graph
- Status classification (SAFE / WARNING / DANGER)
- Min & Max water level tracking
- Threshold indicators on graph
- Flood alert banner for danger levels
- Fixed location display (Solapur, Maharashtra)
- Live system time display
- Single-page dashboard (no scrolling)

### 🔮 Planned
- ML-based water level prediction card on dashboard
- Rainfall data integration using Weather APIs
- Flood risk forecasting
- Multi-location monitoring support
- SMS / push notification alerts

---

## 🧠 Machine Learning Model

The prediction module uses historical river water-level data with a **sliding window** approach to forecast short-term water level changes using **Random Forest Regression**.

### Feature Vector
```
x(t) = [L(t-10), L(t-9), ..., L(t-1), hour(t), month(t)]
```
Each sample uses the **last 10 water level readings** + 2 temporal features (hour of day, month of year).

### Model Configuration
| Parameter | Value |
|---|---|
| Algorithm | Random Forest Regressor |
| Number of Trees | 100 |
| Sliding Window Size | 10 readings |
| Total Features per Sample | 12 |
| Train / Test Split | 80% / 20% |
| Forecast Horizon | 15 minutes |

### Performance (Test Set, n = 523)
| Metric | Value |
|---|---|
| MAE | 0.0743 m (7.43 cm) |
| RMSE | 0.1124 m (11.24 cm) |
| R² | 0.9976 |
| MAPE | 0.02% |
| 95th Percentile Error | 22.09 cm |

### Model Comparison
| Model | MAE (m) | RMSE (m) | R² |
|---|---|---|---|
| Linear Regression | 0.0537 | 0.0840 | 0.9987 |
| Decision Tree | 0.1324 | 0.2386 | 0.9893 |
| **Random Forest** | **0.0743** | **0.1124** | **0.9976** |
| XGBoost | 0.0870 | 0.1355 | 0.9965 |

Random Forest was selected for its balance of accuracy, robustness to noisy sensor readings, and computational efficiency.

### Flood Alert Thresholds
```
≥ 439.5 m        →  🔴 DANGER
439.2 – 439.5 m  →  🟡 WARNING
< 439.2 m        →  🟢 NORMAL
```

---

## 🔐 Firebase Configuration

Firebase config is stored in `src/firebase.js` and is excluded from version control via `.gitignore`.

Create your own `src/firebase.js`:

```js
import { initializeApp } from "firebase/app";
import { getDatabase } from "firebase/database";

const firebaseConfig = {
  apiKey: "YOUR_API_KEY",
  authDomain: "YOUR_AUTH_DOMAIN",
  databaseURL: "YOUR_DATABASE_URL",
  projectId: "YOUR_PROJECT_ID",
  storageBucket: "YOUR_STORAGE_BUCKET",
  messagingSenderId: "YOUR_MESSAGING_SENDER_ID",
  appId: "YOUR_APP_ID"
};

const app = initializeApp(firebaseConfig);
export const database = getDatabase(app);
```

---

## 🚀 Getting Started

### Prerequisites
- Node.js ≥ 16
- Firebase project with Realtime Database enabled

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/flood-monitoring.git
cd flood-monitoring

# Install dependencies
npm install

# Add your Firebase config (see above)

# Start the development server
npm start
```

App runs at `http://localhost:3000`

### Build for Production
```bash
npm run build
```

---

## 📁 Project Structure

```
flood-monitoring/
├── public/
├── src/
│   ├── components/       # Dashboard UI components
│   ├── firebase.js       # Firebase config (git ignored)
│   ├── App.js
│   └── index.js
├── .gitignore
├── package.json
└── README.md
```

---

## 📊 Hardware Accuracy

| Metric | Value |
|---|---|
| Encoder Accuracy | 99.12% |
| Water Level Mean Error | 1.84 cm |
| Avg Transmission Delay | ~6 seconds |
| Battery Backup (no solar) | ~85 hours |
| Continuous Uptime Tested | 24 hours |

---


