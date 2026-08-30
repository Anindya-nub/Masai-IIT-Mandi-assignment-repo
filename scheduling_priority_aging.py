from jobs import JOBS


def run_priority(jobs, aging):
    remaining = sorted(jobs, key=lambda j: (j["arrival_time"], j["job_id"]))
    n = len(remaining)
    t = 0
    results = []

    while remaining:
        ready = [j for j in remaining if j["arrival_time"] <= t]
        if not ready:
            t = min(j["arrival_time"] for j in remaining)
            ready = [j for j in remaining if j["arrival_time"] <= t]

        def eff_priority(j):
            if aging:
                waited = t - j["arrival_time"]
                return max(1, j["priority"] - waited // 3)
            return j["priority"]

        chosen = min(ready, key=lambda j: (eff_priority(j), j["arrival_time"], j["job_id"]))
        start = t
        completion = start + chosen["burst_time"]
        waiting = start - chosen["arrival_time"]
        turnaround = completion - chosen["arrival_time"]
        results.append({**chosen, "completion_time": completion,
                         "waiting_time": waiting, "turnaround_time": turnaround})
        t = completion
        remaining.remove(chosen)

    return results


def print_table(title, results):
    print(f"\n=== {title} ===")
    header = f"{'Job ID':<8}{'Arrival':>9}{'Priority':>9}{'Completion':>12}{'Waiting':>9}{'Turnaround':>12}"
    print(header)
    print("-" * len(header))
    for r in sorted(results, key=lambda r: r["job_id"]):
        print(f"{r['job_id']:<8}{r['arrival_time']:>9}{r['priority']:>9}"
              f"{r['completion_time']:>12}{r['waiting_time']:>9}{r['turnaround_time']:>12}")
    longest = max(results, key=lambda r: (r["waiting_time"], r["job_id"]))
    print(f"\nLongest-waiting job: {longest['job_id']} (waiting time = {longest['waiting_time']})")
    return longest, {r["job_id"]: r["waiting_time"] for r in results}


if __name__ == "__main__":
    no_aging_results = run_priority(JOBS, aging=False)
    aging_results = run_priority(JOBS, aging=True)

    no_aging_longest, no_aging_waits = print_table("Priority scheduling -- NO aging", no_aging_results)
    aging_longest, aging_waits = print_table("Priority scheduling -- WITH aging", aging_results)

    print("\n=== Comparison ===")
    print(f"No-aging longest wait:  {no_aging_longest['job_id']} ({no_aging_waits[no_aging_longest['job_id']]})")
    print(f"Aging longest wait:     {aging_longest['job_id']} ({aging_waits[aging_longest['job_id']]})")
    print(f"Z3-J02 waiting time -- no aging: {no_aging_waits['Z3-J02']}, with aging: {aging_waits['Z3-J02']}")

    assert no_aging_longest["job_id"] == "Z3-J02"
    assert aging_longest["job_id"] != "Z3-J02"
    assert aging_waits["Z3-J02"] < no_aging_waits["Z3-J02"]
    print("\nAll Task 4 acceptance conditions confirmed.")
