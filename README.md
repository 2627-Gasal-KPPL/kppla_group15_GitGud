# Kanban Board in the Terminal

A Kanban board for the terminal. Tasks sit in three columns (To Do, Doing and
Done), and you move around the board with the keyboard.

## Members
- [TODO: member A name] (NRP: [TODO: NRP])
- [TODO: member B name] (NRP: [TODO: NRP])

## How to Run
Needs Python [TODO: minimum Python version].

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

To run the automatic tests:
```
python -m unittest discover tests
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

## Example
```
[TODO: paste a short copy of the board from a real run of the app]
```
