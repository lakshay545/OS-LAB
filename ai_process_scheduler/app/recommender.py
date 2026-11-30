from __future__ import annotations
import os
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "scheduler_model.joblib")
LABELS = ["FCFS", "SJF", "Priority", "Round Robin"]

def workload_features(processes):
    bursts = np.array([p["burst_time"] for p in processes], dtype=float)
    arrivals = np.array([p["arrival_time"] for p in processes], dtype=float)
    priorities = np.array([p.get("priority", 1) for p in processes], dtype=float)
    return [[
        len(processes),
        float(np.mean(bursts)),
        float(np.std(bursts)),
        float(np.max(bursts) - np.min(bursts)),
        float(np.std(arrivals)),
        float(np.std(priorities)),
        float(np.mean(bursts) / (np.mean(arrivals) + 1.0)),
    ]]

def recommend(processes, results):
    try:
        import joblib
        if os.path.exists(MODEL_PATH):
            model = joblib.load(MODEL_PATH)
            prediction = str(model.predict(workload_features(processes))[0])
            return {"algorithm": prediction, "method": "Random Forest model"}
    except Exception:
        pass
    # Deterministic fallback: choose the lowest average waiting time.
    chosen = min(results, key=lambda name: results[name]["averages"]["waiting_time"])
    return {"algorithm": chosen, "method": "best average waiting time (fallback)", "note": "Run python train_model.py to enable the trained ML model."}
