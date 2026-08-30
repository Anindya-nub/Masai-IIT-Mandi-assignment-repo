Banker's Algorithm for the 4 zone-controller processes / 3 resource
types (R0 = compute slots, R1 = network channels, R2 = storage buffers)
scenario.

AVAILABLE = [3, 3, 2]
MAX_NEED = {"P0": [7, 5, 3], "P1": [3, 2, 2], "P2": [9, 0, 2], "P3": [2, 2, 2]}
ALLOCATION = {"P0": [0, 1, 0], "P1": [2, 0, 0], "P2": [3, 0, 2], "P3": [2, 1, 1]}

PROCESSES = ["P0", "P1", "P2", "P3"]


def compute_need(max_need, allocation):
    return {p: [max_need[p][i] - allocation[p][i] for i in range(len(AVAILABLE))]
            for p in PROCESSES}


def is_safe(available, allocation, need):
    """Run the safety algorithm. Returns (safe: bool, sequence: list[str])."""
    work = list(available)
    finish = {p: False for p in PROCESSES}
    sequence = []

    progress = True
    while progress and len(sequence) < len(PROCESSES):
        progress = False
        for p in PROCESSES:
            if finish[p]:
                continue
            if all(need[p][i] <= work[i] for i in range(len(work))):
                for i in range(len(work)):
                    work[i] += allocation[p][i]
                finish[p] = True
                sequence.append(p)
                progress = True

    safe = all(finish.values())
    return safe, sequence


def evaluate_request(process, request, available, allocation, need, max_need):
    """
    Evaluate a resource request against the ORIGINAL state (available,
    allocation, need are not mutated -- new hypothetical copies are made).
    Returns (granted: bool, message: str).
    """
    n_res = len(available)

    # 1. Request must not exceed the process's declared need.
    if any(request[i] > need[process][i] for i in range(n_res)):
        return False, f"{process}'s request exceeds its declared maximum need -- denied."

    # 2. Request must not exceed what's currently available.
    if any(request[i] > available[i] for i in range(n_res)):
        return False, f"{process}'s request exceeds currently available resources -- denied."

    # 3. Tentatively grant, then re-run the safety algorithm.
    hyp_available = [available[i] - request[i] for i in range(n_res)]
    hyp_allocation = {p: list(allocation[p]) for p in PROCESSES}
    hyp_allocation[process] = [allocation[process][i] + request[i] for i in range(n_res)]
    hyp_need = {p: list(need[p]) for p in PROCESSES}
    hyp_need[process] = [need[process][i] - request[i] for i in range(n_res)]

    safe, sequence = is_safe(hyp_available, hyp_allocation, hyp_need)
    if safe:
        return True, (f"{process}'s request {request} can be granted: resulting state is "
                       f"safe with safe sequence {sequence}.")
    else:
        return False, (f"{process}'s request {request} does not exceed Available or {process}'s "
                        f"Need, but granting it would leave NO safe sequence -- the resulting "
                        f"state is UNSAFE, so it is denied.")


if __name__ == "__main__":
    need = compute_need(MAX_NEED, ALLOCATION)

    print("=== Need matrix (Max - Allocation) ===")
    for p in PROCESSES:
        print(f"{p}: {need[p]}")

    print("\n=== Safety check on initial state ===")
    safe, sequence = is_safe(AVAILABLE, ALLOCATION, need)
    print(f"Safe? {safe}")
    if safe:
        print(f"A valid safe sequence: {sequence}")
    assert safe

    print("\n=== Request (a): P1 requests [1, 0, 2] ===")
    granted_a, msg_a = evaluate_request("P1", [1, 0, 2], AVAILABLE, ALLOCATION, need, MAX_NEED)
    print(msg_a)
    assert granted_a is True

    print("\n=== Request (b): P0 requests [2, 0, 2] ===")
    granted_b, msg_b = evaluate_request("P0", [2, 0, 2], AVAILABLE, ALLOCATION, need, MAX_NEED)
    print(msg_b)
    assert granted_b is False

    print("\nAll Task 6 acceptance conditions confirmed.")
