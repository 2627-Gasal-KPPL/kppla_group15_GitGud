# Testing: Kanban Board in the Terminal

## 1. Test Plan
Testing runs the app with test data and compares the result with the expected result, which is written **before** running. It can show bugs are present, not that there are none, so test cases are chosen to find the most bugs with few tests.

| Level | What is tested | How | File |
|-------|----------------|-----|------|
| Unit | Each board-logic function alone (no screen) | Automated, `unittest` | `tests/test_board.py` (29 tests) |
| System | The whole app through `main()`, test cases T1-T21 below | Automated, a fake screen stands in for the terminal | `tests/test_system.py` (21 tests) |
| Manual | The real app in a real terminal (look, resize, Shift keys) | By hand, same T1-T21 | - |

Run all automated tests:
```
python -m unittest discover tests
```
Every test is rerun after every change (**regression testing**), so a fix that breaks something else is found at once.

## 2. Test Case Design
**Black-box** (from the requirements and use cases, not the code), using:

**Equivalence partitions and boundary values** for the title length (R1, UC1):
| Partition | Example | Expected | Test |
|-----------|---------|----------|------|
| Empty | `""` | Title cannot be empty | T2 |
| Only spaces | `"   "` | Title cannot be empty | T3 |
| Valid, 1-100 characters | `"Buy milk"` | Task added | T1 |
| Too long, over 100 | 101 characters | Title too long (max 100) | T4 |

Boundaries tested in `test_board.py`: **0, 1, 100, 101** characters.

**Partitions for the other inputs:**
- Column: To Do (left edge), Doing (middle), Done (right edge), and an empty column (T9, T13, T14, T17).
- `tasks.json`: missing, valid, not JSON, JSON with the wrong shape (T18-T20).

**List guidelines:** delete the first, middle, last and only task; move a task from the middle of a column (`test_board.py`).

**Happy and sad paths:** every use case has its main flow tested, and every "wrong input" line in UC1-UC5 has its own test.

## 3. System Test Cases
Precondition for every case: the app starts in an empty folder, with the board given in the Input column (none = no `tasks.json`).

| ID | Req | Input | Expected |
|----|-----|-------|----------|
| T1 | R1 | To Do has "Old task"; `n`, `Buy milk`, Enter | "Buy milk" added to the bottom of To Do and selected |
| T2 | R1 | `n`, Enter | Title cannot be empty |
| T3 | R1 | `n`, four spaces, Enter | Title cannot be empty |
| T4 | R1 | `n`, a 101-character title, Enter | Title too long (max 100) |
| T5 | R1 | `n`, `Buy`, Esc | Nothing is added |
| T6 | R2 | A, B, C in To Do, Doing, Done; right arrow | B (Doing) is selected |
| T7 | R2 | Same board; right arrow, then left arrow | A (To Do) is selected again |
| T8 | R2 | To Do has A1, A2; down arrow | A2 is selected |
| T9 | R2 | Same board as T6; right arrow three times | Cursor stays on C in Done, no crash |
| T10 | R2 | `x` | Unknown key: x |
| T11 | R2 | Terminal 40x10 | Terminal too small (need 60x15), no crash |
| T12 | R3 | To Do has A; Shift + right arrow | A moves to the bottom of Doing, stays selected, "Task moved to Doing" |
| T13 | R3 | Done has C; Shift + right arrow on it | Already in Done |
| T14 | R3 | To Do has A; Shift + left arrow | Already in To Do |
| T15 | R4 | To Do has A, B; Delete, `y` | A deleted, B left |
| T16 | R4 | To Do has A, B; Delete, `n` | Delete cancelled, both tasks still there |
| T17 | R4 | Empty board; Delete | No task selected |
| T18 | R5 | Add "Keep me", `q`, start again | "Keep me" is still there |
| T19 | R5 | No `tasks.json` | Empty board, no crash |
| T20 | R5 | `tasks.json` contains `{oops` | Empty board, `tasks.json.bak` created, warning shown |
| T21 | R5 | Add "Keep me", Ctrl+C, start again | App closes without an error and "Keep me" is still there |

## 4. Test Runs
All tests run on one file, `src/kanban.py`. It was tested three times (14 December 2026), and each fix was pushed as a new commit of the same file:

| Run | When | `src/kanban.py` at that point |
|-----|------|-------------------------------|
| Testing 1 | After the code was finished (Code part 1 and 2) | First complete version |

Each run uses the same command:
```
python -m unittest discover tests
```

### Testing 1: finished code
| Tests | Passed | Failed |
|-------|--------|--------|
| System | 17 / 21 | T5, T9, T20, T21 |
| Unit | 25 / 29 | `test_right_of_last_column_stays_in_done`, `test_100_characters_is_accepted`, `test_broken_file_gives_empty_board_and_backup`, `test_wrong_shape_is_treated_as_broken` |

| Bug | Found by | Actual result | Fault in the code | Fixed in |
|-----|----------|---------------|-------------------|----------|
| B1 | T9; unit: right of Done | App crashed with `IndexError` | `clamp_cursor` allowed column 3 (`len(COLUMNS)` instead of `LAST_COLUMN`) | Before Testing 2 |
| B2 | T20; unit: broken file, wrong shape | No `tasks.json.bak` created | `load_board` did not copy the broken file | Before Testing 2 |
| B3 | Unit: `test_100_characters_is_accepted` | A 100-character title was refused: "Title too long (max 100)" | `add_task` used `>=` instead of `>` (off-by-one at the boundary) | Before Testing 2 |
| B4 | T5 | `n`, `Buy`, Esc, Enter still added "Buy" | `ask_title` did not check for Esc | Before Testing 2 |
| B5 | T21 | App ended with a `KeyboardInterrupt` error and the task was not saved | `main` did not catch Ctrl+C | Before Testing 2 |

- B1 and B2 come from Code part 1 (board logic, saving and loading); B3-B5 from Code part 2.
- **B3 was found only by a unit test:** T4 tests 101 characters, which is refused anyway. Only the boundary value 100 shows the bug. This is why boundary value analysis tests both sides of each edge.

### Testing 2: after fixing B1-B5
Test case T22 (cursor on an empty column) was added to `tests/test_system.py` before this run.

| Tests | Passed | Failed |
|-------|--------|--------|
| System | 19 / 22 | T12, T15, T22 |
| Unit | 27 / 29 | `test_move_right_goes_to_bottom_of_next_column_and_cursor_follows`, `test_move_left_from_doing_goes_to_todo` |

B1-B5 are fixed: T5, T9, T20, T21 and the four unit tests that failed in Testing 1 now pass (regression testing shows the fixes broke nothing that passed before).

| Bug | Found by | Actual result | Fault in the code | Fixed in |
|-----|----------|---------------|-------------------|----------|
| B6 | T12; unit: move right, move left | The task moved, but the cursor stayed in the old column and selected nothing | `move_task` returned the old `col` instead of `new_col` | Before Testing 3 |
| B7 | T15 | Delete, `y` cancelled the delete: "Delete cancelled" | `CONFIRM_KEYS` held only Enter, not `y` | Before Testing 3 |
| B8 | T22 | On an empty column "(empty)" was drawn, but not highlighted, so the cursor seemed lost | `draw_column` returned no cursor mark for an empty column | Before Testing 3 |

- B6 is in Code part 1 (board logic); B7 and B8 are in Code part 2 (screen and main loop).
- **B6 was found by both levels**, but the unit test points straight at `move_task`, while T12 shows only that the screen looks wrong.

