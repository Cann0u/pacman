"""Define the Pacman player entity, input handling, collisions, and HUD."""

import pygame

from render.sprites import Sprites

from .entity import Entity
from .map import Wall


class Pacman(Entity):
    """Represent a Pac-Man player with movement, collisions, and rendering."""

    def __init__(
        self,
        pos: tuple[int, int],
        moove: tuple[int, int],
        coord: tuple[float, float],
        player: int,
        font: pygame.font.Font,
        hitbox: tuple[int, int],
        live: int,
        score: int,
        sprites: Sprites,
    ) -> None:
        """Initialize a Pac-Man player with its state, HUD font, and sprites.

        Args:
            pos: Initial position on the maze grid.
            moove: Initial movement vector.
            coord: Origin coordinates of the maze in pixels.
            player: Player number (1 or 2).
            font: Pygame font used to render lives and score.
            hitbox: Dimensions of the collision box.
            live: Initial number of lives.
            score: Initial player score.
            sprites: Sprite manager used for rendering.
        """
        super().__init__(pos, moove, coord, hitbox, speed=1)
        self.player = player
        self.score = score
        self.font = font
        x, y = self.pos
        self.spawn: tuple[int, int] = x, y
        c_x, c_y = self.coord
        self.coord = x * 20 + c_x + 2, y * 20 + c_y + 2
        self.live = live
        self.next: tuple[int, int] = (0, 0)
        self.hit_ghost = False
        self.frightened_mode = False
        self.frightened_start: int | None = None
        self.ghost_multiplier = 1
        self.cheat = False
        self.facing = "right"
        self.death_start: int | None = None
        self.dead = False
        self.surface.topleft = (int(self.coord[0]), int(self.coord[1]))
        self.sprites = sprites

    def eat_pacgum(self, map: list[list[str]]) -> None:
        """Mark the current tile as empty if it contains a pac-gum.

        Args:
            map: 2D grid representing the maze tiles.
        """
        s_x, s_y = self.pos
        if map[s_x][s_y] == "p":
            map[s_x][s_y] = "*"

    def event(
        self, event: pygame.event.Event, entity: list[Entity] | None = None
    ) -> None:
        """Process keyboard events for movement, cheat mode, and extra lives.

        Args:
            event: Pygame event to process.
            entity: Optional list of entities used to check wall collisions.
        """
        if entity is None:
            entity = []
        if event.type == pygame.KEYDOWN:
            match event.key:
                case pygame.K_c:
                    self.cheat = not self.cheat
                case pygame.K_p:
                    self.live += 1
            if self.player == 2:
                match event.key:
                    case pygame.K_RIGHT:
                        m_x, m_y = self.moove
                        prev = m_x, m_y
                        self.moove = (2, 0)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (2, 0)
                    case pygame.K_LEFT:
                        prev = m_x, m_y = self.moove
                        self.moove = (-2, 0)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (-2, 0)
                    case pygame.K_DOWN:
                        prev = m_x, m_y = self.moove
                        self.moove = (0, 2)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (0, 2)
                    case pygame.K_UP:
                        prev = m_x, m_y = self.moove
                        self.moove = (0, -2)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (0, -2)
            else:
                match event.key:
                    case pygame.K_d:
                        prev = m_x, m_y = self.moove
                        self.moove = (2, 0)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (2, 0)
                    case pygame.K_a:
                        prev = m_x, m_y = self.moove
                        self.moove = (-2, 0)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (-2, 0)
                    case pygame.K_s:
                        prev = m_x, m_y = self.moove
                        self.moove = (0, 2)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (0, 2)
                    case pygame.K_w:
                        prev = m_x, m_y = self.moove
                        self.moove = (0, -2)
                        ent = self.check_collapse(entity)
                        for i in ent:
                            if isinstance(i, Wall):
                                self.moove = prev
                        self.next = (0, -2)

    def check_next(self, entity: list[Entity]) -> None:
        """Apply the queued movement direction if the path is not blocked.

        Args:
            entity: List of nearby entities to test for collisions.
        """
        m_x, m_y = self.moove
        prev = m_x, m_y
        m_x, m_y = self.next
        next = m_x, m_y
        if m_x != 0 or m_y != 0:
            self.moove = next
            ent = self.check_collapse(entity)
            for i in ent:
                if isinstance(i, (Pacman, Wall)):
                    self.moove = prev

    def check_entity(self, entity: list[Entity]) -> None:
        """Resolve collisions with pac-gums, ghosts, walls, and other players.

        Args:
            entity: List of nearby entities to check for collisions.
        """
        ents = self.check_collapse(entity)
        from .ghosts import Ghost
        from .pacgum import PacGum, SuperPacGum

        for ent in ents:
            if isinstance(ent, PacGum):
                self.score += ent.score
                ent.taken = True
            if isinstance(ent, SuperPacGum):
                self.score += ent.score
                ent.taken = True
                self.frightened_mode = True
                self.ghost_multiplier = 1
                self.frightened_start = pygame.time.get_ticks()
            if isinstance(ent, Ghost):
                if ent.frightened and not ent.ate:
                    self.score += ent.scores * self.ghost_multiplier
                    self.ghost_multiplier += 1
                    ent.ate = True

                    ent.speed = ent.base_speed * 3
                elif not self.cheat and not ent.ate:
                    self.hit_ghost = True

            if isinstance(ent, (Pacman, Wall)):
                self.moove = 0, 0

    def draw(self, surface: pygame.surface.Surface) -> None:
        """Draw Pac-Man, its death animation if active, and the player HUD.

        Args:
            surface: Pygame surface to render onto.
        """
        if self.live <= 0 and self.death_start is None:
            return
        if self.sprites.available():
            if self.death_start is not None:
                elapsed = pygame.time.get_ticks() - self.death_start
                frame = self.sprites.pacman_death_frame(
                    elapsed, self.facing, self.player
                )
                if frame:
                    surface.blit(frame, self.coord)
            else:
                self.facing = self.sprites.direction_from_move(
                    self.moove, self.facing
                )
                moving = self.moove != (0, 0)
                frame = self.sprites.pacman_frame(
                    self.facing, moving, self.player
                )
                surface.blit(frame, self.coord)
        elif self.player == 1:
            pygame.draw.rect(surface, "yellow", self.surface)
        else:
            pygame.draw.rect(surface, "darkblue", self.surface)
        w_x = pygame.display.get_window_size()[0]
        if self.player == 1:
            width = 10
        else:
            width = 90
        w, height = self.font.size("live: " + str(self.live))
        surface.blit(
            self.font.render("live: " + str(self.live), False, "white"),
            (w_x / (100 / width) - w / 2, 0),
        )
        surface.blit(
            self.font.render(str(self.score), False, "white"),
            (w_x / (100 / width), height + height / 2),
        )
