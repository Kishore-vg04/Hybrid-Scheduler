"""
Priority scheduling algorithm.
"""
from typing import List, Dict


def priority_schedule(tasks: List[Dict]) -> List[Dict]:
    """
    Priority scheduler - executes highest priority tasks first among ready tasks.
    Correctly handles arrival times.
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

        # Pick the one with the highest priority (lowest priority number)
        # If priorities are equal, pick the one that arrived earlier (FCFS)
        best_task = min(ready_tasks, key=lambda x: (x["priority"], x["arrival"]))
        
        sorted_tasks.append(best_task)
        remaining.remove(best_task)
        
        # Advance time by the burst of the selected task
        current_time += best_task["burst"]

    return sorted_tasks
