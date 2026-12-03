"""Small step-by-step traffic engine used by the animated Streamlit view."""
import random

DIRECTIONS = ["North", "East", "South", "West"]
AXIS = {"North": "NS", "South": "NS", "East": "EW", "West": "EW"}


def new_live_state(seed=42, lanes=2):
    rng = random.Random(seed)
    return {
        "rng": rng,
        "tick": 0,
        "cars": {d: [[] for _ in range(lanes)] for d in DIRECTIONS},
        "next_id": 1,
        "axis": "NS",
        "phase_elapsed": 0,
        "green_seconds": 30,
        "arrived": 0,
        "served": 0,
        "wait_total": 0,
        "wait_samples": [],
        "queue_history": [],
        "lanes": lanes,
    }


def queue_counts(state):
    return {d: sum(len(lane) for lane in state["cars"][d]) for d in DIRECTIONS}


def step_live(state, arrival_rate, strategy, fixed_green, min_green, max_green):
    """Advance the visual simulation by one simulated second."""
    rng = state["rng"]
    lanes = state["lanes"]
    state["tick"] += 1

    # Random vehicle arrivals (Poisson-like Bernoulli arrivals per lane/second).
    for direction in DIRECTIONS:
        if rng.random() < min(arrival_rate / 60.0, 0.95):
            lane_index = rng.randrange(lanes)
            state["cars"][direction][lane_index].append({
                "id": state["next_id"], "progress": 0.0, "arrival": state["tick"]
            })
            state["next_id"] += 1
            state["arrived"] += 1

    # Move vehicles toward the stop line, respecting safe spacing.
    for direction in DIRECTIONS:
        is_green = AXIS[direction] == state["axis"]
        for lane in state["cars"][direction]:
            lane.sort(key=lambda car: car["progress"], reverse=True)
            leader_progress = 110.0
            for car in lane:
                proposed = car["progress"] + 2.0
                if not is_green and car["progress"] < 40.0:
                    proposed = min(proposed, 38.0)
                proposed = min(proposed, leader_progress - 9.0)
                car["progress"] = max(car["progress"], proposed)
                leader_progress = car["progress"]

            # Vehicles leaving the far end have crossed the intersection.
            remaining = []
            for car in lane:
                if car["progress"] >= 100.0:
                    state["served"] += 1
                    wait = max(0, state["tick"] - car["arrival"] - 30)
                    state["wait_total"] += wait
                    state["wait_samples"].append(wait)
                else:
                    remaining.append(car)
            lane[:] = remaining

    # Change or extend signal phase.
    state["phase_elapsed"] += 1
    if strategy == "fixed":
        phase_length = fixed_green
        if state["phase_elapsed"] >= phase_length:
            state["axis"] = "EW" if state["axis"] == "NS" else "NS"
            state["phase_elapsed"] = 0
            state["green_seconds"] = fixed_green
    else:
        if state["phase_elapsed"] >= state["green_seconds"]:
            counts = queue_counts(state)
            ns = counts["North"] + counts["South"]
            ew = counts["East"] + counts["West"]
            other = "EW" if state["axis"] == "NS" else "NS"
            current_total = ns if state["axis"] == "NS" else ew
            other_total = ew if other == "EW" else ns
            if other_total > current_total or current_total == 0:
                state["axis"] = other
                selected = other_total
            else:
                selected = current_total
            total = ns + ew
            share = selected / total if total else 0.5
            state["green_seconds"] = int(min_green + share * (max_green - min_green))
            state["green_seconds"] = max(min_green, min(max_green, state["green_seconds"]))
            state["phase_elapsed"] = 0

    counts = queue_counts(state)
    state["queue_history"].append(sum(counts.values()))
    return counts
