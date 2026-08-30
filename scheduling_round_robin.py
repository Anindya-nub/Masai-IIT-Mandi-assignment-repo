from collections import deque
from jobs import JOBS


def round_robin(jobs, quantum):
    jobs_sorted = sorted(jobs, key=lambda j: (j["arrival_time"], j["job_id"]))
    remaining = {j["job_id"]: j["burst_time"] for j in jobs_sorted}
    arrival = {j["job_id"]: j["arrival_time"] for j in jobs_sorted}
    burst = {j["job_id"]: j["burst_time"] for j in jobs_sorted}
    n = len(jobs_sorted)

    not_arrived = deque(jobs_sorted)  # sorted by arrival then job_id
    ready = deque()
    t = 0
    completion_time = {}
    slices = []  # (job_id, start, end)

    def admit_arrivals(up_to_time):
        while not_arrived and not_arrived[0]["arrival_time"] <= up_to_time:
            ready.append(not_arrived.popleft()["job_id"])

    # Prime the ready queue at t=0
    admit_arrivals(t)

    while ready or not_arrived:
        if not ready:
            t = not_arrived[0]["arrival_time"]
            admit_arrivals(t)
            continue

        jid = ready.popleft()
        run_time = min(quantum, remaining[jid])
        start = t
        end = t + run_time
        remaining[jid] -= run_time
        t = end
        slices.append((jid, start, end))

        # Admit everyone who arrived during [start, end] (inclusive of end),
        # in arrival/job_id order, BEFORE re-queueing the expired job.
        admit_arrivals(t)

        if remaining[jid] > 0:
            ready.append(jid)
        else:
            completion_time[jid] = t

    results = []
    for j in jobs_sorted:
        jid = j["job_id"]
        completion = completion_time[jid]
        turnaround = completion - arrival[jid]
        waiting = turnaround - burst[jid]
        results.append({**j, "completion_time": completion,
                         "waiting_time": waiting, "turnaround_time": turnaround})

    # Count context switches: a switch happens each time the running job id
    # in a slice differs from the previous slice's job id.
    switches = sum(1 for i in range(1, len(slices)) if slices[i][0] != slices[i - 1][0])

    return results, slices, switches


def print_table(title, results, slices, switches):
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
    print(f"\nAverage waiting time:    {total_wait / n:.3f}")
    print(f"Average turnaround time: {total_tat / n:.3f}")
    print(f"\nDispatch slices ({len(slices)} total):")
    print(" -> ".join(f"{jid}[{s}-{e}]" for jid, s, e in slices))
    print(f"Context switches (job changes): {switches}")
    return total_wait / n, total_tat / n


if __name__ == "__main__":
    switch_counts = {}
    for q in (3, 6):
        results, slices, switches = round_robin(JOBS, q)
        print_table(f"Round Robin, quantum={q}", results, slices, switches)
        switch_counts[q] = switches

    print(
        f"\nIn a real OS, where a context switch is not free, quantum={min(switch_counts, key=lambda q: -switch_counts[q])} "
        f"would cause more overhead than quantum={min(switch_counts, key=lambda q: switch_counts[q])}, because it produces "
        f"{switch_counts[3]} context switches versus only {switch_counts[6]} for quantum=6 on this exact job list -- "
        f"more switches means more real dispatcher/kernel overhead paid, even though both runs are simulated here with "
        f"zero switching cost."
    )
