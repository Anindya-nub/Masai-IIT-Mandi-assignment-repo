import threading
import time

STARTING_VALUE = 100
NUM_RUNS = 5
SLEEP = 0.001  # forces the interleaving so the race is observable


# ---------------------------------------------------------------------------
# Part 1: unsynchronized version (race condition)
# ---------------------------------------------------------------------------

def unsynchronized_run():
    counter = {"value": STARTING_VALUE}

    def subtract_40():
        temp = counter["value"]      # read
        time.sleep(SLEEP)            # forced interleaving window
        temp -= 40
        counter["value"] = temp      # write

    def add_25():
        temp = counter["value"]      # read
        time.sleep(SLEEP)            # forced interleaving window
        temp += 25
        counter["value"] = temp      # write

    t1 = threading.Thread(target=subtract_40)
    t2 = threading.Thread(target=add_25)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    return counter["value"]


# ---------------------------------------------------------------------------
# Part 2: Peterson's Algorithm (standard flag[] / turn shared variables)
# ---------------------------------------------------------------------------

def peterson_run():
    counter = {"value": STARTING_VALUE}
    flag = [False, False]  # flag[i] == True means thread i wants to enter
    turn = [0]              # whose turn it is to wait, if both want in

    def subtract_40():
        i, j = 0, 1
        flag[i] = True
        turn[0] = j
        while flag[j] and turn[0] == j:
            pass  # busy-wait: it's the other thread's turn and it wants in
        # --- critical section ---
        temp = counter["value"]
        time.sleep(SLEEP)
        temp -= 40
        counter["value"] = temp
        # --- end critical section ---
        flag[i] = False

    def add_25():
        i, j = 1, 0
        flag[i] = True
        turn[0] = j
        while flag[j] and turn[0] == j:
            pass
        # --- critical section ---
        temp = counter["value"]
        time.sleep(SLEEP)
        temp += 25
        counter["value"] = temp
        # --- end critical section ---
        flag[i] = False

    t1 = threading.Thread(target=subtract_40)
    t2 = threading.Thread(target=add_25)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    return counter["value"]


if __name__ == "__main__":
    print("=== Part 1: Unsynchronized (racy) counter ===")
    unsync_results = []
    for run in range(1, NUM_RUNS + 1):
        result = unsynchronized_run()
        unsync_results.append(result)
        print(f"Run {run}: final value = {result}")
    print(f"\nResults: {unsync_results}")
    print(f"All runs equal 85? {all(r == 85 for r in unsync_results)}  "
          f"(race condition observed if False)")

    print("\n=== Part 2: Peterson's-Algorithm-protected counter ===")
    peterson_results = []
    for run in range(1, NUM_RUNS + 1):
        result = peterson_run()
        peterson_results.append(result)
        print(f"Run {run}: final value = {result}")
    print(f"\nResults: {peterson_results}")
    print(f"All runs equal 85? {all(r == 85 for r in peterson_results)}")

    assert any(r != 85 for r in unsync_results), \
        "Expected the unsynchronized run to show at least one non-85 result."
    assert all(r == 85 for r in peterson_results), \
        "Peterson's Algorithm should produce exactly 85 on every run."
    print("\nAll Task 5 acceptance conditions confirmed.")
