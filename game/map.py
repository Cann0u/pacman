"""Define maze walls and map management."""

import pygame

from render.sprites import Sprites

from .entity import Entity


class Wall(Entity):
    """Represent a wall in the maze."""

    def __init__(
        self,
        pos: tuple[int, int],
        moove: tuple[int, int],
        coord: tuple[float, float],
        sprite: pygame.surface.Surface | None,
        hitbox: tuple[int, int],
    ) -> None:
        """Initialize a wall with its position, sprite, and hitbox.

        Args:
            pos: Position of the wall on the maze grid.
            moove: Movement vector of the wall.
            coord: Graphical coordinates in pixels.
            sprite: Pygame surface for the wall sprite, or None by default.
            hitbox: Dimensions of the collision box.
        """
        super().__init__(pos, moove, coord, hitbox)
        self.sprite = sprite

    def draw(self, surface: pygame.surface.Surface) -> None:
        """Draw the wall on the given Pygame surface.

        Renders the wall sprite if defined, otherwise draws a light blue
        rectangle.

        Args:
            surface: Pygame surface to render onto.
        """
        if self.sprite:
            surface.blit(self.sprite, self.coord)
        else:
            pygame.draw.rect(surface, "lightblue", self.surface)


class Map:
    """Represent the game map and manage wall generation."""

    def __init__(self, maze: list[list[str]], sprites: Sprites):
        """Initialize the map from the grid and sprite manager.

        Also computes the origin offset used to center the maze within the
        Pygame window.

        Args:
            maze: 2D grid representing the maze layout.
            sprites: Sprite manager used for wall tiles.
        """
        self.maze = maze
        self.entity: list[Entity] = []
        w_x, w_y = pygame.display.get_window_size()
        self.start = (
            w_x / 2 - len(self.maze[0]) / 2 * 20,
            w_y / 2 - len(self.maze) / 2 * 20,
        )
        self.sprites = sprites

    def create(self) -> None:
        """Generate Wall entities for all wall cells in the grid.

        Iterates over the maze and instantiates a wall for each `#` cell,
        selecting the appropriate sprite based on neighboring walls if
        available.
        """
        s_x, s_y = self.start
        for i, line in enumerate(self.maze):
            for j, col in enumerate(line):
                if col == "#":
                    sprite = None
                    if self.sprites.tiles_available():
                        sprite = self.sprites.wall_sprite(
                            self._is_wall(i - 1, j),
                            self._is_wall(i + 1, j),
                            self._is_wall(i, j - 1),
                            self._is_wall(i, j + 1),
                            self._is_wall(i - 1, j - 1),
                            self._is_wall(i - 1, j + 1),
                            self._is_wall(i + 1, j - 1),
                            self._is_wall(i + 1, j + 1),
                        )
                    self.entity.append(
                        Wall(
                            (i, j),
                            (0, 0),
                            (j * 20 + s_x, i * 20 + s_y),
                            sprite,
                            (20, 20),
                        )
                    )

    def _is_wall(self, i: int, j: int) -> bool:
        """Return whether the cell at the given coordinates contains a wall.

        Args:
            i: Row index in the grid.
            j: Column index in the grid.

        Returns:
            True if the indices are within grid bounds and the cell is a wall
            (`#`), False otherwise.
        """
        return (
            0 <= i < len(self.maze)
            and 0 <= j < len(self.maze[i])
            and self.maze[i][j] == "#"
        )
