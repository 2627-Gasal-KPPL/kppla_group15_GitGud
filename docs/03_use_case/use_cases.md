# Use Cases: Kanban Board in the Terminal

![Use case diagram](use_case_diagram.jpg)

## UC1: Add Task
- **Actor:** User
- **Requirement:** R1
- **Main steps:**
  1. User presses ⁠`n`
  2. App shows `New task: ` on the bottom line
  3. User types the title and presses Enter
  4. App adds the task to the bottom of To Do, selects it and saves the board
  5. App shows "Task added"
• **Wrong input:**
  - Empty title, or only spaces: app shows "Title cannot be empty"
  - Title over 100 characters: app shows "Title too long (max 100)"
  - User presses Esc: nothing is added

## UC2: Navigate the Board
- **Actor:** User
- **Requirement:** R2
- **Main steps:**
  1. User presses the left/right arrow to select a column
  2. User presses down/up arrow to select a task
  3. App highlights the selected task
• **Wrong input:**
  - Moving past the first or last column or task: the cursor stays where it is
  - A key the app does not use: app shows "Unknown key: <key>"
  - Terminal smaller than 60x15: app shows "Terminal too small (need 60x15)"

## UC3: Move Task
- **Actor:** User
- **Requirement:** R3
- **Main steps:**
  1. User selects a task
  2. User presses Shift + right arrow (or ⁠ `]` ⁠) to move it right, or Shift + left arrow (or ⁠ `[` ⁠) to move it left
  3. App moves the task to the bottom of the next column, keeps it selected and saves the board
  4. App shows "Task moved to <column>"
• **Wrong input:**
  - Shift + right arrow on a task in Done: app shows "Already in Done"
  - Shift + left arrow on a task in To Do: app shows "Already in To Do"
  - Empty column: app shows "No task selected"


## UC4: Delete Task
- **Actor:** User
- **Requirement:** R4
- **Main steps:**
  1. User selects a task
  2. User presses Delete (or Backspace)
  3. App asks ⁠ Delete "<title>"? (y/n) ⁠
  4. User presses ⁠ y ⁠ or Enter
  5. App removes the task, saves the board and shows "Task deleted"
•⁠  ⁠*Wrong input:*
  - Empty column: app shows "No task selected"
  - Any key other than ⁠ y ⁠ or Enter at the question (for example ⁠ n ⁠ or Esc): app shows "Delete cancelled"


## UC5: Save and Load Tasks
- **Actor:** User
- **Requirement:** R5
- **Main steps:**
  1. User starts the app
  2. App loads the tasks from ⁠ tasks.json ⁠
  3. App saves the board after every add, move and delete
  4. User presses ⁠ q ⁠ (or Ctrl+C)
  5. App saves the tasks to ⁠ tasks.json ⁠ and closes
•⁠  ⁠*Wrong input:*
  - ⁠ tasks.json ⁠ is missing: app starts with an empty board
  - ⁠ tasks.json ⁠ is broken: app copies it to ⁠ tasks.json.bak ⁠, starts with an empty board and shows "Could not read tasks.json, saved a copy as tasks.json.bak"
  - Saving fails: app shows "Could not save: <reason>" and keeps running
