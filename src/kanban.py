"""Kanban Board in the Terminal.

The file has two layers (see docs/04_design.md):
  1. Board logic: plain Python, no curses, so tests/test_board.py can test it alone.
  2. Screen and main loop: curses drawing and key handling, which call the board logic.
"""
import curses
import json
import os
import shutil

FILE = "tasks.json"
COLUMNS = ["todo", "doing", "done"]
NAMES = ["To Do", "Doing", "Done"]
FIRST_COLUMN = 0
LAST_COLUMN = len(COLUMNS) - 1
MAX_TITLE_LENGTH = 100
MIN_WIDTH = 60
MIN_HEIGHT = 15
KEYS_LINE = "arrows select  shift+arrow move  n new  del delete  q quit"


# ---------- 1. board logic (no curses) ----------

def empty_board():
    return {"version": 1, "columns": {name: [] for name in COLUMNS}}


def tasks_in(board, col):
    """The task list of one column; col is 0 (To Do), 1 (Doing) or 2 (Done)."""
    return board["columns"][COLUMNS[col]]


def is_valid_board(board):
    """True if the loaded JSON has the shape the app expects (see Data Design)."""
    if not isinstance(board, dict) or not isinstance(board.get("columns"), dict):
        return False
    for name in COLUMNS:
        tasks = board["columns"].get(name)
        if not isinstance(tasks, list):
            return False
        if not all(isinstance(task, dict) and isinstance(task.get("title"), str) for task in tasks):
            return False
    return True


def load_board(path):
    """Return (board, message). A broken file is copied to .bak first, so no data is lost."""
    if not os.path.exists(path):
        return empty_board(), ""
    try:
        with open(path, encoding="utf-8") as f:
            board = json.load(f)
        if is_valid_board(board):
            return board, ""
    except (OSError, ValueError):
        pass
    shutil.copy(path, path + ".bak")
    return empty_board(), "Could not read " + path + ", saved a copy as " + path + ".bak"


def save_board(board, path):
    # Write a .tmp file and then swap it in, so a crash while writing
    # can never leave a half-written tasks.json behind.
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(board, f, indent=2)
    os.replace(tmp, path)


def add_task(board, title):
    """Add the title to the bottom of To Do. Return "" if added, else why it was refused."""
    title = title.strip()
    if title == "":
        return "Title cannot be empty"
    if len(title) > MAX_TITLE_LENGTH:
        return "Title too long (max " + str(MAX_TITLE_LENGTH) + ")"
    tasks_in(board, FIRST_COLUMN).append({"title": title})
    return ""


def move_task(board, col, row, direction):
    """Move a task one column (direction -1 or +1) to the bottom of that column.

    Return (col, row, error): the cursor position that follows the task,
    and "" if it moved, or why it did not move.
    """
    tasks = tasks_in(board, col)
    if len(tasks) == 0:
        return col, row, "No task selected"
    new_col = col + direction
    if new_col < FIRST_COLUMN:
        return col, row, "Already in To Do"
    if new_col > LAST_COLUMN:
        return col, row, "Already in Done"
    tasks_in(board, new_col).append(tasks.pop(row))
    return new_col, len(tasks_in(board, new_col)) - 1, ""


def delete_task(board, col, row):
    """Remove a task. Return the row to select next: the same place, or the one above."""
    tasks = tasks_in(board, col)
    tasks.pop(row)
    return max(0, min(row, len(tasks) - 1))


def clamp_cursor(board, col, row):
    """Keep the cursor on a real column and, if the column is not empty, a real task."""
    col = max(FIRST_COLUMN, min(col, LAST_COLUMN))
    row = max(0, min(row, len(tasks_in(board, col)) - 1))
    return col, row


# ---------- 2. screen and main loop (curses) ----------

ESC = 27
CTRL_C = 3  # on Windows, Ctrl+C can arrive as a key instead of a KeyboardInterrupt
ENTER_KEYS = (10, 13, curses.KEY_ENTER)
BACKSPACE_KEYS = (8, 127, curses.KEY_BACKSPACE)
DELETE_KEYS = (curses.KEY_DC,) + BACKSPACE_KEYS  # Backspace too: Mac keyboards have no Delete key
CONFIRM_KEYS = (ord("y"), ord("Y")) + ENTER_KEYS
MOVE_LEFT_KEYS = (curses.KEY_SLEFT, ord("["))  # [ and ] for terminals that swallow Shift+arrow
MOVE_RIGHT_KEYS = (curses.KEY_SRIGHT, ord("]"))
ARROW_STEPS = {  # key: (column step, row step)
    curses.KEY_LEFT: (-1, 0),
    curses.KEY_RIGHT: (1, 0),
    curses.KEY_UP: (0, -1),
    curses.KEY_DOWN: (0, 1),
}


def read_key(screen):
    """Read one key. Ctrl+C quits from anywhere (main loop, title prompt, delete prompt)."""
    key = screen.getch()
    if key == CTRL_C:
        raise KeyboardInterrupt
    return key


def put(screen, y, x, text, attr=0):
    """Write text cut to the window width. Curses raises an error for the very
    last cell of the window even when the text was written, so it is ignored."""
    height, width = screen.getmaxyx()
    text = text[:max(0, width - x - 1)]
    try:
        screen.addstr(y, x, text, attr)
    except curses.error:
        pass


def draw_column(screen, tasks, x, col_width, visible_rows, selected_row):
    """Draw one column's tasks. selected_row is None when this is not the active column."""
    if len(tasks) == 0:
        # Highlight "(empty)" when this column is active, so the cursor never disappears.
        attr = curses.A_REVERSE if selected_row is not None else curses.A_DIM
        put(screen, 2, x, "(empty)", attr)
    # Scroll so the selected task is always on screen.
    first = 0
    if selected_row is not None and selected_row >= visible_rows:
        first = selected_row - visible_rows + 1
    for r in range(first, min(len(tasks), first + visible_rows)):
        title = tasks[r]["title"]
        if len(title) > col_width - 4:
            title = title[:col_width - 7] + "..."
        y = 2 + r - first
        if r == selected_row:
            put(screen, y, x, "> " + title, curses.A_REVERSE)
        else:
            put(screen, y, x, "  " + title)


def draw(screen, board, col, row, message):
    screen.clear()
    height, width = screen.getmaxyx()
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        put(screen, 0, 0, "Terminal too small (need " + str(MIN_WIDTH) + "x" + str(MIN_HEIGHT) + ")")
        screen.refresh()
        return

    col_width = width // len(COLUMNS)
    visible_rows = height - 4  # 2 header lines + keys line + message line
    for i in range(len(COLUMNS)):
        x = i * col_width + 1
        tasks = tasks_in(board, i)
        put(screen, 0, x, NAMES[i] + " (" + str(len(tasks)) + ")", curses.A_BOLD)
        put(screen, 1, x, "-" * (col_width - 2))
        draw_column(screen, tasks, x, col_width, visible_rows, row if i == col else None)

    put(screen, height - 2, 1, KEYS_LINE)
    put(screen, height - 1, 1, message)
    screen.refresh()


def ask_title(screen):
    """Read a title one key at a time, so Esc can cancel. Return None if cancelled."""
    height, width = screen.getmaxyx()
    curses.curs_set(1)
    title = ""
    while True:
        put(screen, height - 1, 1, " " * (width - 2))
        put(screen, height - 1, 1, "New task: " + title)
        screen.refresh()
        key = read_key(screen)
        if key == ESC:
            title = None
            break
        if key in ENTER_KEYS:
            break
        if key in BACKSPACE_KEYS:
            title = title[:-1]
        elif 32 <= key < 127:  # printable ASCII
            title = title + chr(key)
    curses.curs_set(0)
    return title


def save(board):
    """Save the board. Return "" if it worked, else a message (the app keeps running)."""
    try:
        save_board(board, FILE)
        return ""
    except OSError as error:
        return "Could not save: " + str(error)


def unknown_key_message(key):
    if 32 <= key < 127:
        return "Unknown key: " + chr(key)
    return "Unknown key"


def handle_add(screen, board, col, row):
    title = ask_title(screen)
    if title is None:
        return col, row, "Add cancelled"
    error = add_task(board, title)
    if error:
        return col, row, error
    new_row = len(tasks_in(board, FIRST_COLUMN)) - 1
    return FIRST_COLUMN, new_row, save(board) or "Task added"


def handle_move(board, col, row, direction):
    col, row, error = move_task(board, col, row, direction)
    if error:
        return col, row, error
    return col, row, save(board) or "Task moved to " + NAMES[col]


def handle_delete(screen, board, col, row):
    tasks = tasks_in(board, col)
    if len(tasks) == 0:
        return row, "No task selected"
    draw(screen, board, col, row, 'Delete "' + tasks[row]["title"] + '"? (y/n)')
    if read_key(screen) not in CONFIRM_KEYS:
        return row, "Delete cancelled"
    row = delete_task(board, col, row)
    return row, save(board) or "Task deleted"


def run(screen, board, message):
    """Main loop: draw, read one key, call the matching function."""
    col, row = clamp_cursor(board, FIRST_COLUMN, 0)
    while True:
        draw(screen, board, col, row, message)
        key = read_key(screen)
        message = ""
        if key == ord("q"):
            return
        elif key == curses.KEY_RESIZE:
            pass  # the next draw() uses the new size
        elif key in ARROW_STEPS:
            col_step, row_step = ARROW_STEPS[key]
            col, row = clamp_cursor(board, col + col_step, row + row_step)
        elif key in MOVE_LEFT_KEYS:
            col, row, message = handle_move(board, col, row, -1)
        elif key in MOVE_RIGHT_KEYS:
            col, row, message = handle_move(board, col, row, 1)
        elif key == ord("n"):
            col, row, message = handle_add(screen, board, col, row)
        elif key in DELETE_KEYS:
            row, message = handle_delete(screen, board, col, row)
        else:
            message = unknown_key_message(key)


def main(screen):
    curses.curs_set(0)
    try:
        # Raw mode: Ctrl+C arrives as key 3 instead of a signal. On Windows the
        # signal never interrupts a waiting getch(), so Ctrl+C used to do nothing.
        curses.raw()
    except curses.error:
        pass
    board, message = load_board(FILE)
    try:
        run(screen, board, message)
    except KeyboardInterrupt:
        pass  # Ctrl+C quits like q does: the board is still saved below
    save(board)


if __name__ == "__main__":
    os.environ.setdefault("ESCDELAY", "25")  # make Esc react at once instead of after 1 second
    curses.wrapper(main)
