"""Temporary testing ground for the PawPal+ domain model.

Run with:  python main.py
"""

from datetime import time

from pawpal_system import Owner, Pet, Task, Scheduler


def print_plan(title: str, pairs: list) -> None:
    """Print a titled list of (pet, task) pairs."""
    print(title)
    print("=" * 40)
    if not pairs:
        print("  (none)")
    for pet, task in pairs:
        status = "done" if task.done else "pending"
        print(
            f"{task.time.strftime('%H:%M')}  {pet.name:8} "
            f"{task.name} ({task.frequency}) [{status}]"
        )
    print()


def main() -> None:
    # Create an owner and two pets.
    owner = Owner("Jordan")
    mochi = Pet("Mochi", "Shiba Inu")
    rex = Pet("Rex", "Labrador")
    owner.add_pet(mochi)
    owner.add_pet(rex)

    # Add tasks OUT OF ORDER (later times before earlier ones) so we can see
    # the sorting methods reorder them by time.
    mochi.add_task(Task("Evening walk", time(18, 0), frequency="daily"))
    mochi.add_task(Task("Morning walk", time(7, 30), frequency="daily"))
    rex.add_task(Task("Vet visit", time(14, 30), frequency="weekly"))
    # Breakfast for Rex clashes with Mochi's morning walk at 07:30 (cross-pet
    # conflict) so the scheduler has something to warn about.
    rex.add_task(Task("Breakfast", time(7, 30), frequency="daily"))

    # Mark a couple complete so the completion filter has something to show.
    mochi.tasks[1].mark_complete()  # Morning walk
    rex.tasks[1].mark_complete()    # Breakfast

    scheduler = Scheduler(owner)

    # --- Sorting -----------------------------------------------------------
    # all_tasks() returns every (pet, task) pair ordered by time, even though
    # the tasks were added out of order above.
    print_plan(f"All tasks for {owner.name} (sorted by time)", scheduler.all_tasks())

    # --- Filtering ---------------------------------------------------------
    print_plan("Pending tasks only", scheduler.filter_tasks(done=False))
    print_plan("Completed tasks only", scheduler.filter_tasks(done=True))
    print_plan("Mochi's tasks only", scheduler.filter_tasks(pet_name="Mochi"))
    print_plan(
        "Mochi's pending tasks (combined filter)",
        scheduler.filter_tasks(done=False, pet_name="Mochi"),
    )

    # --- Conflict detection ------------------------------------------------
    print("Schedule conflicts")
    print("=" * 40)
    conflicts = scheduler.find_conflicts()
    if not conflicts:
        print("  No conflicts found.")
    for warning in conflicts:
        print(warning)
    print()


if __name__ == "__main__":
    main()
