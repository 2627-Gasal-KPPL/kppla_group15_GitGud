# Design: Kanban Board in the Terminal

## 1. Architecture Design
**Strategy: structured (function-oriented) design.** The app is a simple loop (read a key, change the board, save, redraw) and the data keeps one simple shape, so small functions that each do one job fit better than classes.

One Python file, `src/kanban.py`, using `curses`, in two layers:
```
 keyboard --> [ Screen and main loop ] --calls--> [ Board logic ] --reads/writes--> tasks.json
              curses: draw, read keys             plain Python, no curses
```
- **Board logic** knows nothing about the screen, so it can be tested alone (`tests/test_board.py`).
- **Screen and main loop** turns keys into calls to the board logic and shows the result.

## 2. Interface Design

### Commands
| Key | Action | Req |
|-----|--------|-----|
| Left / right arrow | Select the column left / right | R2 |
| Up / down arrow | Select the task above / below | R2 |
| Shift + left arrow (or `[`) | Move task one column left | R3 |
| Shift + right arrow (or `]`) | Move task one column right | R3 |
| `n` | New task in To Do (Enter saves, Esc cancels) | R1 |
| Delete (or Backspace) | Delete task: `y` or Enter confirms, any other key cancels | R4 |
| `q` / Ctrl+C | Save and quit | R5 |

### Screen
```
 To Do (3)          Doing (1)          Done (2)
 -----------------  -----------------  -----------------
 > Write tests        Fix save bug       Set up repo
   Draw diagram                          Write plan
   Update README

 arrows select  shift+arrows move  n new  del delete  q quit
 Task moved to Doing
```
- Selected task: `> ` and reverse colours, in the active column only.
- Long titles are cut with `...` on screen; the file keeps the full title.
- Empty column: `(empty)`. Long columns scroll to keep the selected task visible.
- Second-to-last line: keys. Last line: latest message, until the next key.
- Minimum size 60x15. Smaller: only "Terminal too small (need 60x15)", redrawn after a resize.

### Messages (basic and alternative flows)
| Use case | Situation | Message |
|----------|-----------|---------|
| UC1 | Task added | Task added |
| UC1 | Empty title or only spaces | Title cannot be empty |
| UC1 | Title over 100 characters | Title too long (max 100) |
| UC1 | Esc while typing | Add cancelled (nothing added) |
| UC2 | Key the app does not use | Unknown key: `<key>` |
| UC2 | Terminal smaller than 60x15 | Terminal too small (need 60x15) |
| UC3 | Task moved | Task moved to `<column>` |
| UC3 | Shift + right in Done / Shift + left in To Do | Already in Done / Already in To Do |
| UC3, UC4 | Move or delete in an empty column | No task selected |
| UC4 | Delete asked | Delete "`<title>`"? (y/n) |
| UC4 | Task deleted / any other key | Task deleted / Delete cancelled |
| UC5 | `tasks.json` broken at start | Could not read tasks.json, saved a copy as tasks.json.bak |
| UC5 | Saving fails | Could not save: `<reason>` (app keeps running) |

### Cursor Rules
- Start: first task in To Do.
- At an edge, moving further does nothing.
- New column: same row, or its last task if shorter.
- After add: the new task, at the bottom of To Do.
- After move: follows the task to the bottom of its new column.
- After delete: the task now in that position, or the one above if it was last.

## 3. Data Design
Saved in `tasks.json`, in the folder the app runs from:
```json
{
  "version": 1,
  "columns": {
    "todo":  [{"title": "Write tests"}],
    "doing": [{"title": "Fix save bug"}],
    "done":  []
  }
}
```
- List order = screen order. A title is 1-100 characters, with no spaces at the start or end.
- The app saves after every add, move and delete, and again on quit (R5).
- Save writes `tasks.json.tmp`, then replaces `tasks.json`, so a crash can't leave a half-written file.
- A missing file gives an empty board. A broken file (not JSON, or the wrong shape) is copied to `tasks.json.bak`, then the app starts empty.

## 4. Component Design
### Board logic (no curses)
| Function | Job | Req |
|----------|-----|-----|
| `empty_board()` | New board with three empty columns | R5 |
| `tasks_in(board, col)` | The task list of one column | - |
| `add_task(board, title)` | Trim and check the title, add it to the bottom of To Do; return `""` or the error | R1 |
| `clamp_cursor(board, col, row)` | Keep the cursor on a real column and task | R2 |
| `move_task(board, col, row, direction)` | Move a task one column; return the new cursor and `""` or the error | R3 |
| `delete_task(board, col, row)` | Remove a task; return the row to select next | R4 |
| `save_board(board, path)` | Write `tasks.json` safely | R5 |
| `load_board(path)` | Read `tasks.json`; empty board and `.bak` if missing or broken | R5 |

### Screen and main loop (curses)
| Function | Job | Req |
|----------|-----|-----|
| `draw(screen, board, col, row, message)` | Draw the columns, keys line and message line | R2 |
| `ask_title(screen)` | Read a title; Esc cancels | R1 |
| `handle_add` / `handle_move` / `handle_delete` | Call the board logic, save, and pick the message | R1, R3, R4 |
| `save(board)` | Save, and turn an error into a message | R5 |
| `run(screen, board, message)` | Loop: draw, read one key, call the matching function | R1-R4 |
| `main(screen)` | Load, run, save on quit or Ctrl+C | R5 |

Example flow for "add task" (UC1): `n` -> `handle_add` -> `ask_title` -> `add_task` -> `save` -> `draw`.

