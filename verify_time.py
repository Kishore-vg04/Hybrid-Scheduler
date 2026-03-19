
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.scheduler.fcfs import fcfs
from scheduler.sjf import sjf
from scheduler.priority import priority_schedule
from scheduler.round_robin import round_robin_with_arrival
from scheduler.hybrid_scheduler import hybrid_schedule
from app import create_schedule

tasks = [
    { "id": 1, "arrival": 0, "burst": 6, "priority": 3 },
    { "id": 2, "arrival": 1, "burst": 2, "priority": 2 },
    { "id": 3, "arrival": 2, "burst": 1, "priority": 1 },
    { "id": 4, "arrival": 3, "burst": 5, "priority": 3 }
]

def get_makespan(schedule):
    if not schedule: return 0
    return max(item['end'] for item in schedule)

# FCFS
fcfs_tasks = fcfs([t.copy() for t in tasks])
fcfs_sched = create_schedule(fcfs_tasks)
print(f"FCFS Makespan: {get_makespan(fcfs_sched)}")

# SJF
sjf_tasks = sjf([t.copy() for t in tasks])
sjf_sched = create_schedule(sjf_tasks)
print(f"SJF Makespan: {get_makespan(sjf_sched)}")

# Priority
prio_tasks = priority_schedule([t.copy() for t in tasks])
prio_sched = create_schedule(prio_tasks)
print(f"Priority Makespan: {get_makespan(prio_sched)}")

# Round Robin
rr_sched = round_robin_with_arrival([t.copy() for t in tasks], quantum=2)
print(f"RR Makespan: {get_makespan(rr_sched)}")

# Hybrid
hybrid_sched, _ = hybrid_schedule([t.copy() for t in tasks], cpu_load=70)
print(f"Hybrid Makespan: {get_makespan(hybrid_sched)}")
