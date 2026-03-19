"""
Hybrid scheduling algorithm combining multiple strategies.
"""
from typing import List, Dict, Tuple


def hybrid_schedule(tasks: List[Dict], cpu_load: float = 50) -> Tuple[List[Dict], Dict]:
    """
    Hybrid scheduler that minimizes energy and total time.
    Uses priority, SJF, and FCFS strategies adaptively.
    
    Args:
        tasks: List of task dictionaries
        cpu_load: Current CPU load percentage
    
    Returns:
        Tuple of (schedule, metrics)
    """
    schedule = []
    time = 0
    remaining = tasks.copy()
    algorithms_used = []

    alpha, beta = 0.7, 0.3  # weights for energy and burst time

    while remaining:
        ready_tasks = [t for t in remaining if t['arrival'] <= time]

        if not ready_tasks:
            time = min(t['arrival'] for t in remaining)
            ready_tasks = [t for t in remaining if t['arrival'] <= time]

        costs = []
        for task in ready_tasks:
            if task['priority'] == 1:
                algo = "Priority"
                energy_pred = task['burst'] * 1.1
            elif task['burst'] == min(t['burst'] for t in ready_tasks):
                algo = "SJF"
                energy_pred = task['burst'] * 1.2
            else:
                algo = "FCFS"
                energy_pred = task['burst'] * 1.4

            cost = alpha * energy_pred + beta * task['burst']
            costs.append({"task": task, "algorithm": algo, "cost": cost})

        chosen = min(costs, key=lambda x: x['cost'])
        task = chosen["task"]

        start = max(time, task['arrival'])
        end = start + task['burst']

        schedule.append({**task, "start": start, "end": end})
        algorithms_used.append(chosen["algorithm"])
        remaining.remove(task)
        time = end

    total_time = time
    energy = sum(task['burst'] * 1.2 for task in schedule)

    metrics = {
        "algorithms_used": algorithms_used,
        "total_time": total_time,
        "energy": energy,
        "cpu_load": cpu_load
    }

    return schedule, metrics
