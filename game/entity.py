"""Base Entity class for drawable and collidable game objects."""

from __future__ import annotations
from typing import List
import pygame


class Entity:
    """Represent a base game entity with position, hitbox, and movement."""

    def __init__(
        self,
        pos: tuple[int, int],
        moove: tuple[int, int],
        coord: tuple[float, float],
        hitbox: tuple[int, int] = (0, 0),
        speed: float = 0,
    ) -> None:
        """Initialize an entity with grid position, velocity, and hitbox.

        Args:
            pos: Grid coordinates ``(x, y)`` in the maze.
            moove: Movement delta ``(dx, dy)`` applied per step.
            coord: Pixel coordinates ``(x, y)`` on screen.
            hitbox: Hitbox dimensions ``(width, height)`` in pixels.
            speed: Movement speed multiplier.
        """
        self.pos: tuple[int, int] = pos
        self.coord: tuple[float, float] = coord
        self.moove: tuple[int, int] = moove
        self.hitbox: tuple[int, int] = hitbox
        self.speed: float = speed
        self.accu_move = 0
        self.surface = pygame.Rect(self.coord, self.hitbox)

    def check_collapse(self, entity: list[Entity]) -> List[Entity]:
        """Return all entities colliding with this entity's next position.

        Args:
            entity: List of other entities to test for AABB collision.

        Returns:
            List of entities overlapping this entity after applying ``moove``.
        """
        x, y = self.coord
        m_x, m_y = self.moove
        h_x, h_y = self.hitbox
        x, y = x + h_x / 2 + m_x, y + h_y / 2 + m_y
        touch = []
        for ent in entity:
            e_x, e_y = ent.coord
            he_x, he_y = ent.hitbox
            e_x, e_y = e_x + he_x / 2, e_y + he_y / 2
            if x <= e_x:
                if y <= e_y and (
                    x + h_x / 2 >= e_x - he_x / 2
                    and y + h_y / 2 >= e_y - he_y / 2
                ):
                    touch.append(ent)
                if y >= e_y and (
                    x + h_x / 2 >= e_x - he_x / 2
                    and y - h_y / 2 <= e_y + he_y / 2
                ):
                    touch.append(ent)
            if x >= e_x:
                if y <= e_y and (
                    x - h_x / 2 <= e_x + he_x / 2
                    and y + h_y / 2 >= e_y - he_y / 2
                ):
                    touch.append(ent)
                if y >= e_y and (
                    x - h_x / 2 <= e_x + he_x / 2
                    and y - h_y / 2 <= e_y + he_y / 2
                ):
                    touch.append(ent)
        return touch

    def moove_on(self) -> None:
        """Advance pixel coordinates by ``moove`` and update the hitbox rect."""
        p_x, p_y = self.coord
        d_x, d_y = self.moove
        if p_x + d_x < 0:
            self.coord = 0, d_y + p_y
        elif p_y + d_y < 0:
            self.coord = d_x + p_x, 0
        else:
            self.coord = d_x + p_x, d_y + p_y
        self.surface.left = int(self.coord[0])
        self.surface.top = int(self.coord[1])

    def draw(self, surface: pygame.surface.Surface) -> None:
        """Draw the entity onto the given surface.

        Args:
            surface: Target pygame surface to render onto.
        """
        ...

    def event(
        self, event: pygame.event.Event, entity: list[Entity] | None = None
    ) -> None:
        """Handle a pygame event for this entity.

        Args:
            event: Pygame event to process.
            entity: Optional list of other entities in the scene.
        """
        ...
