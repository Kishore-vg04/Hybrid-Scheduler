"""
Round Robin scheduling algorithm with time quantum.
"""
from typing import List, Dict


def round_robin(tasks: List[Dict], quantum: int = 2) -> List[Dict]:
    """
    Round Robin scheduler - executes tasks in circular order with time quantum.
    
    Args:
        tasks: List of task dictionaries with keys: id, arrival, burst, priority
        quantum: Time quantum for each execution slice
    
    Returns:
        List of task execution slices with 'exec' time added
    
    Example:
        tasks = [{"id": 1, "burst": 5}, {"id": 2, "burst": 3}]
        result = round_robin(tasks, quantum=2)
        # Returns execution slices alternating between tasks
    """
    if not tasks:
        return []
    
    queue = []
    
    for task in tasks:
        remaining = task['burst']
        
        while remaining > 0:
            exec_time = min(quantum, remaining)  # Execute for quantum or remaining time
            
            # Create execution slice
            queue.append({
                **task,
                "exec": exec_time
            })
            
            remaining -= exec_time  # ✅ FIX: Use exec_time, not quantum
    
    return queue


def round_robin_with_arrival(tasks: List[Dict], quantum: int = 2) -> List[Dict]:
    """
    Round Robin scheduler that respects arrival times.
    More realistic implementation with proper time tracking.
    
    Args:
        tasks: List of task dictionaries with keys: id, arrival, burst, priority
        quantum: Time quantum for each execution slice
    
    Returns:
        List of scheduled task slices with start and end times
    """
    if not tasks:
        return []
    
    # Sort by arrival time
    tasks = sorted(tasks, key=lambda x: x['arrival'])
    
    # Track remaining burst times
    remaining = {task['id']: task['burst'] for task in tasks}
    
    # Ready queue
    ready_queue = []
    schedule = []
    current_time = 0
    task_index = 0
    
    # Add first task
    if tasks:
        ready_queue.append(tasks[0])
        task_index = 1
    
    while ready_queue or task_index < len(tasks):
        # If queue is empty, jump to next arrival
        if not ready_queue:
            current_time = tasks[task_index]['arrival']
            ready_queue.append(tasks[task_index])
            task_index += 1
            continue
        
        # Get next task from queue
        current_task = ready_queue.pop(0)
        task_id = current_task['id']
        
        # Execute for quantum or remaining time
        exec_time = min(quantum, remaining[task_id])
        start_time = current_time
        end_time = current_time + exec_time
        
        # Record execution
        schedule.append({
            **current_task,
            "start": start_time,
            "end": end_time,
            "exec": exec_time
        })
        
        # Update time and remaining burst
        current_time = end_time
        remaining[task_id] -= exec_time
        
        # Add newly arrived tasks to queue
        while task_index < len(tasks) and tasks[task_index]['arrival'] <= current_time:
            ready_queue.append(tasks[task_index])
            task_index += 1
        
        # Re-add current task if not finished
        if remaining[task_id] > 0:
            ready_queue.append(current_task)
    
    return schedule
