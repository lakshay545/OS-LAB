# AI Process Scheduler

A beginner-friendly, runnable prototype that compares classic CPU scheduling algorithms and uses a small machine-learning model to recommend a scheduling policy for a workload.

## What it includes

- FCFS, non-preemptive SJF, non-preemptive Priority, and Round Robin scheduling.
- Waiting time, turnaround time, response time, CPU utilization, throughput, and a Gantt chart.
- A Random Forest classifier trained on synthetic workload examples to recommend a scheduling policy.
- FastAPI backend with a simple browser UI.
- Sample workload and automated tests.

> Educational simulator, not a replacement for the Linux kernel scheduler. The ML model recommends among policies; it does not directly control the host CPU.

## Requirements

- Python 3.10+
- pip

## Run on Windows

```powershell
cd ai_process_scheduler
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python train_model.py
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Run on Linux / macOS

```bash
cd ai_process_scheduler
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python train_model.py
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Input format

Each process has:
- `pid`: unique process label
- `arrival_time`: time at which it enters the ready queue
- `burst_time`: CPU time required
- `priority`: lower number means higher priority

Round Robin additionally uses a positive `quantum`.

## API

- `GET /api/health`
- `POST /api/simulate`

Example:

```json
{
  "processes": [
    {"pid":"P1","arrival_time":0,"burst_time":7,"priority":2},
    {"pid":"P2","arrival_time":2,"burst_time":4,"priority":1},
    {"pid":"P3","arrival_time":3,"burst_time":1,"priority":3}
  ],
  "quantum": 2
}
```

The response includes metrics and Gantt segments for all algorithms, plus the ML recommendation.

## Project structure

```text
ai_process_scheduler/
├── app/
│   ├── main.py
│   ├── scheduler.py
│   ├── recommender.py
│   └── static/
│       ├── index.html
│       ├── style.css
│       └── app.js
├── tests/
│   └── test_scheduler.py
├── data/
│   └── sample_workload.json
├── train_model.py
├── requirements.txt
└── README.md
```

## How the ML recommendation works

The training script generates synthetic workloads, runs each scheduling algorithm, and labels the algorithm with the best weighted score. A Random Forest learns from workload features such as process count, burst-time variation, arrival-time spread, and priority variation. This is a demonstration model: validate it on realistic traces before making performance claims.
