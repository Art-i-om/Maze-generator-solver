This README file was generated using AI.

# Maze Generator & Solver

An interactive desktop app that generates random mazes, animates their creation, and shows the solution on demand. Mazes can be exported to a two-page PDF (unsolved and solved). Built with Python, [pygame-ce](https://pyga.me/) and [pygame-gui](https://pygame-gui.readthedocs.io/).

| Generated maze | With solution |
| :---: | :---: |
| ![Unsolved maze](docs/maze_unsolved.jpg) | ![Solved maze](docs/maze_solved.jpg) |

## Features

- Random maze generation for any grid from 2×2 to 16×16 (default 10×10)
- Animated maze reveal, cell by cell
- Random entrance and exit on opposite sides of the maze
- Shortest-path solver (breadth-first search) with a **Show / Hide Solution** toggle
- Export the maze and its solution to a PDF (page 1: maze, page 2: solved maze)
- Input validation with an in-app error window

## Requirements

- **Python 3.14 or newer.** The code refers to classes in their own annotations (for example `-> Cell` inside `Cell`) without `from __future__ import annotations`, which only works with the lazy annotation evaluation introduced in Python 3.14.
- The packages listed in [`requirements.txt`](requirements.txt): `pygame-ce`, `pygame-gui`, `pillow`
- `tkinter`, used for the "Save as" dialog. It ships with most Python installers; on some Linux distributions it is a separate package (for example `sudo apt install python3-tk`).

## Installation

```bash
git clone https://github.com/Art-i-om/Maze-generator-solver.git
cd Maze-generator-solver

# optional but recommended
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

A 10×10 maze is generated when the app starts. Use the sidebar to control it:

| Control | What it does |
| --- | --- |
| **Width / height boxes** (top of the sidebar) | Number of columns and rows for the next maze. Both must be between 2 and 16. |
| **Generate Maze** | Generates and animates a new maze using the sizes above. |
| **Show Solution / Hide Solution** | Draws or hides the shortest path from entrance to exit as a red line. Red arrows mark the entrance and exit. |
| **Save Image As PDF** | Opens a file dialog and exports the maze (page 1) and the solved maze (page 2) as a PDF. |
| `Esc` or closing the window | Quits the app. |

The solution and export buttons are disabled while a maze is still being generated.

## How It Works

### Representing the maze

The maze is a grid (`maze[y][x]`) of `Cell` objects. Instead of storing walls, every cell stores a single **direction** that points to one neighboring cell, except for one special cell, the **origin**, whose direction is `NONE`.

Following those pointers from any cell always ends at the origin, so the cells form a spanning tree. That guarantees a *perfect maze*: every cell is reachable and there is exactly one route between any two cells. A cell has an open passage towards a neighbor if either the cell points at that neighbor or the neighbor points at the cell. Every other side is drawn as a wall.

### Generating

Generation uses the **origin shift** technique:

1. Start with a trivial perfect maze: every cell points right, the last column points down, and the bottom-right cell is the origin.
2. Repeat `width × height × 100` times:
   - Pick a random in-bounds neighbor of the origin.
   - Point the origin at that neighbor.
   - Make the neighbor the new origin.

Each shift removes one passage and adds another, so the grid always remains a spanning tree while the maze is shuffled into a random one. Afterwards the entrance and exit are chosen on two opposite sides, either top and bottom or left and right, at random positions. The cells are then revealed one by one for the animation.

### Solving

The solver runs a breadth-first search from the entrance cell to the exit cell, moving only through open passages, and rebuilds the path from the recorded predecessors. In a perfect maze the path is unique, and BFS also guarantees it is the shortest one.

## Project Structure

```
Maze-generator-solver/
├── main.py                  # Entry point
├── app.py                   # App class: main loop, events, generation timer, PDF export
├── settings.py              # Window size, maze limits, cell size, colors, fire effect constants
├── requirements.txt
├── docs/                    # Screenshots used in this README
├── maze_utils/              # Maze logic (no pygame dependency)
│   ├── cell.py              # Cell: position, direction pointer, neighbor and passage helpers
│   ├── direction.py         # Direction enum: NONE, RIGHT, LEFT, UP, DOWN
│   └── maze.py              # Maze: generation (origin shift), exits, BFS solver
└── visuals/                 # Rendering and UI
    ├── maze_renderer.py     # Draws walls, solution path and exit arrows
    ├── ui.py                # Sidebar: buttons, size inputs, input validation
    ├── message_box.py       # Error pop-up window
    └── fire_vfx.py          # Decorative fire background effect
```

## Configuration

Common values live in [`settings.py`](settings.py):

| Setting | Default | Meaning |
| --- | --- | --- |
| `INIT_MAZE_BOUND_X`, `INIT_MAZE_BOUND_Y` | `10` | Maze size at startup |
| `MIN_MAZE_BOUND`, `MAX_MAZE_BOUND` | `2`, `16` | Allowed size per side |
| `RES` | `1200 × 800` | Window size |
| `CELL_SIZE` | `40` | Cell size in pixels |
| `MAX_FPS` | `120` | Frame rate cap |

The `maze_utils` package does not depend on pygame, so it can be used on its own:

```python
from maze_utils.maze import Maze

maze = Maze()
for _ in maze.generate_maze(12, 8):   # consume the generator to reveal all cells
    pass

print(maze.path)                      # list of (x, y) cells from entrance to exit
```

## Easter Eggs

There are two hidden tricks. Type the number into the width or height box and press **Generate Maze**:

| Value | Effect |
| --- | --- |
| `42` | Toggles the solution path instead of generating a new maze. |
| `666` | Toggles a fire effect in the background. |

Both are ignored while a maze is still being generated.

## Credits

The fire background effect follows the approach from [this video](https://www.youtube.com/watch?v=6hE5sEh0pwI).
