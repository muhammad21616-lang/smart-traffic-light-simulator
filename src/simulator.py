from dataclasses import dataclass
import numpy as np
import pandas as pd

DIRECTIONS = ["North", "East", "South", "West"]
AXES = {"NS": ["North", "South"], "EW": ["East", "West"]}

@dataclass
class SimulationConfig:
    duration_minutes: int = 20
    arrival_rate: float = 10.0
    lanes_per_direction: int = 2
    fixed_green_seconds: int = 30
    min_green_seconds: int = 15
    max_green_seconds: int = 60
    seed: int = 42
    service_rate_per_lane: float = 0.35  # vehicles per second per lane

def generate_arrivals(cfg: SimulationConfig):
    """Generate a reproducible, shared arrival schedule for both strategies."""
    rng = np.random.default_rng(cfg.seed)
    total_seconds = cfg.duration_minutes * 60
    arrivals = {d: [[] for _ in range(cfg.lanes_per_direction)] for d in DIRECTIONS}
    vehicle_id = 1
    for second in range(total_seconds):
        for direction in DIRECTIONS:
            count = rng.poisson(cfg.arrival_rate / 60.0)
            for _ in range(count):
                lane = int(rng.integers(0, cfg.lanes_per_direction))
                arrivals[direction][lane].append((second, vehicle_id))
                vehicle_id += 1
    return arrivals, vehicle_id - 1

def _queue_count(queues):
    return sum(len(lane) for lanes in queues.values() for lane in lanes)

def run_simulation(cfg: SimulationConfig, arrivals, strategy="fixed"):
    total_seconds = cfg.duration_minutes * 60
    queues = {d: [[] for _ in range(cfg.lanes_per_direction)] for d in DIRECTIONS}
    arrival_index = {d: [0] * cfg.lanes_per_direction for d in DIRECTIONS}
    wait_samples, queue_samples, records = [], [], []
    served = 0
    current_axis = "NS"
    phase_elapsed = 0
    current_green = cfg.fixed_green_seconds if strategy == "fixed" else cfg.min_green_seconds
    green_elapsed = 0
    green_durations = []

    for t in range(total_seconds):
        # Add arrivals scheduled for this second.
        for d in DIRECTIONS:
            for lane_idx, lane_arrivals in enumerate(arrivals[d]):
                idx = arrival_index[d][lane_idx]
                while idx < len(lane_arrivals) and lane_arrivals[idx][0] == t:
                    at, vid = lane_arrivals[idx]
                    queues[d][lane_idx].append({"id": vid, "arrival": at})
                    idx += 1
                arrival_index[d][lane_idx] = idx

        # Serve each lane on the currently green axis.
        green_dirs = AXES[current_axis]
        for d in green_dirs:
            for lane in queues[d]:
                if lane:
                    capacity = cfg.service_rate_per_lane
                    # Fractional service is represented as a per-second probability.
                    # At most one vehicle per lane can depart in a second.
                    if np.random.default_rng(cfg.seed + t * 31 + DIRECTIONS.index(d)).random() < min(capacity, 1.0):
                        vehicle = lane.pop(0)
                        served += 1
                        wait = t - vehicle["arrival"]
                        wait_samples.append(wait)
                        records.append({"vehicle_id": vehicle["id"], "direction": d,
                                        "arrival_second": vehicle["arrival"], "served_second": t,
                                        "waiting_seconds": wait, "strategy": strategy})

        queue_samples.append({"time_minutes": t / 60, "queue_length": _queue_count(queues),
                              "strategy": "Fixed-time" if strategy == "fixed" else "Adaptive"})

        phase_elapsed += 1
        green_elapsed += 1
        if phase_elapsed >= current_green:
            green_durations.append(current_green)
            current_axis = "EW" if current_axis == "NS" else "NS"
            phase_elapsed = 0
            if strategy == "fixed":
                current_green = cfg.fixed_green_seconds
            else:
                ns_q = sum(len(x) for d in AXES["NS"] for x in queues[d])
                ew_q = sum(len(x) for d in AXES["EW"] for x in queues[d])
                total = ns_q + ew_q
                if total == 0:
                    current_green = cfg.min_green_seconds
                else:
                    target_q = ns_q if current_axis == "NS" else ew_q
                    ratio = target_q / total
                    current_green = int(cfg.min_green_seconds +
                                         ratio * (cfg.max_green_seconds - cfg.min_green_seconds))
                current_green = max(cfg.min_green_seconds, min(cfg.max_green_seconds, current_green))

    arrived = sum(len(lanes) for lanes in arrivals.values() for _ in [0]) # replaced below
    arrived = sum(len(lane) for lanes in arrivals.values() for lane in lanes)
    remaining = _queue_count(queues)
    avg_wait = float(np.mean(wait_samples)) if wait_samples else 0.0
    avg_queue = float(np.mean([x["queue_length"] for x in queue_samples])) if queue_samples else 0.0
    max_queue = max((x["queue_length"] for x in queue_samples), default=0)
    metrics = {
        "vehicles_arrived": int(arrived),
        "vehicles_served": int(served),
        "vehicles_remaining": int(remaining),
        "avg_wait_seconds": avg_wait,
        "avg_queue_length": avg_queue,
        "max_queue_length": int(max_queue),
        "throughput_per_minute": served / cfg.duration_minutes if cfg.duration_minutes else 0
    }
    return {
        "metrics": metrics,
        "queue_history": pd.DataFrame(queue_samples),
        "vehicle_records": pd.DataFrame(records),
        "final_queues": {d: sum(len(lane) for lane in queues[d]) for d in DIRECTIONS},
        "current_green": current_axis
    }

def run_comparison(cfg: SimulationConfig):
    arrivals, _ = generate_arrivals(cfg)
    fixed = run_simulation(cfg, arrivals, "fixed")
    adaptive = run_simulation(cfg, arrivals, "adaptive")
    qhist = pd.concat([fixed["queue_history"], adaptive["queue_history"]], ignore_index=True)
    wait_hist = pd.DataFrame([
        {"strategy": "Fixed-time", "avg_wait_seconds": fixed["metrics"]["avg_wait_seconds"]},
        {"strategy": "Adaptive", "avg_wait_seconds": adaptive["metrics"]["avg_wait_seconds"]}
    ])
    return {"fixed": fixed, "adaptive": adaptive, "queue_history": qhist, "wait_history": wait_hist}
