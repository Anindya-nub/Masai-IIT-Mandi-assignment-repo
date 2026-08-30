"""
jobs.py -- Fixed input data for the Zone Job-Scheduler & Deadlock-Safety Engine.

PCB field mapping
------------------
Of the five keys on each job dict, exactly TWO correspond to named fields of a
classic Process Control Block (PCB):

    - "job_id"   -> PCB field: Process ID (PID)
    - "priority" -> PCB field: Scheduling information (lower number = higher
                    priority, consistent with the priority-scheduling
                    convention used in Task 4)

The remaining three fields are NOT PCB fields. They are scheduling-simulation
metadata consumed by the algorithms implemented elsewhere in this repository:

    - "zone"         -> simulation-only metadata (which zone controller the
                         job belongs to; not part of the PCB)
    - "arrival_time" -> simulation-only metadata (used to build the ready
                         queue over time; not part of the PCB)
    - "burst_time"   -> simulation-only metadata (CPU burst length used by
                         the scheduling simulation; not part of the PCB)

This exact list must not be reordered, added to, or otherwise modified. Every
script in Tasks 2-4 imports JOBS from this module rather than re-typing it.
"""

JOBS = [
    {"job_id": "Z1-J01", "zone": "Zone-A", "arrival_time": 0, "burst_time": 8, "priority": 3},
    {"job_id": "Z1-J02", "zone": "Zone-A", "arrival_time": 1, "burst_time": 4, "priority": 1},
    {"job_id": "Z2-J01", "zone": "Zone-B", "arrival_time": 2, "burst_time": 9, "priority": 4},
    {"job_id": "Z2-J02", "zone": "Zone-B", "arrival_time": 3, "burst_time": 5, "priority": 2},
    {"job_id": "Z3-J01", "zone": "Zone-C", "arrival_time": 4, "burst_time": 2, "priority": 1},
    {"job_id": "Z3-J02", "zone": "Zone-C", "arrival_time": 5, "burst_time": 6, "priority": 5},
    {"job_id": "Z1-J03", "zone": "Zone-A", "arrival_time": 6, "burst_time": 3, "priority": 2},
    {"job_id": "Z2-J03", "zone": "Zone-B", "arrival_time": 8, "burst_time": 7, "priority": 3},
]
