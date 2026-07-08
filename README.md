# PawPal+ (Module 2 Project)

You are building **PawPal+**, a Streamlit app that helps a pet owner plan care tasks for their pet.

## Scenario

A busy pet owner needs help staying consistent with pet care. They want an assistant that can:

- Track pet care tasks (walks, feeding, meds, enrichment, grooming, etc.)
- Consider constraints (time available, priority, owner preferences)
- Produce a daily plan and explain why it chose that plan

Your job is to design the system first (UML), then implement the logic in Python, then connect it to the Streamlit UI.

## What you will build

Your final app should:

- Let a user enter basic owner + pet info
- Let a user add/edit tasks (duration + priority at minimum)
- Generate a daily schedule/plan based on constraints and priorities
- Display the plan clearly (and ideally explain the reasoning)
- Include tests for the most important scheduling behaviors

## Getting started

### Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Suggested workflow

1. Read the scenario carefully and identify requirements and edge cases.
2. Draft a UML diagram (classes, attributes, methods, relationships).
3. Convert UML into Python class stubs (no logic yet).
4. Implement scheduling logic in small increments.
5. Add tests to verify key behaviors.
6. Connect your logic to the Streamlit UI in `app.py`.
7. Refine UML so it matches what you actually built.

## ✨ Features

PawPal+ organizes care tasks for one owner across any number of pets. The scheduling logic lives in `pawpal_system.py` (`Task`, `Pet`, `Owner`, `Scheduler`); the algorithms it implements are:

- **Sorting by time** — every task list is returned in chronological order by `task.time`. `Pet.get_tasks()` sorts a single pet's tasks, and `Scheduler.all_tasks()` interleaves tasks from all pets into one time-ordered plan, regardless of the order they were added.
- **Daily plan generation** — `Scheduler.build_daily_plan()` produces the day's agenda: every *pending* (pet, task) pair across all pets, ordered by time.
- **Conflict warnings** — `Scheduler.find_conflicts()` buckets tasks by time slot in a single O(n) pass and emits a human-readable warning for any slot holding more than one task. It catches both cross-pet clashes and a single pet double-booked at the same time, and reports them in time order.
- **Daily / weekly recurrence** — tasks carry a `frequency` (`daily`, `weekly`, or one-off `monthly`). `Task.is_recurring()` identifies repeating tasks, and `Task.next_occurrence()` builds a fresh, not-done copy for the next cycle.
- **Auto-regeneration on completion** — `Scheduler.complete_task()` marks a task done and, if it recurs, automatically appends a new instance to the owning pet so the routine continues. One-off tasks simply stay complete.
- **Filtering and grouping** — `Scheduler.filter_tasks(done=..., pet_name=...)` narrows the plan by completion status and/or pet (combined as a logical AND), and `Scheduler.tasks_by_pet()` groups each pet's time-ordered tasks under its name.
- **Status tracking** — each `Task` tracks a `done` flag via `mark_complete()` / `get_status()`, which drives pending vs. completed views.

## 🖥️ Sample Output

Paste a sample of your app's CLI or Streamlit output here so a reader can see what a generated plan looks like:

```
# e.g.:
# Daily plan for Biscuit (Golden Retriever):
#   08:00 — Morning walk (30 min) [priority: high]
#   09:00 — Feeding (10 min) [priority: high]
#   ...
```

Sample Output: 

Today's Schedule for Jordan
========================================
07:30  Mochi    Morning walk (daily) [pending]
08:00  Rex      Breakfast (daily) [pending]
14:30  Rex      Vet visit (weekly) [pending]
18:00  Mochi    Evening walk (daily) [pending]

## 🧪 Testing PawPal+

Run the full test suite from the project root:

```bash
python -m pytest
```

### What the tests cover

The suite in `tests/test_pawpal.py` (18 tests) exercises the core domain model:

- **Sorting correctness** — tasks are returned in chronological order, both within a single pet and interleaved across all of an owner's pets, regardless of insertion order.
- **Recurrence logic** — completing a `daily` task marks it done and creates a fresh, not-done instance for the next occurrence on the same pet; one-off (e.g. `monthly`) tasks are never regenerated.
- **Conflict detection** — the `Scheduler` flags duplicate time slots (both across pets and within one pet), reports them in time order, and returns no warnings when all times are distinct.
- **Filtering & grouping** — filtering by pet name and by completion status, excluding completed tasks from the pending list, and grouping each pet's time-ordered tasks by name.

### Sample test output

```
============================= test session starts ==============================
platform darwin -- Python 3.13.14, pytest-9.1.1, pluggy-1.6.0
rootdir: /Users/diyaadengada/Code Projects/ai110-module2show-pawpal-starter
plugins: anyio-4.14.0
collected 18 items

tests/test_pawpal.py ..................                                  [100%]

============================== 18 passed in 0.02s ==============================
```

### Confidence Level

**★★★★☆ (4 / 5)**

All 18 tests pass and cover the three highest-risk behaviors — sorting, recurrence, and conflict detection — plus filtering and grouping. Confidence is held at 4 rather than 5 because the tests target the pure domain logic only: the Streamlit UI in `app.py` is not yet under test, and recurrence is verified structurally (a new task is created) rather than against real calendar dates.

## 📐 Smarter Scheduling

> Fill in once you've implemented scheduling logic.

| Feature | Method(s) | Notes |
|---------|-----------|-------|
| Task sorting | `Pet.get_tasks()`, `Scheduler.all_tasks()` | Sorted chronologically by `task.time`, across all pets |
| Filtering | `Scheduler.filter_tasks()`, `pending_tasks()` | By completion status and/or pet name, combined as AND |
| Conflict handling | `Scheduler.find_conflicts()` | Flags duplicate time slots (within or across pets), single O(n) pass |
| Recurring tasks | `Task.is_recurring()`, `next_occurrence()`, `Scheduler.complete_task()` | `daily`/`weekly` regenerate on completion; `monthly` is one-off |

## 📸 Demo Walkthrough

### Main UI features

Launch the Streamlit app with `streamlit run app.py`. The single-page interface lets a user:

- **Set the owner** — edit the owner's name at the top of the page.
- **Add a pet** — enter a name and breed and click **Add pet**. Pets persist across interactions via Streamlit session state.
- **Add a task** — pick which pet the task is for, then enter a task name, a time, and a frequency (`daily`, `weekly`, or `monthly`), and click **Add task**.
- **View today's schedule** — a live table shows all pending tasks across every pet, sorted by time, with columns for Time, Pet, Task, and Frequency.

### Example workflow

1. Open the app and set the owner name to **Jordan**.
2. Add a pet: **Mochi**, a Shiba Inu.
3. Add a task for Mochi: **Evening walk** at **18:00**, frequency **daily**.
4. Add a second task for Mochi: **Morning walk** at **07:30**, frequency **daily** — deliberately entered *after* the later task.
5. Scroll to **Today's Schedule** and see the two tasks automatically reordered by time (07:30 before 18:00).
6. Add a second pet, **Rex** (Labrador), and give it a **Breakfast** task at **07:30** — the same slot as Mochi's morning walk — to trigger a conflict.

### Key Scheduler behaviors shown

- **Sorting by time** — tasks entered out of order surface in chronological order in the schedule table (`Scheduler.build_daily_plan()` → `all_tasks()`).
- **Pending-only plan** — completed tasks drop out of Today's Schedule, so only outstanding work is shown.
- **Conflict warnings** — two tasks at 07:30 (Mochi's Morning walk and Rex's Breakfast) are flagged as a cross-pet clash by `Scheduler.find_conflicts()`.
- **Recurrence / filtering** — `daily` and `weekly` tasks are marked as recurring, and the plan can be filtered by pet or completion status.

### Sample CLI output

Running the domain-model demo (`python main.py`) exercises sorting, filtering, and conflict detection directly:

```
All tasks for Jordan (sorted by time)
========================================
07:30  Mochi    Morning walk (daily) [done]
07:30  Rex      Breakfast (daily) [done]
14:30  Rex      Vet visit (weekly) [pending]
18:00  Mochi    Evening walk (daily) [pending]

Pending tasks only
========================================
14:30  Rex      Vet visit (weekly) [pending]
18:00  Mochi    Evening walk (daily) [pending]

Completed tasks only
========================================
07:30  Mochi    Morning walk (daily) [done]
07:30  Rex      Breakfast (daily) [done]

Mochi's tasks only
========================================
07:30  Mochi    Morning walk (daily) [done]
18:00  Mochi    Evening walk (daily) [pending]

Mochi's pending tasks (combined filter)
========================================
18:00  Mochi    Evening walk (daily) [pending]

Schedule conflicts
========================================
⚠️ Conflict at 07:30: Mochi's 'Morning walk', Rex's 'Breakfast' are scheduled at the same time.
```
