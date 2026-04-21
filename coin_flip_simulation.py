import random


NUM_RUNS = 100
FLIPS_PER_RUN = 25
HEADS_DELTA = -250
TAILS_DELTA = 500


def run_simulation(num_runs=NUM_RUNS, flips_per_run=FLIPS_PER_RUN):
    results = []
    for _ in range(num_runs):
        total = 0
        for _ in range(flips_per_run):
            if random.random() < 0.5:
                total += HEADS_DELTA
            else:
                total += TAILS_DELTA
        results.append(total)
    return results


def main():
    results = run_simulation()
    positive_runs = sum(1 for total in results if total > 0)

    print(f"Runs: {NUM_RUNS}")
    print(f"Flips per run: {FLIPS_PER_RUN}")
    print(f"Heads: {HEADS_DELTA}, Tails: +{TAILS_DELTA}")
    print(f"Runs ending positive: {positive_runs} / {NUM_RUNS}")
    print(f"Average total: {sum(results) / len(results):.2f}")
    print(f"Min total: {min(results)}")
    print(f"Max total: {max(results)}")


if __name__ == "__main__":
    main()
