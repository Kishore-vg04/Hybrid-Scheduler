"""
Shortest Job First (SJF) scheduling algorithm.
"""
from typing import List, Dict


def sjf(tasks: List[Dict]) -> List[Dict]:
    """
    SJF scheduler - executes shortest tasks first among ready tasks.
    Correctly handles arrival times to minimize makespan.
    """
    if not tasks:
        return []

    sorted_tasks = []
    remaining = tasks.copy()
    current_time = 0

    while remaining:
        # Filter tasks that have arrived
        ready_tasks = [t for t in remaining if t["arrival"] <= current_time]

        if not ready_tasks:
            # If no tasks are ready, jump time to the next arriving task
            current_time = min(t["arrival"] for t in remaining)
            ready_tasks = [t for t in remaining if t["arrival"] <= current_time]

        # Pick the one with the shortest burst time
        shortest_task = min(ready_tasks, key=lambda x: x["burst"])
        
        sorted_tasks.append(shortest_task)
        remaining.remove(shortest_task)
        
        # Advance time by the burst of the selected task
        current_time += shortest_task["burst"]

    return sorted_tasks
