
import random
import statistics
from dataclasses import dataclass


@dataclass
class SimulationConfig:
    duration: int = 300
    arrival_rate: float = 0.35
    min_green: int = 10
    max_green: int = 40
    fixed_green: int = 20
    seed: int = 42


DIRECTIONS = ["North", "South", "East", "West"]


def run_strategy(config, adaptive=False):
    random.seed(config.seed)

    queues = {direction: [] for direction in DIRECTIONS}
    waiting_times = []
    total_passed = 0
    total_arrived = 0
    signal_history = []
    queue_history = []

    current_direction_index = 0
    green_remaining = config.fixed_green

    for second in range(config.duration):

        # Generate random vehicles
        for direction in DIRECTIONS:
            if random.random() < config.arrival_rate:
                queues[direction].append(second)
                total_arrived += 1

        current_direction = DIRECTIONS[current_direction_index]

        # Adaptive signal timing
        if green_remaining <= 0:
            if adaptive:
                longest_queue = max(
                    DIRECTIONS,
                    key=lambda d: len(queues[d])
                )
                current_direction_index = DIRECTIONS.index(longest_queue)
                green_time = min(
                    config.max_green,
                    max(config.min_green, len(queues[longest_queue]) * 3)
                )
            else:
                current_direction_index = (
                    current_direction_index + 1
                ) % len(DIRECTIONS)
                green_time = config.fixed_green

            green_remaining = green_time
            current_direction = DIRECTIONS[current_direction_index]

        # Allow vehicles to pass on green
        if queues[current_direction]:
            arrival_time = queues[current_direction].pop(0)
            waiting_times.append(second - arrival_time)
            total_passed += 1

        green_remaining -= 1

        signal_history.append(current_direction)
        queue_history.append({
            direction: len(queues[direction])
            for direction in DIRECTIONS
        })

    remaining = sum(len(q) for q in queues.values())

    avg_wait = (
        statistics.mean(waiting_times)
        if waiting_times else 0
    )

    max_queue = max(
        max(item.values()) for item in queue_history
    ) if queue_history else 0

    return {
        "total_arrived": total_arrived,
        "total_passed": total_passed,
        "remaining_vehicles": remaining,
        "average_waiting_time": round(avg_wait, 2),
        "max_queue": max_queue,
        "throughput": round(
            total_passed / config.duration * 60, 2
        ),
        "signal_history": signal_history,
        "queue_history": queue_history,
    }


def run_comparison(config):
    fixed = run_strategy(config, adaptive=False)
    adaptive = run_strategy(config, adaptive=True)

    return {
        "Fixed-Time": fixed,
        "Adaptive": adaptive,
    }

