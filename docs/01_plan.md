# Project Plan: Kanban Board in the Terminal

## App
A CLI app that manages tasks across three columns: To Do, Doing and Done.
The user moves around the board with the arrow keys and other keys people
already know from apps like Trello, instead of reading plain text lists.

## Problem and Users
Developers often keep tasks in a plain text file or a numbered list that shows everything in one long list. It is hard to see at a glance what is waiting, in progress or finished, and moving a task means typing its number or editing the file by hand.

The app is for developers who are comfortable working in the terminal.

## SDLC Method
Waterfall. The app is small and the features are clear from the start.

## Members and Tasks
| Member | Tasks |
|--------|-------|
| Tubagus Muhamad Afif | Plans,use case diagram, board logic code, saving & loading code, tests B's features |
| Fayyadh Ahmad Zuri | Requirement, design, drawing board code, navigation code, tests A's features |

## Schedule
| Day | Date | Step | Output |
|-----|------|------|--------|
| 1 | 8 December 2026 | Plan | `01_plan.md`, folder structure |
| 2 | 9 December 2026 | Requirements, use case | `02_requirements.md`, `03_use_case/` |
| 3 | 10 December 2026 | Design | `04_design.md` |
| 4 | 11 December 2026 | Code, part 1: setup, board logic, saving and loading, drawing the board, navigation | `src/kanban.py`, `tests/test_board.py` |
| 5 | 12 December 2026 | Code, part 2: add, move, delete, Ctrl+C and save errors | `src/kanban.py`, `README.md` |
| 6 | 12 December 2026 | Test and fix | `05_testing.md` |
| 7 | 13 December 2026 | Final test run, slides, submit | `slides.pdf` |
