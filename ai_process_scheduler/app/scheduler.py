from __future__ import annotations
from collections import deque
from typing import Any

def _validate(processes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not processes:
        raise ValueError("Add at least one process.")
    seen = set()
    clean = []
    for p in processes:
        pid = str(p["pid"]).strip()
        arrival, burst, priority = int(p["arrival_time"]), int(p["burst_time"]), int(p.get("priority", 1))
        if not pid or pid in seen:
            raise ValueError("Process IDs must be non-empty and unique.")
        if arrival < 0 or burst <= 0:
            raise ValueError("Arrival time must be >= 0 and burst time must be > 0.")
        seen.add(pid)
        clean.append({"pid": pid, "arrival_time": arrival, "burst_time": burst, "priority": priority})
    return clean

def _metrics(processes, completion, first_start, segments):
    rows = []
    total_burst = sum(p["burst_time"] for p in processes)
    for p in processes:
        pid = p["pid"]
        ct = completion[pid]
        tat = ct - p["arrival_time"]
        wt = tat - p["burst_time"]
        rt = first_start[pid] - p["arrival_time"]
        rows.append({
            "pid": pid, "arrival_time": p["arrival_time"], "burst_time": p["burst_time"],
            "priority": p["priority"], "completion_time": ct,
            "turnaround_time": tat, "waiting_time": wt, "response_time": rt
        })
    makespan = max((s["end"] for s in segments), default=0)
    busy = sum(s["end"] - s["start"] for s in segments)
    return {
        "processes": rows,
        "averages": {
            "waiting_time": round(sum(x["waiting_time"] for x in rows) / len(rows), 2),
            "turnaround_time": round(sum(x["turnaround_time"] for x in rows) / len(rows), 2),
            "response_time": round(sum(x["response_time"] for x in rows) / len(rows), 2),
        },
        "cpu_utilization": round((total_burst / makespan) * 100, 2) if makespan else 0,
        "throughput": round(len(processes) / makespan, 4) if makespan else 0,
        "gantt": segments
    }

def _add_segment(segments, pid, start, end):
    if end <= start:
        return
    if segments and segments[-1]["pid"] == pid and segments[-1]["end"] == start:
        segments[-1]["end"] = end
    else:
        segments.append({"pid": pid, "start": start, "end": end})

def fcfs(raw):
    ps = _validate(raw)
    ordered = sorted(ps, key=lambda p: (p["arrival_time"], p["pid"]))
    t, completion, first, seg = 0, {}, {}, []
    for p in ordered:
        t = max(t, p["arrival_time"])
        first[p["pid"]] = t
        end = t + p["burst_time"]
        _add_segment(seg, p["pid"], t, end)
        t = end
        completion[p["pid"]] = t
    return _metrics(ps, completion, first, seg)

def sjf(raw):
    ps = _validate(raw)
    remaining = {p["pid"]: p["burst_time"] for p in ps}
    by_id = {p["pid"]: p for p in ps}
    t, completion, first, seg = 0, {}, {}, []
    while len(completion) < len(ps):
        ready = [p for p in ps if p["pid"] not in completion and p["arrival_time"] <= t]
        if not ready:
            t = min(p["arrival_time"] for p in ps if p["pid"] not in completion)
            continue
        p = min(ready, key=lambda x: (remaining[x["pid"]], x["arrival_time"], x["pid"]))
        pid = p["pid"]
        first[pid] = t
        end = t + remaining[pid]
        _add_segment(seg, pid, t, end)
        t = end
        completion[pid] = t
    return _metrics(ps, completion, first, seg)

def priority_scheduling(raw):
    ps = _validate(raw)
    t, completion, first, seg = 0, {}, {}, []
    while len(completion) < len(ps):
        ready = [p for p in ps if p["pid"] not in completion and p["arrival_time"] <= t]
        if not ready:
            t = min(p["arrival_time"] for p in ps if p["pid"] not in completion)
            continue
        p = min(ready, key=lambda x: (x["priority"], x["arrival_time"], x["pid"]))
        pid = p["pid"]
        first[pid] = t
        end = t + p["burst_time"]
        _add_segment(seg, pid, t, end)
        t = end
        completion[pid] = t
    return _metrics(ps, completion, first, seg)

def round_robin(raw, quantum=2):
    ps = _validate(raw)
    quantum = int(quantum)
    if quantum <= 0:
        raise ValueError("Time quantum must be greater than zero.")
    ordered = sorted(ps, key=lambda p: (p["arrival_time"], p["pid"]))
    remaining = {p["pid"]: p["burst_time"] for p in ps}
    completion, first, seg = {}, {}, []
    q, idx, t = deque(), 0, 0
    while len(completion) < len(ps):
        if not q and idx < len(ordered) and t < ordered[idx]["arrival_time"]:
            t = ordered[idx]["arrival_time"]
        while idx < len(ordered) and ordered[idx]["arrival_time"] <= t:
            q.append(ordered[idx]["pid"])
            idx += 1
        if not q:
            continue
        pid = q.popleft()
        if pid not in first:
            first[pid] = t
        run = min(quantum, remaining[pid])
        end = t + run
        _add_segment(seg, pid, t, end)
        t = end
        remaining[pid] -= run
        while idx < len(ordered) and ordered[idx]["arrival_time"] <= t:
            q.append(ordered[idx]["pid"])
            idx += 1
        if remaining[pid] > 0:
            q.append(pid)
        else:
            completion[pid] = t
    return _metrics(ps, completion, first, seg)

ALGORITHMS = {
    "FCFS": fcfs,
    "SJF": sjf,
    "Priority": priority_scheduling,
}

def run_all(processes, quantum=2):
    results = {name: fn(processes) for name, fn in ALGORITHMS.items()}
    results["Round Robin"] = round_robin(processes, quantum)
    return results
