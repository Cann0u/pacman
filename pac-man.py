"""Entry point for launching the Pac-Man game."""

import sys

from render import Render
from render.parser import PathCreator


def main() -> None:
    """Parse command-line arguments and start the game renderer."""
    print("Hello from pacman!")
    argv = sys.argv[1:]
    if len(argv) == 1:
        config = argv[0]
    else:
        config = PathCreator.create_path("config.json")
    render = Render(config)
    render.on_exec()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(1)
