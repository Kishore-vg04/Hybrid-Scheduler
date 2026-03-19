"""
First Come First Serve (FCFS) scheduling algorithm.
"""
from typing import List, Dict


def fcfs(tasks: List[Dict]) -> List[Dict]:
    """
    FCFS scheduler - executes tasks in order of arrival.
    
    Args:
        tasks: List of task dictionaries with keys: id, arrival, burst, priority
    
    Returns:
        Tasks sorted by arrival time
    
    Example:
        tasks = [
            {"id": 1, "arrival": 2, "burst": 5, "priority": 3},
            {"id": 2, "arrival": 0, "burst": 3, "priority": 1}
        ]
        result = fcfs(tasks)
        # Returns tasks sorted: [task 2, task 1]
    """
    return sorted(tasks, key=lambda x: x["arrival"])
