"""Tests for the PawPal+ domain model."""

from datetime import time

import pytest

from pawpal_system import Owner, Pet, Scheduler, Task


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def scheduler():
    """An owner with two pets whose tasks are deliberately out of time order."""
    mochi = Pet("Mochi", "Shiba Inu")
    mochi.add_task(Task("Evening walk", time(18, 0)))
    mochi.add_task(Task("Breakfast", time(8, 0)))

    luna = Pet("Luna", "Tabby")
    luna.add_task(Task("Litter change", time(12, 0)))

    owner = Owner("Diya")
    owner.add_pet(mochi)
    owner.add_pet(luna)
    return Scheduler(owner)


# ---------------------------------------------------------------------------
# Task basics
# ---------------------------------------------------------------------------


def test_mark_complete_changes_status():
    """Calling mark_complete() flips a task from not-done to done."""
    task = Task("Morning walk", time(7, 30))

    assert task.done is False
    assert task.get_status() is False

    task.mark_complete()

    assert task.done is True
    assert task.get_status() is True


def test_adding_task_increases_pet_task_count():
    """Adding a task to a Pet increases that pet's task count."""
    pet = Pet("Mochi", "Shiba Inu")

    assert len(pet.get_tasks()) == 0

    pet.add_task(Task("Breakfast", time(8, 0)))

    assert len(pet.get_tasks()) == 1

    pet.add_task(Task("Evening walk", time(18, 0)))

    assert len(pet.get_tasks()) == 2


# ---------------------------------------------------------------------------
# Sorting correctness — tasks are returned in chronological order
# ---------------------------------------------------------------------------


def test_pet_tasks_sorted_chronologically():
    """Pet.get_tasks() returns tasks ordered by time regardless of insert order."""
    pet = Pet("Mochi", "Shiba Inu")
    pet.add_task(Task("Evening walk", time(18, 0)))
    pet.add_task(Task("Breakfast", time(8, 0)))
    pet.add_task(Task("Lunch", time(12, 30)))

    times = [task.time for task in pet.get_tasks()]

    assert times == [time(8, 0), time(12, 30), time(18, 0)]


def test_scheduler_all_tasks_sorted_across_pets(scheduler):
    """Scheduler.all_tasks() interleaves tasks from every pet in time order."""
    times = [task.time for _pet, task in scheduler.all_tasks()]

    assert times == [time(8, 0), time(12, 0), time(18, 0)]
    assert times == sorted(times)


def test_owner_get_all_tasks_returns_every_task(scheduler):
    """Owner.get_all_tasks() collects tasks from all pets, each pet's in order."""
    names = [task.name for task in scheduler.owner.get_all_tasks()]

    assert sorted(names) == ["Breakfast", "Evening walk", "Litter change"]


# ---------------------------------------------------------------------------
# Recurrence logic — completing a daily task creates the next day's task
# ---------------------------------------------------------------------------


def test_daily_task_is_recurring():
    """A daily task reports itself as recurring; a monthly one does not."""
    assert Task("Walk", time(7, 0), frequency="daily").is_recurring() is True
    assert Task("Vet visit", time(9, 0), frequency="monthly").is_recurring() is False


def test_next_occurrence_creates_fresh_incomplete_copy():
    """next_occurrence() copies name/time/frequency but resets done to False."""
    task = Task("Morning walk", time(7, 30), frequency="daily")
    task.mark_complete()

    nxt = task.next_occurrence()

    assert nxt is not None
    assert nxt is not task
    assert nxt.name == "Morning walk"
    assert nxt.time == time(7, 30)
    assert nxt.frequency == "daily"
    assert nxt.done is False
    # The original task is left untouched.
    assert task.done is True


def test_non_recurring_task_has_no_next_occurrence():
    """A one-off task produces no successor."""
    task = Task("Vet visit", time(9, 0), frequency="monthly")

    assert task.next_occurrence() is None


def test_completing_daily_task_creates_next_task(scheduler):
    """Completing a daily task adds a new not-done instance to the same pet."""
    mochi = scheduler.owner.pets[0]
    breakfast = next(t for t in mochi.tasks if t.name == "Breakfast")
    before = len(mochi.tasks)

    new_task = scheduler.complete_task(breakfast)

    # A brand-new task was created and attached to the same pet.
    assert new_task is not None
    assert len(mochi.tasks) == before + 1
    assert new_task in mochi.tasks
    assert breakfast.done is True
    assert new_task.done is False
    assert new_task.name == "Breakfast"
    assert new_task.time == breakfast.time


def test_completing_non_recurring_task_creates_no_new_task():
    """Completing a one-off task marks it done without regenerating it."""
    pet = Pet("Luna", "Tabby")
    vet = Task("Vet visit", time(9, 0), frequency="monthly")
    pet.add_task(vet)
    scheduler = Scheduler(Owner("Diya", [pet]))

    result = scheduler.complete_task(vet)

    assert result is None
    assert vet.done is True
    assert len(pet.tasks) == 1


# ---------------------------------------------------------------------------
# Conflict detection — duplicate times are flagged
# ---------------------------------------------------------------------------


def test_find_conflicts_flags_duplicate_time_across_pets():
    """Two pets with tasks at the same time produce one conflict warning."""
    dog = Pet("Mochi", "Shiba Inu")
    dog.add_task(Task("Walk", time(8, 0)))
    cat = Pet("Luna", "Tabby")
    cat.add_task(Task("Feed", time(8, 0)))
    scheduler = Scheduler(Owner("Diya", [dog, cat]))

    conflicts = scheduler.find_conflicts()

    assert len(conflicts) == 1
    assert "08:00" in conflicts[0]
    assert "Mochi" in conflicts[0]
    assert "Luna" in conflicts[0]


def test_find_conflicts_flags_duplicate_time_within_one_pet():
    """A single pet double-booked at one time is flagged."""
    pet = Pet("Mochi", "Shiba Inu")
    pet.add_task(Task("Walk", time(8, 0)))
    pet.add_task(Task("Feed", time(8, 0)))
    scheduler = Scheduler(Owner("Diya", [pet]))

    conflicts = scheduler.find_conflicts()

    assert len(conflicts) == 1
    assert "08:00" in conflicts[0]


def test_no_conflicts_when_all_times_distinct(scheduler):
    """Distinct times across the schedule produce no warnings."""
    assert scheduler.find_conflicts() == []


def test_conflicts_reported_in_time_order():
    """Multiple clashing slots are reported chronologically."""
    pet = Pet("Mochi", "Shiba Inu")
    pet.add_task(Task("Evening A", time(18, 0)))
    pet.add_task(Task("Evening B", time(18, 0)))
    pet.add_task(Task("Morning A", time(7, 0)))
    pet.add_task(Task("Morning B", time(7, 0)))
    scheduler = Scheduler(Owner("Diya", [pet]))

    conflicts = scheduler.find_conflicts()

    assert len(conflicts) == 2
    assert "07:00" in conflicts[0]
    assert "18:00" in conflicts[1]


# ---------------------------------------------------------------------------
# Filtering and grouping
# ---------------------------------------------------------------------------


def test_pending_tasks_excludes_completed(scheduler):
    """pending_tasks() drops tasks once they are marked done, staying sorted."""
    _pet, first_task = scheduler.all_tasks()[0]
    first_task.mark_complete()

    pending_times = [task.time for _pet, task in scheduler.pending_tasks()]

    assert first_task.time not in pending_times
    assert pending_times == sorted(pending_times)


def test_filter_tasks_by_pet_name(scheduler):
    """filter_tasks(pet_name=...) keeps only that pet's tasks."""
    pairs = scheduler.filter_tasks(pet_name="Mochi")

    assert {pet.name for pet, _task in pairs} == {"Mochi"}
    assert len(pairs) == 2


def test_filter_tasks_by_done_status(scheduler):
    """filter_tasks(done=True/False) partitions tasks by completion."""
    _pet, task = scheduler.all_tasks()[0]
    task.mark_complete()

    done_pairs = scheduler.filter_tasks(done=True)
    pending_pairs = scheduler.filter_tasks(done=False)

    assert all(t.done for _p, t in done_pairs)
    assert all(not t.done for _p, t in pending_pairs)
    assert len(done_pairs) == 1
    assert len(pending_pairs) == 2


def test_tasks_by_pet_groups_and_sorts(scheduler):
    """tasks_by_pet() maps each pet name to its time-ordered tasks."""
    grouped = scheduler.tasks_by_pet()

    assert set(grouped) == {"Mochi", "Luna"}
    mochi_times = [task.time for task in grouped["Mochi"]]
    assert mochi_times == [time(8, 0), time(18, 0)]
