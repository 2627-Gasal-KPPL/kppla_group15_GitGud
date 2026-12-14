# Kanban Board in the Terminal

A Kanban board for the terminal. Tasks sit in three columns (To Do, Doing and
Done), and you move around the board with the keyboard.

## Members
- Tubagus Muhamad Afif (NRP: 5025251083)
- Fayyadh Ahmad Zuri (NRP: 5025251225)

## How to Run
Needs Python 3 (tested on Python 3.11).

On Windows, install `curses` support first:
```
pip install windows-curses
```

Then run:
```
python src/kanban.py
```

Your tasks are saved in `tasks.json` in the folder you run the app from.
The terminal must be at least 60x15.

To run the automatic tests (29 unit and 22 system tests):
```
python -m unittest discover tests
```

## Example
Press `n`, type `Write tests` and press Enter. The task goes to the bottom of
To Do and stays selected:
```
 To Do (3)             Doing (1)             Done (2)
 --------------------  --------------------  --------------------
   Draw diagram          Fix save bug          Set up repo
   Update README                               Write plan
 > Write tests

 arrows select  shift+arrow move  n new  del delete  q quit
 Task added
```
Then press Shift + right arrow (or `]`). The task moves to Doing:
```
 To Do (2)             Doing (2)             Done (2)
 --------------------  --------------------  --------------------
   Draw diagram          Fix save bug          Set up repo
   Update README       > Write tests           Write plan

 arrows select  shift+arrow move  n new  del delete  q quit
 Task moved to Doing
```

## Keys
| Key | What it does |
|-----|--------------|
| Left / right arrow | Select a column |
| Up / down arrow | Select a task |
| Shift + left / right arrow (or `[` / `]`) | Move the task left / right |
| `n` | New task (Enter saves, Esc cancels) |
| Delete (or Backspace) | Delete the task (press `y` or Enter to confirm, `n` or Esc to cancel) |
| `q` or Ctrl+C | Save and quit |

## Project Files
| File | What is in it |
|------|---------------|
| [docs/01_plan.md](docs/01_plan.md) | Plan: the app, its users, SDLC method (Waterfall), member tasks, schedule |
| [docs/02_requirements.md](docs/02_requirements.md) | Requirements R1-R5 |
| [docs/03_use_case/use_cases.md](docs/03_use_case/use_cases.md) | Use cases UC1-UC5 and the [use case diagram](docs/03_use_case/use_case_diagram.jpg) |
| [docs/04_design.md](docs/04_design.md) | Design: architecture, keys, screen, messages, `tasks.json` format, every function |
| [docs/05_testing.md](docs/05_testing.md) | Testing: test plan, test cases T1-T22, test runs and bugs found |
| [src/kanban.py](src/kanban.py) | The app: board logic (no curses) and the screen and main loop (curses) |
| [tests/test_board.py](tests/test_board.py) | Unit tests for the board logic |
| [tests/test_system.py](tests/test_system.py) | System tests T1-T22, run with a fake screen |
