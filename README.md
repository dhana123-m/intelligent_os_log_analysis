# Intelligent OS Log Analysis

An end-to-end system for parsing Windows event logs, detecting anomalies and
predicting failures with machine learning, mining recurring event patterns, and
surfacing the results through a Flask API, a live dashboard and alerts.

## Features

- **Log parsing** – normalises raw Windows Event Viewer CSV exports.
- **Preprocessing** – cleans timestamps, event IDs and message text into a
  model-ready dataset.
- **ML models** – a Random Forest for failure prediction and an Isolation Forest
  for anomaly / suspicious-event detection.
- **Pattern mining** – Apriori frequent-event mining plus regex keyword counters
  (failed, denied, error, crash).
- **Real-time monitoring** – watches the log file and scores new rows as they
  arrive, including failed-login burst detection.
- **Alerts & severity** – combines both model outputs into a `LOW` / `MEDIUM` /
  `HIGH` / `CRITICAL` severity and writes alerts to the database.
- **Dashboard** – a small HTML/CSS/JS frontend that polls the API.

## Architecture

```
raw Windows logs (CSV)
        │
        ▼
logs_parser/  ──►  data/processed_logs/parsed_logs.csv
        │
        ▼
preprocess_logs.py ──► data/datasets/training_data.csv
        │
        ├──► ml_models/  (train + evaluate)
        ├──► pattern_mining/  (Apriori + regex)
        ▼
backend/app.py (Flask API) ──► MySQL ──► frontend/
        ▲
logs_parser/realtime_processor.py + file_watcher.py
```

## Project structure

| Path | Purpose |
| --- | --- |
| `logs_parser/` | Parse, preprocess and stream logs (`parse_windows_logs.py`, `preprocess_logs.py`, `realtime_processor.py`, `file_watcher.py`) |
| `ml_models/` | Training and evaluation scripts, saved models in `ml_models/models/` |
| `pattern_mining/` | Frequent pattern mining and regex detection |
| `alerts/` | Alert message generation |
| `backend/` | Flask API (`app.py`) |
| `database/` | MySQL connection config and `schema.sql` |
| `frontend/` | Dashboard (`index.html`, `style.css`, `script.js`) |
| `data/` | Raw logs, processed logs and training datasets |

## Requirements

- Python 3.10+
- MySQL server
- Packages: `pandas`, `numpy`, `scikit-learn`, `mlxtend`,
  `mysql-connector-python`, `flask`, `flask-cors`, `matplotlib`, `seaborn`,
  `joblib`, `watchdog`

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Database setup

1. Create the database and tables:

   ```bash
   mysql -u root -p < database/schema.sql
   ```

   (create the `os_log_analysis` database first if it does not exist)

2. Update the credentials in `database/db_config.py` to match your MySQL
   instance.

## Usage

Run the steps from the project root, in this order:

```bash
# 1. Parse and preprocess logs
python logs_parser/parse_windows_logs.py
python logs_parser/preprocess_logs.py

# 2. Train the models
python ml_models/train_failure_model.py
python ml_models/train_anomaly_model.py

# 3. Evaluate (writes charts to reports/)
python ml_models/evaluate_models.py

# 4. Mine patterns
python pattern_mining/apriori_patterns.py
python pattern_mining/regex_patterns.py

# 5. Start monitoring (optional, live scoring)
python logs_parser/file_watcher.py

# 6. Start the API
python backend/app.py
```

The saved models (`ml_models/models/*.pkl`) are committed, so the API and
real-time processor work without retraining.

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Health check message |
| GET | `/predict-test` | Score a sample event, store the prediction and any alerts |
| GET | `/latest-status` | Latest prediction and alert from the database |

The frontend serves from `frontend/index.html` and can be opened directly or
served statically while the API runs on `http://localhost:5000`.

## Tech stack

Python, pandas, scikit-learn, mlxtend, MySQL, Flask, HTML/CSS/JavaScript.

## Notes

- `database/db_config.py` contains local development credentials — replace them
  before deploying anywhere public.
- Raw log data under `data/` is sample data used for training and demos.
