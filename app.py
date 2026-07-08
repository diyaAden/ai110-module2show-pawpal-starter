from datetime import time

import streamlit as st

from pawpal_system import Owner, Pet, Task, Scheduler

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")

st.markdown(
    """
**PawPal+** is a pet care planning assistant. Add your pets, give each one some care
tasks, and let the scheduler build a time-ordered plan for the day across all of them.
"""
)

# --- Session "vault" -------------------------------------------------------
# st.reruns the whole script on every interaction, so the Owner must live in
# session_state to survive. Create it ONCE, on the first run only.
if "owner" not in st.session_state:
    st.session_state.owner = Owner("Jordan")

owner = st.session_state.owner

st.divider()

# --- Owner -----------------------------------------------------------------
owner.name = st.text_input("Owner name", value=owner.name)

# --- Add a pet -------------------------------------------------------------
st.subheader("Add a pet")
col1, col2 = st.columns(2)
with col1:
    new_pet_name = st.text_input("Pet name", value="Mochi")
with col2:
    new_pet_breed = st.text_input("Breed", value="Shiba Inu")

if st.button("Add pet"):
    if new_pet_name.strip():
        owner.add_pet(Pet(new_pet_name.strip(), new_pet_breed.strip()))
        st.success(f"Added {new_pet_name}.")
    else:
        st.warning("Please enter a pet name.")

# --- Add a task to a pet ---------------------------------------------------
st.subheader("Add a task")
if not owner.pets:
    st.info("Add a pet first, then you can give it tasks.")
else:
    pet_names = [pet.name for pet in owner.pets]
    selected_pet_name = st.selectbox("For which pet?", pet_names)

    col1, col2, col3 = st.columns(3)
    with col1:
        task_name = st.text_input("Task", value="Morning walk")
    with col2:
        task_time = st.time_input("Time", value=time(8, 0))
    with col3:
        task_frequency = st.selectbox("Frequency", ["daily", "weekly", "monthly"])

    if st.button("Add task"):
        pet = next(p for p in owner.pets if p.name == selected_pet_name)
        pet.add_task(Task(task_name, task_time, frequency=task_frequency))
        st.success(f"Added '{task_name}' for {selected_pet_name}.")

st.divider()

# --- Today's schedule ------------------------------------------------------
st.subheader("Today's Schedule")

scheduler = Scheduler(owner)
plan = scheduler.build_daily_plan()

if not plan:
    st.info("No pending tasks yet. Add some above to build the schedule.")
else:
    rows = [
        {
            "Time": task.time.strftime("%H:%M"),
            "Pet": pet.name,
            "Task": task.name,
            "Frequency": task.frequency,
        }
        for pet, task in plan
    ]
    st.table(rows)
