*This project has been created as part of the 42 curriculum by flmorra, rdedack.*

# Pac-Man — Ghosts! More ghosts!

## Description

A complete, playable recreation of the arcade classic **Pac-Man**, written in
Python 3.10+ with `pygame` and an object-oriented, modular architecture.

**Goal of the project:** build a polished game with a main menu, a game view
and game-over / victory handling, driven by a configuration file, using a maze
generator written by another group (the *A-Maze-ing* package, `mazegen`).

**Overview of the game**

- 10 levels by default, each one on a freshly generated maze (the first level
  uses a fixed seed, the following ones are random).
- Pacgums scattered in the corridors, 4 super-pacgums (power pellets) in the
  corners, 4 ghosts starting in the 4 corners, the player starting in the
  middle of the maze.
- Four ghosts with distinct behaviours (Blinky, Pinky, Inky, Clyde), a
  frightened mode when a super-pacgum is eaten, and a score multiplier when
  several ghosts are eaten in a row.
- Per-level timer, lives, pause menu, persistent top-10 highscores.
- Cheat mode for peer review.
- 1-player or 2-player (local) mode.

## Instructions

### Requirements

- Python 3.10 or later
- [`uv`](https://docs.astral.sh/uv/) (used by the Makefile)
- A display (the game opens a window at your screen resolution)

The assigned maze generator is shipped as a wheel at the root of the repository
(`mazegen-0.1.0-py3-none-any.whl`) and is declared as a local source in
`pyproject.toml`. It is used **as-is**, without modification.

### Installation

```bash
make install        # uv sync: creates .venv and installs pygame, pydantic, mazegen
```

### Running

```bash
make run                          # runs with ./config.json
make run CONFIG=my_config.json    # runs with another config file
# or directly:
uv run pac-man.py config.json
```

The program takes **exactly one argument**: the configuration file.

### Other Makefile rules

| Rule | Description |
|------|-------------|
| `make install` | Install the dependencies (`uv sync`). |
| `make run` | Launch the game (`CONFIG=config.json` by default). |
| `make debug` | Launch the game under `pdb`. |
| `make clean` | Remove caches (`__pycache__`, `.mypy_cache`, uv cache). |
| `make lint` | `flake8` + `mypy` with the flags required by the subject. |
| `make lint-strict` | `flake8` + `mypy --strict`. |

### Controls

| Action | Player 1 | Player 2 |
|--------|----------|----------|
| Move | `W` `A` `S` `D` | Arrow keys |
| Navigate menus | `Up` / `Down` | `Up` / `Down` |
| Validate a menu entry | `Space` | `Space` |
| Pause / open the pause menu | `Esc` | `Esc` |
| Validate your name (end screen) | `Enter` | `Enter` |

**Cheat mode** (for evaluation):

| Key | Effect |
|-----|--------|
| `C` | Toggle invincibility (ghosts no longer take lives). |
| `P` | Add one extra life. |

### Rules

- Eat every pacgum to complete a level; complete every level to win.
- Touching a (non-frightened) ghost costs one life; you respawn in the middle
  of the maze. No lives left = game over.
- Eating a super-pacgum makes the ghosts edible for about 6 seconds (they
  start flashing after about 4 seconds). Eaten ghosts return to their corner
  and respawn there.
- Score and lives are kept from one level to the next.
- If the level timer reaches zero, the player loses and the game ends.

## Configuration

The configuration file is a JSON file given on the command line.
All keys are optional **except `level`** (see below). Unknown keys are ignored.

```json
{
    "highscore_filename": "score/score.json",
    "level": [
        { "width": 12, "height": 12 },
        { "width": 20, "height": 20 }
    ],
    "lives": 3,
    "pacgum": 42,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90
}
```

| Key | Type | Default | Accepted range | Description |
|-----|------|---------|----------------|-------------|
| `highscore_filename` | string | `score/score.json` | any path | File where the top 10 is stored. |
| `level` | array of objects | — (required) | at least 10 entries | One entry per level. |
| `level[].width` | int | `21` | 11 – 35 | Maze width. |
| `level[].height` | int | `21` | 11 – 24 | Maze height. |
| `lives` | int | `3` | 1 – 10 | Starting lives. |
| `pacgum` | int | `42` | 1 – 100 | Number of pacgums placed per level. |
| `points_per_pacgum` | int | `10` | 1 – 1000 | Score for a pacgum (X). |
| `points_per_super_pacgum` | int | `50` | 5 – 5000 | Score for a super-pacgum (Y). |
| `points_per_ghost` | int | `200` | 1 – 10000 | Base score for an eaten ghost (Z). |
| `seed` | int | `42` | any int | Seed of the first level's maze. |
| `level_max_time` | int (s) | `90` | 1 – 360 | Time limit per level. |

**Fault handling** (implemented with `pydantic` in `render/parser.py`):

- An invalid value for a field that has a default (wrong type, out of range)
  is replaced by that field's default.
- If the file is missing, is not valid JSON, or the `level` list is missing or
  too short, the whole configuration falls back to its defaults (10 levels of
  20×20) and the error is printed. The game keeps running; there is no
  traceback.
- The shipped `config.json` sets `level_max_time` to 300 for easier testing.

## Highscore

- **Storage:** a JSON file whose path is `highscore_filename`
  (default `score/score.json`), with the shape
  `{"hi_score": {"<name>": <score>, ...}}`. The parent directory is created
  if needed.
- **Content:** the 10 best scores, each with a player name (max 10 characters)
  and a non-negative integer score.
- **Flow:** at the end of a game (win *or* lose) the final score is shown and
  the player types a name and presses `Enter`. The score is inserted if the
  list has fewer than 10 entries or if it beats the lowest one, the list is
  sorted in descending order, truncated to 10 entries and written to disk.
  The game then returns to the main menu.
- **Display:** the `HIGHSCORE` entry of the main menu reads the file and lists
  the entries.
- **Robustness:** a missing, unreadable or malformed file is treated as an
  empty list instead of crashing.
- **Two-player games:** entries are prefixed with `duo `.
- **Why a JSON dictionary:** it is human-readable, trivial to load and save
  with the standard library, easy to inspect and to edit during a review, and
  needs no extra dependency.

## Maze Generation

Mazes are generated by the assigned *A-Maze-ing* package (`mazegen`, wheel at
the repository root), used without modification. `Game.generate_level` adapts
to its interface:

```python
mazegen.MazeGenerator(
    mazegen.MazeConfig(
        height=..., width=...,          # from the level entry of the config
        entry_coord=(0, 0),
        exit_coord=(1, 0),
        output_file="output.txt",
        perfect=False,                  # loops allowed: Pac-Man-style corridors
        seed=seed,                      # config "seed" for level 1, None afterwards
    )
).generate()
```

- `perfect=False` produces a maze with loops, which is what Pac-Man needs.
- Level 1 is generated with the configured `seed` (42 by default), so it is
  reproducible; every following level passes `seed=None` and is random.
- The generator exposes the maze as a grid of characters: `#` is a wall and
  `*` is a corridor. `game/map.py` turns each `#` into a wall entity (with the
  right tile depending on its neighbours) and `game/algo.py` treats every
  non-`#` cell as walkable.
- The cells where items can be placed are the corridor cells that have at
  least one corridor neighbour (`Game.check_valid`).
- The generator writes `output.txt` in the working directory (a side effect of
  the package).

## Implementation

- **Rendering and main loop** (`render/render.py`): initialises pygame in a
  window at the screen resolution, loads the config, and runs the loop
  *events → loop → draw* at 60 FPS. A single `state` attribute holds the
  current screen (`Menu`, `Game` or `End`), and transitions are driven by
  the `end` attribute of the current state.
- **Menus** (`render/menu.py`): small `Menu`, `Button`, `Text` and `Image`
  classes, navigated with the arrow keys and `Space`. The main menu offers
  1 PLAYER, 2 PLAYERS, INFO (controls and rules), HIGHSCORE and EXIT; the
  pause menu offers Resume and Exit.
- **Sprites** (`render/sprites.py`): slices the sprite sheet and tileset
  (`sprite/`) for Pac-Man, ghosts, walls, pacgums and the death animation.
  If an image is missing, the game falls back to coloured rectangles.
- **Entities** (`game/entity.py`): base class with a position, a pixel
  coordinate, a hitbox and AABB collision detection (`check_collapse`).
  Cells are 20×20 pixels.
- **Pac-Man** (`game/pacman.py`): reads the keys, buffers the next direction
  (`next`) so turns happen as soon as the corridor allows it, handles pacgum /
  super-pacgum / ghost collisions, lives, score and the cheat flag.
- **Ghosts** (`game/ghosts.py`, `game/algo.py`): ghosts re-plan when aligned on
  a cell, using a BFS-based shortest path. Targets depend on the ghost:
  - *Blinky* chases Pac-Man directly;
  - *Pinky* aims four cells ahead of Pac-Man (and chases directly when close);
  - *Inky* uses a point ahead of Pac-Man mirrored around Blinky;
  - *Clyde* chases from afar and retreats to a corner when close.
  When frightened, a ghost flees towards the reachable cell farthest from
  Pac-Man; when eaten, it goes back to its spawn at triple speed, then
  becomes normal again. Eating several ghosts during the same power-up
  multiplies the points (×1, ×2, ×3, …).
- **Game** (`game/game.py`): builds each level (maze, walls, items, ghosts,
  player), runs the update loop, the level timer, death animation and
  respawn, pause handling (the timer is shifted by the pause duration), level
  progression and win / lose detection. `End` handles the final screen and
  the highscore writing.
- **Typing and quality:** the code base is typed and checked with
  `flake8` and `mypy` (`make lint`).

## General Software Architecture

```
pac-man.py                 entry point: checks the argument, starts Render
│
├── render/                presentation layer
│   ├── render.py          Render: window, main loop, state switching
│   ├── menu.py            Menu, Button, Text, Image
│   ├── parser.py          Parser, Info, Level: config loading and validation
│   └── sprites.py         Sprites: sprite sheet / tileset slicing, animations
│
└── game/                  game logic
    ├── game.py            Game (levels, loop, timer, progression), End (score entry)
    ├── entity.py          Entity: base class (position, hitbox, collisions)
    ├── map.py             Map, Wall: walls built from the maze grid
    ├── pacman.py          Pacman(Entity)
    ├── ghosts.py          Ghost(Entity): per-ghost targeting, frightened / eaten
    ├── pacgum.py          PacGum(Entity), SuperPacGum(Entity)
    └── algo.py            Algo: walkability, BFS distances, shortest path, fleeing
```

Relationships:

- `Render` owns the `Parser` (configuration), the `Sprites` and the current
  state (`Menu`, `Game` or `End`).
- `Game` owns a list of `Entity` objects (`Wall`, `PacGum`, `SuperPacGum`,
  `Pacman`, `Ghost`), a `Map`, and builds each level through `mazegen`.
- Each `Ghost` holds an `Algo` bound to the current `Map`.
- `Entity` is the common base class of everything that is drawn and collides.

Assets: `sprite/` (images), `font/` (arcade fonts), `score/` (default highscore
file).

## Project Management

The project management documents (timeline, task tracking, risk analysis, team
organisation, acceptance test plan, blocking points) are in the dedicated
directory: [`project_management/`](./project_management/).

## Resources

**References**

- [pygame documentation](https://www.pygame.org/docs/)
- [pydantic documentation](https://docs.pydantic.dev/)
- [uv documentation](https://docs.astral.sh/uv/)
- [The Pac-Man Dossier](https://pacman.holenet.info/) — ghost behaviour and
  game rules of the original arcade game
- [PEP 257 — Docstring conventions](https://peps.python.org/pep-0257/),
  [flake8](https://flake8.pycqa.org/), [mypy](https://mypy.readthedocs.io/)

**Use of AI**

AI was used to help write this README (structure and wording, based on the
project's source code, then reviewed by the authors).
AI in the project.*