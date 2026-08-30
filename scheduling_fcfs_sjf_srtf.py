from jobs import JOBS


def tie_key(job):
    """Sort key implementing: earlier arrival_time, then lower job_id."""
    return (job["arrival_time"], job["job_id"])


def print_table(title, results):
    print(f"\n=== {title} ===")
    header = f"{'Job ID':<8}{'Arrival':>9}{'Burst':>7}{'Completion':>12}{'Waiting':>9}{'Turnaround':>12}"
    print(header)
    print("-" * len(header))
    total_wait = 0
    total_tat = 0
    for r in sorted(results, key=lambda r: r["job_id"]):
        print(f"{r['job_id']:<8}{r['arrival_time']:>9}{r['burst_time']:>7}"
              f"{r['completion_time']:>12}{r['waiting_time']:>9}{r['turnaround_time']:>12}")
        total_wait += r["waiting_time"]
        total_tat += r["turnaround_time"]
    n = len(results)
    avg_wait = total_wait / n
    avg_tat = total_tat / n
    print(f"\nAverage waiting time:    {avg_wait:.3f}")
    print(f"Average turnaround time: {avg_tat:.3f}")
    return avg_wait, avg_tat


def fcfs(jobs):
    order = sorted(jobs, key=tie_key)
    t = 0
    results = []
    for job in order:
        start = max(t, job["arrival_time"])
        completion = start + job["burst_time"]
        waiting = start - job["arrival_time"]
        turnaround = completion - job["arrival_time"]
        results.append({**job, "completion_time": completion,
                         "waiting_time": waiting, "turnaround_time": turnaround})
        t = completion
    return results


def sjf_nonpreemptive(jobs):
    remaining = sorted(jobs, key=tie_key)
    t = 0
    results = []
    while remaining:
        ready = [j for j in remaining if j["arrival_time"] <= t]
        if not ready:
            t = min(j["arrival_time"] for j in remaining)
            ready = [j for j in remaining if j["arrival_time"] <= t]
        chosen = min(ready, key=lambda j: (j["burst_time"], j["arrival_time"], j["job_id"]))
        start = max(t, chosen["arrival_time"])
        completion = start + chosen["burst_time"]
        waiting = start - chosen["arrival_time"]
        turnaround = completion - chosen["arrival_time"]
        results.append({**chosen, "completion_time": completion,
                         "waiting_time": waiting, "turnaround_time": turnaround})
        t = completion
        remaining.remove(chosen)
    return results


def srtf(jobs):
    remaining_burst = {j["job_id"]: j["burst_time"] for j in jobs}
    arrival = {j["job_id"]: j["arrival_time"] for j in jobs}
    by_id = {j["job_id"]: j for j in jobs}
    completion_time = {}
    n = len(jobs)
    t = 0
    completed = 0
    while completed < n:
        ready = [jid for jid in remaining_burst
                 if remaining_burst[jid] > 0 and arrival[jid] <= t]
        if not ready:
            t = min(arrival[jid] for jid in remaining_burst if remaining_burst[jid] > 0)
            continue
        chosen = min(ready, key=lambda jid: (remaining_burst[jid], arrival[jid], jid))
        # Run the chosen job for 1 tick, then re-evaluate (correct SRTF preemption point).
        remaining_burst[chosen] -= 1
        t += 1
        if remaining_burst[chosen] == 0:
            completion_time[chosen] = t
            completed += 1
    results = []
    for j in jobs:
        jid = j["job_id"]
        completion = completion_time[jid]
        turnaround = completion - arrival[jid]
        waiting = turnaround - j["burst_time"]
        results.append({**j, "completion_time": completion,
                         "waiting_time": waiting, "turnaround_time": turnaround})
    return results


if __name__ == "__main__":
    fcfs_results = fcfs(JOBS)
    sjf_results = sjf_nonpreemptive(JOBS)
    srtf_results = srtf(JOBS)

    fcfs_avg_wait, fcfs_avg_tat = print_table("FCFS", fcfs_results)
    sjf_avg_wait, sjf_avg_tat = print_table("Non-preemptive SJF", sjf_results)
    srtf_avg_wait, srtf_avg_tat = print_table("SRTF (preemptive)", srtf_results)

    print("\n=== Summary: Average Waiting Time ===")
    print(f"FCFS: {fcfs_avg_wait:.3f}  |  SJF: {sjf_avg_wait:.3f}  |  SRTF: {srtf_avg_wait:.3f}")
    assert srtf_avg_wait < sjf_avg_wait < fcfs_avg_wait, \
        "Expected ordering SRTF < SJF < FCFS did not hold!"
    print("Confirmed ordering: SRTF < SJF < FCFS")
