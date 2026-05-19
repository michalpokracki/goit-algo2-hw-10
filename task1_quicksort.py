"""
Task 1. Empirical comparison of randomized vs deterministic QuickSort.

Both implementations are ITERATIVE (an explicit stack) rather than recursive.
Python's default recursion limit is ~1000, and for 500 000 elements a
recursive quicksort blows the stack even when the partitioning is decent.
An iterative version has the same asymptotic behaviour but no recursion
limit, so the experiment can run honestly on the largest array size.

Partition scheme: Lomuto (chosen for readability; the comparative timings
between the two pivot strategies are unaffected by the scheme).

Pivot strategies:
    - randomized_quick_sort    -> uniformly random index in [low, high]
    - deterministic_quick_sort -> middle element ((low + high) // 2)
"""

from __future__ import annotations

import random
import time
from typing import Callable, List

import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# Partition + iterative sort core
# ---------------------------------------------------------------------------

def _partition(arr: List[int], low: int, high: int, pivot_index: int) -> int:
    """
    Lomuto partition. Move the chosen pivot to the end, then sweep [low, high-1]
    swapping anything <= pivot to the left half. Returns the pivot's final index.
    """
    arr[pivot_index], arr[high] = arr[high], arr[pivot_index]
    pivot = arr[high]
    store = low
    for i in range(low, high):
        if arr[i] <= pivot:
            arr[store], arr[i] = arr[i], arr[store]
            store += 1
    arr[store], arr[high] = arr[high], arr[store]
    return store


def _quick_sort_iterative(arr: List[int], pick_pivot: Callable[[int, int], int]) -> None:
    """
    Iterative QuickSort. `pick_pivot(low, high)` returns the pivot index for
    the current sub-range. The smaller partition is pushed first so the stack
    depth stays O(log n) on average.
    """
    if len(arr) < 2:
        return
    stack = [(0, len(arr) - 1)]
    while stack:
        low, high = stack.pop()
        if low >= high:
            continue
        p = _partition(arr, low, high, pick_pivot(low, high))
        # Push the larger sub-range first so the smaller one is processed
        # next (keeps stack shallower).
        left_size = p - 1 - low
        right_size = high - (p + 1)
        if left_size > right_size:
            stack.append((low, p - 1))
            stack.append((p + 1, high))
        else:
            stack.append((p + 1, high))
            stack.append((low, p - 1))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def randomized_quick_sort(arr: List[int]) -> List[int]:
    """Sort a copy of `arr` using QuickSort with a uniformly random pivot."""
    a = list(arr)
    _quick_sort_iterative(a, lambda low, high: random.randint(low, high))
    return a


def deterministic_quick_sort(arr: List[int]) -> List[int]:
    """Sort a copy of `arr` using QuickSort with the middle element as pivot."""
    a = list(arr)
    _quick_sort_iterative(a, lambda low, high: (low + high) // 2)
    return a


# ---------------------------------------------------------------------------
# Experiment harness
# ---------------------------------------------------------------------------

def _measure(sort_fn: Callable[[List[int]], List[int]], data: List[int], runs: int = 5) -> float:
    """Return the average wall-clock time over `runs` independent runs."""
    total = 0.0
    for _ in range(runs):
        start = time.perf_counter()
        sort_fn(data)        # each call sorts a fresh copy internally
        total += time.perf_counter() - start
    return total / runs


def run_experiment(sizes=(10_000, 50_000, 100_000, 500_000), runs: int = 5, seed: int = 42):
    rng = random.Random(seed)
    sizes = list(sizes)
    rand_times: List[float] = []
    det_times: List[float] = []

    for size in sizes:
        # Fresh random array per size; both algorithms get the SAME array,
        # which is fair because each implementation copies internally.
        data = [rng.randint(-10**6, 10**6) for _ in range(size)]

        # Sanity check on the smallest size to confirm correctness.
        if size == sizes[0]:
            expected = sorted(data)
            assert randomized_quick_sort(data) == expected, "randomized sort is wrong"
            assert deterministic_quick_sort(data) == expected, "deterministic sort is wrong"

        t_rand = _measure(randomized_quick_sort, data, runs=runs)
        t_det = _measure(deterministic_quick_sort, data, runs=runs)
        rand_times.append(t_rand)
        det_times.append(t_det)

        print(f"Array size: {size}")
        print(f"   Randomized QuickSort: {t_rand:.4f} seconds")
        print(f"   Deterministic QuickSort: {t_det:.4f} seconds\n")

    return sizes, rand_times, det_times


def print_summary_table(sizes, rand_times, det_times) -> None:
    print("=" * 64)
    print(f"{'Size':>10} | {'Randomized (s)':>16} | {'Deterministic (s)':>18}")
    print("-" * 64)
    for n, tr, td in zip(sizes, rand_times, det_times):
        print(f"{n:>10} | {tr:>16.4f} | {td:>18.4f}")
    print("=" * 64)


def plot_results(sizes, rand_times, det_times, filename: str = "quicksort_comparison.png") -> None:
    plt.figure(figsize=(10, 6))
    plt.plot(sizes, rand_times, marker="o", label="Randomized QuickSort")
    plt.plot(sizes, det_times, marker="s", label="Deterministic QuickSort (middle pivot)")
    plt.xlabel("Array size (n)")
    plt.ylabel("Average execution time (seconds, 5 runs)")
    plt.title("Randomized vs. Deterministic QuickSort")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=120)
    print(f"\nGraph saved to {filename}")


if __name__ == "__main__":
    sizes, rand_times, det_times = run_experiment()
    print_summary_table(sizes, rand_times, det_times)
    plot_results(sizes, rand_times, det_times)
