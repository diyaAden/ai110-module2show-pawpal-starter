"""PawPal+ core domain model.

Classes:
    Task      - a single care activity (description, time, frequency, status).
    Pet       - pet details plus its list of tasks.
    Owner     - manages multiple pets and access to all their tasks.
    Scheduler - the brain that retrieves, organizes, and manages tasks across pets.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import time


@dataclass
class Task:
    """A single care activity: what to do, when, how often, and whether it's done."""

    RECURRING_FREQUENCIES = ("daily", "weekly")

    name: str
    time: time
    frequency: str = "daily"
    done: bool = False

    def mark_complete(self) -> None:
        """Mark this task as done."""
        self.done = True

    def get_status(self) -> bool:
        """Return whether this task is complete."""
        return self.done

    def is_recurring(self) -> bool:
        """Report whether this task repeats on a schedule.

        A task recurs when its ``frequency`` is one of
        ``RECURRING_FREQUENCIES`` (``"daily"`` or ``"weekly"``). Any other
        value (e.g. ``"monthly"``) is treated as one-off.

        Returns:
            bool: ``True`` if the task repeats, ``False`` otherwise.
        """
        return self.frequency in self.RECURRING_FREQUENCIES

    def next_occurrence(self) -> Task | None:
        """Build the next scheduled instance of this task, if it recurs.

        Algorithm: if the task is recurring, return a brand-new ``Task`` that
        copies this one's name, time, and frequency but starts with
        ``done=False``; the original is left untouched. Non-recurring tasks
        produce no successor.

        Returns:
            Task | None: A fresh, not-done copy for the next occurrence, or
            ``None`` when the task's frequency does not recur.
        """
        if not self.is_recurring():
            return None
        return Task(self.name, self.time, frequency=self.frequency)


@dataclass
class Pet:
    """Stores pet details and its list of care tasks."""

    name: str
    breed: str
    tasks: list[Task] = field(default_factory=list)

    def set_name(self, name: str) -> None:
        """Rename the pet."""
        self.name = name

    def add_task(self, task: Task) -> None:
        """Add a task for this pet."""
        self.tasks.append(task)

    def remove_task(self, task: Task) -> None:
        """Remove a task from this pet."""
        self.tasks.remove(task)

    def get_tasks(self) -> list[Task]:
        """Return all tasks for this pet, ordered by time."""
        return sorted(self.tasks, key=lambda task: task.time)

    def get_incomplete_tasks(self) -> list[Task]:
        """Return the tasks that are not yet done."""
        return [task for task in self.get_tasks() if not task.done]


@dataclass
class Owner:
    """Manages multiple pets and provides access to all their tasks."""

    name: str
    pets: list[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet) -> None:
        """Add a pet to this owner."""
        self.pets.append(pet)

    def remove_pet(self, pet: Pet) -> None:
        """Remove a pet from this owner."""
        self.pets.remove(pet)

    def get_pets(self) -> list[Pet]:
        """Return all of this owner's pets."""
        return self.pets

    def get_all_tasks(self) -> list[Task]:
        """Return every task across all of this owner's pets."""
        return [task for pet in self.pets for task in pet.get_tasks()]


@dataclass
class Scheduler:
    """The brain: retrieves, organizes, and manages tasks across an owner's pets."""

    owner: Owner

    def all_tasks(self) -> list[tuple[Pet, Task]]:
        """Return every (pet, task) pair across all pets, ordered by time."""
        pairs = [(pet, task) for pet in self.owner.pets for task in pet.get_tasks()]
        return sorted(pairs, key=lambda pair: pair[1].time)

    def pending_tasks(self) -> list[tuple[Pet, Task]]:
        """Return the not-yet-done (pet, task) pairs, ordered by time."""
        return [(pet, task) for pet, task in self.all_tasks() if not task.done]

    def tasks_by_pet(self) -> dict[str, list[Task]]:
        """Group each pet's tasks (ordered by time) under the pet's name."""
        return {pet.name: pet.get_tasks() for pet in self.owner.pets}

    def build_daily_plan(self) -> list[tuple[Pet, Task]]:
        """Build today's plan: all pending tasks across pets, ordered by time."""
        return self.pending_tasks()

    def find_conflicts(self) -> list[str]:
        """Detect tasks scheduled at the same time and return warning messages.

        Lightweight strategy (single pass, O(n) over all tasks): bucket every
        ``(pet, task)`` pair into a dict keyed by ``task.time``, then walk the
        buckets in time order and flag any slot holding more than one task. A
        clash is reported whether it occurs within a single pet or across
        different pets. Rather than raising, the method returns strings so the
        caller can surface conflicts without crashing the program.

        Returns:
            list[str]: One human-readable warning per conflicting time slot,
            ordered by time. Empty when no two tasks share a time.
        """
        by_time: dict[time, list[tuple[Pet, Task]]] = {}
        for pet, task in self.all_tasks():
            by_time.setdefault(task.time, []).append((pet, task))

        warnings: list[str] = []
        for slot in sorted(by_time):
            clashing = by_time[slot]
            if len(clashing) > 1:
                labels = ", ".join(f"{pet.name}'s '{task.name}'" for pet, task in clashing)
                warnings.append(
                    f"⚠️ Conflict at {slot.strftime('%H:%M')}: {labels} "
                    f"are scheduled at the same time."
                )
        return warnings

    def filter_tasks(
        self, done: bool | None = None, pet_name: str | None = None
    ) -> list[tuple[Pet, Task]]:
        """Return (pet, task) pairs matching the given filters, ordered by time.

        Starts from every task (already time-sorted) and narrows the list by
        applying each supplied filter in turn, so multiple filters combine as a
        logical AND.

        Args:
            done: If given, keep only tasks whose completion status equals this
                value (``True`` for done, ``False`` for pending). ``None``
                ignores completion status.
            pet_name: If given, keep only tasks belonging to the pet with this
                name. ``None`` ignores the pet.

        Returns:
            list[tuple[Pet, Task]]: The matching pairs ordered by time. With no
            filters supplied, this is every task.
        """
        pairs = self.all_tasks()
        if done is not None:
            pairs = [(pet, task) for pet, task in pairs if task.done == done]
        if pet_name is not None:
            pairs = [(pet, task) for pet, task in pairs if pet.name == pet_name]
        return pairs

    def complete_task(self, task: Task) -> Task | None:
        """Mark a task complete, regenerating recurring tasks.

        Marks ``task`` done, then asks it for its next occurrence. If one
        exists (daily/weekly tasks), the owning pet is located and the fresh
        instance is appended to that pet's task list so the routine continues.
        Non-recurring tasks simply stay complete.

        Args:
            task: The task to mark complete. Expected to belong to one of this
                owner's pets.

        Returns:
            Task | None: The newly created next-occurrence task that was added,
            or ``None`` if the task does not recur (or its pet can't be found).
        """
        task.mark_complete()
        next_task = task.next_occurrence()
        if next_task is None:
            return None
        pet = self._pet_for_task(task)
        if pet is not None:
            pet.add_task(next_task)
        return next_task

    def _pet_for_task(self, task: Task) -> Pet | None:
        """Find which pet owns a given task.

        Scans the owner's pets and matches by object identity (``is``) rather
        than value equality, so two distinct tasks that happen to share the
        same fields are never confused.

        Args:
            task: The task instance to locate.

        Returns:
            Pet | None: The pet whose task list contains this exact object, or
            ``None`` if no pet owns it.
        """
        for pet in self.owner.pets:
            if any(candidate is task for candidate in pet.tasks):
                return pet
        return None
