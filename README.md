# Masai-IIT-Mandi-assignment-repo
# Zone Job-Scheduler & Deadlock-Safety Engine

Part 1 (compute core) + Part 2 (deployment blueprint) for the Smart City
zone-controller platform.

## Repository layout

```
jobs.py                        Task 1 -- fixed 8-job list (PCB field mapping documented in-file)
scheduling_fcfs_sjf_srtf.py    Task 2 -- FCFS / non-preemptive SJF / SRTF
scheduling_round_robin.py      Task 3 -- Round Robin, quantum=3 and quantum=6
scheduling_priority_aging.py   Task 4 -- Priority scheduling, no aging vs. aging
sync_peterson.py               Task 5 -- race condition demo + Peterson's Algorithm fix
bankers_algorithm.py           Task 6 -- Banker's Algorithm safety + request evaluation
memory_translator.py           Task 7 -- paging + segmentation address translator
docs/architecture_blueprint.md Part 2 -- Tasks 9-14, cloud/security/IoT deployment blueprint
```

## Running

Each script is self-contained and can be run directly (Python 3, standard
library only, no dependencies):

```bash
python3 scheduling_fcfs_sjf_srtf.py
python3 scheduling_round_robin.py
python3 scheduling_priority_aging.py
python3 sync_peterson.py
python3 bankers_algorithm.py
python3 memory_translator.py
```

Every script prints its own table(s) and, where applicable, asserts the
specified acceptance-criteria values before exiting cleanly, so a non-zero
exit code / AssertionError indicates a regression.

## Task 8 -- Production deployment justification

**Chosen algorithm family: SRTF (the SJF/SRTF family), specifically
preemptive SRTF.**

Using this repository's own measured numbers (Tasks 2-4) on the fixed
8-job JOBS list:

- **SRTF is the best-performing family on the primary metric.** Average
  waiting time is 11.500 (SRTF) vs. 13.000 (non-preemptive SJF) vs. 17.125
  (FCFS) -- SRTF beats FCFS by 5.625 ticks (a ~33% reduction) and beats SJF
  by 1.5 ticks. Average turnaround time follows the same ordering: 17.000
  (SRTF) vs. 18.500 (SJF) vs. 22.625 (FCFS). For zone-controller sensor jobs,
  where short diagnostic/alert jobs should not sit behind long batch jobs,
  minimizing average waiting time is exactly the right objective, and SRTF
  wins it outright.

- **FCFS is unsuitable** because it produces the worst average waiting time
  of all four families measured (17.125, vs. 11.500 for SRTF) -- a direct
  consequence of the classic convoy effect: short jobs such as Z3-J01
  (burst 2) and Z1-J03 (burst 3) get stuck behind long jobs such as Z2-J01
  (burst 9) purely because of arrival order, not urgency.

- **Round Robin is unsuitable** for this workload because, even at the
  gentler quantum=6, its average waiting time (20.375) is worse than SRTF's
  by 8.875 ticks, and at quantum=3 it is worse still (22.625, in fact tied
  with FCFS) while also costing 16 real context switches across only 17
  dispatch slices (vs. 10 switches across 11 slices at quantum=6) -- RR pays
  scheduling overhead without buying any waiting-time improvement on this
  particular job mix, because there is no fairness requirement (these are
  batch sensor jobs, not interactive users) that would justify the switch
  cost.

- **Priority scheduling is unsuitable as configured** because, without
  aging, it produces starvation-like behaviour: Z3-J02 (the lowest-priority
  job, priority 5) waits 33 ticks -- worse than its wait under plain FCFS
  or SRTF -- and even with aging enabled (which reduces Z3-J02's wait to 23
  but shifts the worst wait to Z2-J03 at 29 ticks) the family still cannot
  match SRTF's 11.500 average waiting time, because priority is a static,
  human-assigned number that does not track actual remaining work the way
  SRTF's remaining-burst-time criterion does.

**Conclusion:** SRTF is deployed as the scheduling policy inside the engine
described in the blueprint (`docs/architecture_blueprint.md`), because it
minimizes both average waiting time and average turnaround time on this
exact, measured workload, without the switching overhead RR pays or the
starvation risk Priority scheduling introduces.
