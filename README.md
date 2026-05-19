# goit-algo2-hw-10

Homework on algorithmic complexity, approximate, and randomized algorithms.

## Files

- `task1_quicksort.py` — randomized & deterministic QuickSort with timing benchmark and plot.
- `task2_schedule.py` — greedy set-cover algorithm for assigning teachers to subjects.
- `quicksort_comparison.png` — graph produced by Task 1.

## How to run

Requires Python 3.7+ and `matplotlib` (Task 1 only).

```bash
pip install matplotlib
python3 task1_quicksort.py
python3 task2_schedule.py
```

---

## Task 1 — Randomized vs Deterministic QuickSort

### Implementation notes

Both implementations are **iterative** (explicit stack) rather than recursive.
Python's default recursion limit is ~1000, and for 500 000 elements a
recursive quicksort blows the stack even with a good pivot. An iterative
version has identical asymptotic behaviour, no recursion-limit issues, and
keeps the stack at O(log n) by always pushing the larger sub-range first.

- `randomized_quick_sort(arr)` — pivot index is `random.randint(low, high)`.
- `deterministic_quick_sort(arr)` — pivot index is `(low + high) // 2`
  (the middle element — the safest of the three options proposed in the
  spec; `first` or `last` would degenerate to O(n²) on already-sorted data).

Both use Lomuto partitioning and return a sorted copy (the input is not mutated).

### Results

Each size is measured 5 times and averaged. Same array fed to both algorithms.

| Size    | Randomized (s) | Deterministic (s) |
|--------:|---------------:|------------------:|
|  10 000 |         0.0164 |            0.0129 |
|  50 000 |         0.0995 |            0.0840 |
| 100 000 |         0.2014 |            0.1557 |
| 500 000 |         1.2466 |            0.9925 |

(Exact numbers vary by hardware. See `quicksort_comparison.png` for the chart.)

### Analysis

**Both algorithms are O(n log n) in the average case**, and the chart
confirms it — the lines grow roughly linearly with size on the displayed
scale, which is consistent with `n log n` over this two-order-of-magnitude
range.

**The deterministic version (middle pivot) is consistently faster on
uniformly random input by a small, roughly constant factor (~20–25%).**
This may look counter-intuitive — randomization is supposed to *help*
QuickSort — but on uniformly random data the deterministic middle pivot
is **already** statistically as good as a random one (the middle element
of a random permutation is itself a random sample). The randomized
version then pays a per-partition overhead for calling
`random.randint()`, which in CPython is fairly expensive (Python-level
function call, branchy implementation). A quick microbenchmark shows
that 100 000 calls to `random.randint(0, n-1)` alone cost ~50 ms — and
QuickSort makes roughly `n` such calls during a full sort, which
matches the gap between the two lines.

**The real value of randomization is not speed on random data — it is
worst-case protection.** A deterministic pivot rule (`first`, `last`,
or even `middle`) can be defeated by adversarial input: e.g. sorted or
reverse-sorted arrays force `first`/`last` pivots into the O(n²)
worst case. The randomized version makes the expected running time
O(n log n) **regardless of the input distribution**, because the
adversary cannot predict the pivot. So:

- For **uniformly random data** → deterministic middle pivot is slightly
  faster (no RNG overhead).
- For **unknown or potentially adversarial data** → randomized pivot
  is the safer default, trading a small constant-factor slowdown for
  a guaranteed expected-case bound.

This matches the standard textbook conclusion: randomization buys
robustness, not raw speed.

---

## Task 2 — Greedy schedule (set cover)

### Algorithm

Classical greedy approximation for the Set Cover problem:

1. While some subject is still uncovered:
   1. For each remaining teacher, compute how many uncovered subjects
      they can teach.
   2. Pick the teacher who covers the most. **Tie-break by age — younger wins.**
   3. Assign that intersection to the teacher; remove those subjects.

Complexity: **O(k · m)** per iteration, with at most min(k, m) iterations,
giving **O(k² · m)** overall — trivial for the homework's data sizes.

Approximation guarantee: the greedy set cover approximates the optimum
within a factor of H(n) = O(log n) — the best achievable in polynomial
time under standard complexity assumptions.

### Result on the assignment's input

```
Class Schedule:
Natalie Stevens, 29 years old, email: n.stevens@example.com
   Teaches subjects: Biology, Chemistry

Daniel Brown, 35 years old, email: d.brown@example.com
   Teaches subjects: Informatics, Physics

Alexander Evans, 45 years old, email: a.evans@example.com
   Teaches subjects: Mathematics
```

3 teachers cover all 5 subjects:

- Iter 1: four teachers tie at 2 subjects each → youngest (Stevens, 29) wins, takes {Biology, Chemistry}.
- Iter 2: three teachers tie at 2 remaining each → youngest (Brown, 35) wins, takes {Physics, Informatics}.
- Iter 3: only {Mathematics} left → Evans (45) takes it.

### Note on the input data

The assignment text writes **"Computer Science"** in two teachers'
capabilities but lists **"Informatics"** in the subject set. We treat
these as the same course (the assignment is using both names
interchangeably for one subject) and use the canonical `"Informatics"`
throughout so the greedy algorithm can in fact cover every required
subject. If you read the text literally with two separate names,
nobody can teach `"Informatics"`, the algorithm correctly returns
`None`, and the program prints the "impossible to cover" message.

### Edge cases handled

- **Uncoverable subject set** → `create_schedule` returns `None`, and
  `main` prints `"It is impossible to cover all subjects with the
  available teachers."` as required.
- **Empty subject set** → returns an empty schedule.
- **Defensive copy** of `subjects` and `teachers`; teacher objects'
  `assigned_subjects` field is reset at the start so the function is
  safe to call multiple times.
