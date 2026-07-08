# PawPal+ Project Reflection

## 1. System Design

**a. Initial design**

Three actions:
- Add a pet
- Add a task for a pet
- Mark task as complete

Objects
- Owner
  -  Attributes
      -  name 
      -  pets
  -  Methods  
      - add pet for owner  
      - Remove a pet
      - get all tasks
      - get pets
    
- Pet
    -  Attributes
       - name
       - breed
       - schedule
  -  Methods  
      - add name for pet
      - add task
      - remove task
      - get tasks
      - get incomplete tasks     
- Schedule
    -  Attributes
        task
        time
    -  Methods
        - Add a task
        - Remove a task    
- Task
    -  Attributes
       - name
       - done or not
    -  Methods
       - mark complete
       - return status

- Briefly describe your initial UML design.
- What classes did you include, and what responsibilities did you assign to each?
There are four main classes/objects, with the following flow: owner has a pet, pet has a schedule, and schedule consists of tasks. There are several attributes and functions as a starting point, including name for owner and pet, and also lists for each component that encompasses another. For example, owner has a list of pets, each pet has a schedule, and each schedule consists of a list of tasks. 

**b. Design changes**

- Did your design change during implementation?
- If yes, describe at least one change and why you made it.

Initially I had the brainstorm included as part of 1a, then I asked AI to help me think of ideas of what other functions could be included. There are so many options, so I asked for some key functionality that would be important in an app like this, and was able to add some import functions I initially missed, like the ability to get daily tasks or get all the uncompleted tasks. 

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**

- What constraints does your scheduler consider (for example: time, priority, preferences)?
- How did you decide which constraints mattered most?

My scheduler considers all three, and it first looks at time, to see if there are any conflicts. If there are no conflicts then there is no issue. Next, priority, to ensure that higher priority tasks are looked at first, then preference. 

**b. Tradeoffs**

- Describe one tradeoff your scheduler makes.
- Why is that tradeoff reasonable for this scenario?

One tradeoff is that when two tasks land at the same time, my scheduler only *detects and warns* about the conflict rather than trying to *resolve* it automatically. The `find_conflicts()` method groups every task by its time slot and returns a plain warning message for any slot with more than one task (whether that's within one pet or across pets). It does not reorder, reschedule, or drop a task — it just surfaces the clash and lets the human decide.

This tradeoff is reasonable for a pet-care planner because the "right" resolution depends on real-world context the program does not have. Whether the owner walks the dog before feeding the cat, or shifts one task by ten minutes, is a personal judgment call, and silently auto-rescheduling could move a task the owner deliberately fixed at that time. Keeping the logic lightweight (a single O(n) pass returning strings instead of raising an exception) also means the app never crashes on a conflict and stays easy to reason about and test — a sensible level of complexity for a small planning assistant where the owner is always in the loop.

---

## 3. AI Collaboration

**a. How you used AI**

- How did you use AI tools during this project (for example: design brainstorming, debugging, refactoring)?
- What kinds of prompts or questions were most helpful?

**b. Judgment and verification**

- Describe one moment where you did not accept an AI suggestion as-is.
- How did you evaluate or verify what the AI suggested?

---

## 4. Testing and Verification

**a. What you tested**

- What behaviors did you test?
- Why were these tests important?

**b. Confidence**

- How confident are you that your scheduler works correctly?
- What edge cases would you test next if you had more time?

---

## 5. Reflection

**a. What went well**

- What part of this project are you most satisfied with?

**b. What you would improve**

- If you had another iteration, what would you improve or redesign?

**c. Key takeaway**

- What is one important thing you learned about designing systems or working with AI on this project?
