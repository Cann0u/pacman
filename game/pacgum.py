"""Define PacGum and SuperPacGum entities for the Pac-Man game."""

import pygame

from render.sprites import Sprites

from .entity import Entity


class PacGum(Entity):
    """Represent a standard pac-gum collectible on the map."""

    def __init__(
        self,
        pos: tuple[int, int],
        moove: tuple[int, int],
        coord: tuple[float, float],
        score: int,
        hitbox: tuple[int, int],
        sprites: Sprites,
    ) -> None:
        """Initialize a pac-gum with its position, score, and sprites.

        Args:
            pos: Position of the pac-gum on the maze grid.
            moove: Movement vector of the pac-gum.
            coord: Graphical coordinates in pixels.
            score: Points awarded when the pac-gum is collected.
            hitbox: Dimensions of the collision box.
            sprites: Sprite manager used for rendering.
        """
        super().__init__(pos, moove, coord, hitbox)
        self.score = score
        self.taken = False
        self.sprites = sprites

    def draw(self, surface: pygame.surface.Surface) -> None:
        """Draw the pac-gum on the given Pygame surface if not yet taken.

        Renders the pac-gum sprite when tiles are available, otherwise draws a
        white rectangle.

        Args:
            surface: Pygame surface to render onto.
        """
        if not self.taken:
            if self.sprites.tiles_available():
                surface.blit(
                    self.sprites.pacgum_sprite(),
                    (self.coord[0] - 4, self.coord[1] - 4),
                )
            else:
                pygame.draw.rect(surface, "white", self.surface)

    def event(
        self, event: pygame.event.Event, entity: list[Entity] | None = None
    ) -> None:
        """Handle Pygame events associated with the pac-gum.

        Args:
            event: Pygame event to process.
            entity: Optional list of entities present in the game.
        """
        ...


class SuperPacGum(Entity):
    """Represent a super pac-gum that turns ghosts frightened."""

    def __init__(
        self,
        pos: tuple[int, int],
        moove: tuple[int, int],
        coord: tuple[float, float],
        score: int,
        hitbox: tuple[int, int],
        sprites: Sprites,
    ) -> None:
        """Initialize a super pac-gum with its position, score, and sprites.

        Args:
            pos: Position of the super pac-gum on the maze grid.
            moove: Movement vector of the super pac-gum.
            coord: Graphical coordinates in pixels.
            score: Points awarded when the super pac-gum is collected.
            hitbox: Dimensions of the collision box.
            sprites: Sprite manager used for rendering.
        """
        super().__init__(pos, moove, coord, hitbox)
        self.score = score
        self.taken = False
        self.sprites = sprites

    def draw(self, surface: pygame.surface.Surface) -> None:
        """Draw the super pac-gum on the given Pygame surface if not yet taken.

        Renders the super pac-gum sprite when tiles are available, otherwise
        draws a red rectangle.

        Args:
            surface: Pygame surface to render onto.
        """
        if not self.taken:
            if self.sprites.tiles_available():
                frame = self.sprites.super_pacgum_sprite()
                if frame:
                    surface.blit(frame, self.coord)
            else:
                pygame.draw.rect(surface, "red", self.surface)

    def event(
        self, event: pygame.event.Event, entity: list[Entity] | None = None
    ) -> None:
        """Handle Pygame events associated with the super pac-gum.

        Args:
            event: Pygame event to process.
            entity: Optional list of entities present in the game.
        """
        ...
