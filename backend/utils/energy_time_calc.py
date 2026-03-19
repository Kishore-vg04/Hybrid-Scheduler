"""
Energy and time calculation utilities for scheduling.
"""
from typing import List, Dict, Tuple


def calculate_energy_time(tasks: List[Dict]) -> Tuple[float, int]:
    """
    Calculate total energy consumption and execution time.
    
    Args:
        tasks: List of scheduled tasks
    
    Returns:
        Tuple of (energy, total_time)
    
    Example:
        tasks = [
            {"id": 1, "burst": 5},
            {"id": 2, "burst": 3}
        ]
        energy, time = calculate_energy_time(tasks)
        # Returns (20.0, 8)
    """
    total_time = sum(task["burst"] for task in tasks)
    energy = total_time * 2.5  # assumed energy unit
    return energy, total_time


def calculate_energy(tasks: List[Dict], cpu_load: float) -> float:
    """
    Calculate energy consumption using a realistic power model.
    
    Power model:
    - Idle power: 50W
    - Active power: 100W + (cpu_load * 1.5W)
    
    Energy = Power × Time (in Watt-seconds or Joules)
    
    Args:
        tasks: List of tasks
        cpu_load: Current CPU load percentage (0-100)
    
    Returns:
        Energy in Joules
    """
    total_time = sum(task['burst'] for task in tasks)
    
    # Dynamic power based on CPU load
    active_power = 100 + (cpu_load * 1.5)  # Watts
    
    # Energy in Joules
    energy = active_power * total_time
    
    return round(energy, 2)
