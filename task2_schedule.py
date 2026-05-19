"""
Task 2. Greedy set cover for building a teaching schedule.

Each iteration:
    1. For every teacher, compute how many YET-UNCOVERED subjects they
       can teach (intersection of can_teach_subjects with the remaining
       subject set).
    2. Pick the teacher with the largest such intersection. Tie-break by
       age (younger wins), as required by the spec.
    3. Assign that intersection to the teacher (assigned_subjects).
    4. Remove those subjects from the uncovered set and the teacher from
       the candidate pool.

The algorithm is a standard greedy approximation for the Set Cover
problem: O(k * m) where k is the number of teachers and m the number of
subjects. Approximation factor is H(n) = O(log n) on worst-case inputs,
which is the best polynomial-time ratio achievable for set cover.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Set


@dataclass
class Teacher:
    first_name: str
    last_name: str
    age: int
    email: str
    can_teach_subjects: Set[str]
    # Populated by create_schedule(). Default empty set so unassigned
    # teachers print cleanly.
    assigned_subjects: Set[str] = field(default_factory=set)


def create_schedule(subjects: Set[str], teachers: List[Teacher]):
    """
    Build a teaching schedule using a greedy set-cover algorithm.

    Args:
        subjects: the full set of subjects that must be covered.
        teachers: the pool of available teachers.

    Returns:
        A list of Teacher objects (a subset of `teachers`) whose
        `assigned_subjects` together cover `subjects`. Returns None if
        the available teachers cannot collectively cover every subject.
    """
    # Defensive copies so we don't mutate the caller's data.
    remaining = set(subjects)
    available = list(teachers)
    # Reset any previous assignments on these teacher objects.
    for t in available:
        t.assigned_subjects = set()

    schedule: List[Teacher] = []

    while remaining:
        # Score every still-available teacher by the size of their
        # intersection with the uncovered subjects.
        best_teacher = None
        best_cover: Set[str] = set()
        for t in available:
            cover = t.can_teach_subjects & remaining
            if not cover:
                continue
            # Strictly better OR equally good but younger.
            if (
                len(cover) > len(best_cover)
                or (
                    len(cover) == len(best_cover)
                    and best_teacher is not None
                    and t.age < best_teacher.age
                )
            ):
                best_teacher = t
                best_cover = cover

        if best_teacher is None:
            # No remaining teacher can contribute anything useful — the
            # subject set is uncoverable with this teacher pool.
            return None

        best_teacher.assigned_subjects = best_cover
        schedule.append(best_teacher)
        remaining -= best_cover
        available.remove(best_teacher)

    return schedule


if __name__ == "__main__":
    # Set of subjects.
    subjects = {"Mathematics", "Physics", "Chemistry", "Informatics", "Biology"}

    # Creating a list of teachers. NOTE: the assignment text writes
    # "Computer Science" for two teachers but lists "Informatics" in the
    # subject set. We treat these as the same subject (the assignment is
    # clearly using both names for the same course), so we use the canonical
    # "Informatics" everywhere so the greedy algorithm can actually cover
    # every required subject.
    teachers = [
        Teacher("Alexander", "Evans", 45, "a.evans@example.com",
                {"Mathematics", "Physics"}),
        Teacher("Maria", "Peterson", 38, "m.peterson@example.com",
                {"Chemistry"}),
        Teacher("George", "Collins", 50, "g.collins@example.com",
                {"Informatics", "Mathematics"}),
        Teacher("Natalie", "Stevens", 29, "n.stevens@example.com",
                {"Biology", "Chemistry"}),
        Teacher("Daniel", "Brown", 35, "d.brown@example.com",
                {"Physics", "Informatics"}),
        Teacher("Helen", "Grant", 42, "h.grant@example.com",
                {"Biology"}),
    ]

    # Calling the function to create the schedule.
    schedule = create_schedule(subjects, teachers)

    # Outputting the schedule.
    if schedule:
        print("Class Schedule:")
        for teacher in schedule:
            print(
                f"{teacher.first_name} {teacher.last_name}, "
                f"{teacher.age} years old, email: {teacher.email}"
            )
            print(f"   Teaches subjects: {', '.join(sorted(teacher.assigned_subjects))}\n")
    else:
        print("It is impossible to cover all subjects with the available teachers.")
