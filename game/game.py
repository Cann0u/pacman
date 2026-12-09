"""Core game loop, level generation, and end-screen score handling."""

import random
from pathlib import Path
from typing import Any
from dataclasses import asdict

import json
import mazegen
import pygame

from render.menu import Button, Menu
from render.sprites import Sprites
from render.parser import Player

from .algo import Algo
from .entity import Entity
from .ghosts import Ghost
from .map import Map
from .pacgum import PacGum, SuperPacGum
from .pacman import Pacman


class GameError(Exception):
    """Exception raised when a fatal error occurs during game setup."""

    ...


class Game:
    """Manage active gameplay, levels, entities, timers, and pause state."""

    def __init__(
        self,
        player: int,
        activate: bool,
        surface: pygame.surface.Surface,
        font: pygame.font.Font,
        info: Any,
        sprites: Sprites,
    ) -> None:
        """Initialize a new game session and generate the first level.

        Args:
            player: Number of players (1 or 2).
            activate: Whether the game state is initially active.
            surface: Target pygame surface for rendering.
            font: Pygame font used for HUD and pause menu text.
            info: Parsed configuration object.
            sprites: Shared sprite manager instance.
        """
        self.wait = True
        self.player = player
        self.state = activate
        self.button: list[Button] = []
        self.focus = 0
        self.pause = False
        self.pause_start = 0
        self.font = font
        self.surface = surface
        self.entity: list[Entity] = []
        self.info = info
        self.sprites = sprites
        self.level = 0
        try:
            self.generate_level(seed=self.info.seed)
        except ValueError as e:
            print(e)
        self.time = self.info.level_max_time
        self.start_time = pygame.time.get_ticks()
        self.end: str | None = None
        self.menu = Menu(False, self.surface, self.font, None)
        self.menu.add_button(Button("Resume", 50, 50, self.resume))
        self.menu.add_button(Button("Exit", 60, 50, self.quit))

    def quit(self) -> None:
        """Flag the game to exit back to the main menu."""
        self.end = "quit"

    def resume(self) -> None:
        """Unpause the game and shift active timers by the pause duration."""
        self.pause = False
        paused_for = pygame.time.get_ticks() - self.pause_start
        self.start_time += paused_for
        for ent in self.entity:
            if isinstance(ent, Pacman):
                if ent.frightened_start is not None:
                    ent.frightened_start += paused_for
                if ent.death_start is not None:
                    ent.death_start += paused_for

    def add_entity(self, entity: Entity | list[Entity]) -> None:
        """Add a single entity or a list of entities to the scene.

        Args:
            entity: Entity instance or list of entities to register.
        """
        if isinstance(entity, list):
            self.entity += entity
        else:
            self.entity.append(entity)

    def event(self, event: pygame.event.Event) -> None:
        """Handle input events for pause menu, level skip, and entities.

        Args:
            event: Pygame event to process.
        """
        if self.pause:
            self.menu.event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_n:
                self.next_level()
                return
            if self.wait:
                self.wait = False
            if event.key == pygame.K_ESCAPE:
                self.pause = True
                self.pause_start = pygame.time.get_ticks()
        for i, ent in enumerate(self.entity):
            if isinstance(ent, Pacman) and ent.live > 0:
                entity = self.entity.copy()
                entity.pop(i)
                ent.event(event, entity)
            else:
                ent.event(event)

    def update_death(self) -> bool:
        """Advance any active Pac-Man death animation and reset positions.

        Returns:
            True if a death animation was active this frame, False otherwise.
        """
        pacmans = [e for e in self.entity if isinstance(e, Pacman)]
        dying = [p for p in pacmans if p.death_start is not None]
        if not dying:
            return False
        now = pygame.time.get_ticks()
        if any(
            p.death_start is not None
            and now - p.death_start < self.sprites.death_duration()
            for p in dying
        ):
            return True
        for p in dying:
            p.death_start = None
        if any(p.live > 0 for p in dying):
            self.reset_positions()
        return True

    def player_dead(self) -> int:
        """Count the number of Pac-Man players with no remaining lives.

        Returns:
            Number of dead players.
        """
        count = 0
        for ent in self.entity:
            if isinstance(ent, Pacman) and ent.live <= 0:
                count += 1
        return count

    def next_level(self) -> None:
        """Advance to the next level or mark the game as won if completed."""
        pacman = []
        while not self.entity == []:
            ent = self.entity.pop()
            if isinstance(ent, Pacman):
                pacman.append(ent)
        self.entity += pacman
        self.level += 1
        if self.level == len(self.info.level):
            self.end = "win"
            return
        try:
            self.generate_level(seed=self.info.seed, pacman=pacman)
        except ValueError as e:
            print(e)
        self.start_time = pygame.time.get_ticks()
        self.wait = True

    def loop(self) -> None:
        """Run one simulation tick for timers, collisions, AI, and movement."""
        if self.end or self.pause or self.wait or self.update_death():
            return
        if (pygame.time.get_ticks() - self.start_time) // 1000 > self.time:
            for ent in self.entity:
                if isinstance(ent, Pacman):
                    ent.live -= 1
        if self.player_dead() == self.player:
            self.end = "end"
            return
        pacgum = 0
        from .map import Wall

        for i, ent in enumerate(self.entity):
            if isinstance(ent, (PacGum, SuperPacGum)):
                pacgum += 1
                if ent.taken:
                    self.entity.pop(i)
                    continue

            entity = self.entity.copy()
            entity.pop(i)
            should_move = True

            if isinstance(ent, Pacman) and ent.live > 0:
                near_ent = []
                for chunk in entity:
                    if (
                        -60 <= chunk.coord[0] - ent.coord[0] <= 60
                        or -60 <= chunk.coord[1] - ent.coord[1] <= 60
                    ):
                        near_ent.append(chunk)
                ent.check_entity(near_ent)
                e_x, e_y = ent.coord
                s_x, s_y = self.map.start
                ent.pos = int((e_x - s_x) // 20), int((e_y - s_y) // 20)
                ent.check_next(near_ent)

                if ent.hit_ghost:
                    ent.hit_ghost = False
                    ent.live -= 1
                    ent.death_start = pygame.time.get_ticks()

                if ent.frightened_mode:
                    for e in self.entity:
                        if isinstance(e, Ghost) and not e.ate:
                            e.frightened = True
                            e.flash = False
                            e.speed = e.base_speed / 2
                    ent.frightened_mode = False
                elif (
                    not ent.frightened_mode
                    and ent.frightened_start is not None
                ):
                    elapsed = pygame.time.get_ticks() - ent.frightened_start
                    if elapsed > 4000:
                        for e in self.entity:
                            if isinstance(e, Ghost):
                                e.flash = True
                    if elapsed > 6000:
                        for e in self.entity:
                            if isinstance(e, Ghost) and e.ate is False:
                                e.frightened = False
                                e.flash = False
                                e.speed = e.base_speed

                                ent.frightened_start = None

            elif isinstance(ent, Ghost):
                e_x, e_y = ent.coord
                s_x, s_y = self.map.start
                ent.pos = int((e_x - s_x) // 20), int((e_y - s_y) // 20)

                aligned = (e_x - s_x - 2) % 20 == 0 and (
                    e_y - s_y - 2
                ) % 20 == 0

                if (ent.ate
                        and ent.pos == ent.spawn
                        and (
                            pygame.time.get_ticks() - ent.time_ate
                            ) // 1000 > 5):
                    ent.frightened = False
                    ent.ate = False
                    ent.time_ate = 0
                    ent.speed = ent.base_speed

                if aligned:
                    pacmans = [e for e in entity if isinstance(e, Pacman)]
                    if pacmans:
                        g_x, g_y = ent.pos
                        pacman_ent = min(
                            pacmans,
                            key=lambda p: (
                                (p.pos[0] - g_x) ** 2 + (p.pos[1] - g_y) ** 2
                            ),
                        )
                        p_dx, p_dy = pacman_ent.moove
                        pacman_dir = (
                            p_dx // 2 if p_dx else 0,
                            p_dy // 2 if p_dy else 0,
                        )
                        ghosts = [
                            e for e in self.entity if isinstance(e, Ghost)
                        ]
                        ent.update_target(pacman_ent.pos, pacman_dir, ghosts)

                near_ent = []
                for chunk in entity:
                    if (
                        -60 <= chunk.coord[0] - ent.coord[0] <= 60
                        or -60 <= chunk.coord[1] - ent.coord[1] <= 60
                    ):
                        near_ent.append(chunk)
                collapse = ent.check_collapse(near_ent)
                skip = False
                for touch in collapse:
                    if isinstance(touch, Wall):
                        skip = True
                if skip:
                    continue

                ent.move_accumulator += ent.speed
                while ent.move_accumulator >= 1:
                    e_x, e_y = ent.coord
                    s_x, s_y = self.map.start
                    ent.pos = int((e_x - s_x) // 20), int((e_y - s_y) // 20)

                    aligned = (e_x - s_x - 2) % 20 == 0 and (
                        e_y - s_y - 2
                    ) % 20 == 0
                    if ent.ate and aligned:
                        ent.update_target()
                    ent.move_accumulator -= 1
                    collapse = ent.check_collapse(entity)
                    skip = False
                    for touch in collapse:
                        if isinstance(touch, Wall):
                            skip = True
                    if skip:
                        continue
                    ent.moove_on()
                should_move = False

            if should_move:
                ent.moove_on()

        if pacgum == 0:
            self.next_level()

    @staticmethod
    def closest_valid(
        valid: list[tuple[int, int]], target: tuple[int, int]
    ) -> tuple[int, int]:
        """Pop and return the valid cell closest to ``target``.

        Args:
            valid: Mutable list of candidate ``(x, y)`` cells.
            target: Reference ``(x, y)`` coordinates.

        Returns:
            The selected ``(x, y)`` cell removed from ``valid``.
        """
        t_x, t_y = target
        best = min(
            valid, key=lambda pos: (pos[0] - t_x) ** 2 + (pos[1] - t_y) ** 2
        )
        valid.remove(best)
        return best

    def get_corners(self) -> list[tuple[int, int]]:
        """Return the four corner grid coordinates of the current maze."""
        height = len(self.maze.maze)
        width = len(self.maze.maze[0])
        return [
            (0, 0),
            (width - 1, 0),
            (0, height - 1),
            (width - 1, height - 1),
        ]

    def generate_level(
        self,
        pacman: list[Pacman] | None = None,
        ghosts: list[Ghost] | None = None,
        seed: int | None = None,
    ) -> None:
        """Generate the maze and populate walls, players, ghosts, and items.

        Args:
            pacman: Existing Pacman instances to carry over, or None.
            ghosts: Existing Ghost instances to reposition, or None.
            seed: Optional random seed for maze and pacgum placement.
        """
        random.seed(seed)
        try:
            self.maze = mazegen.MazeGenerator(
                mazegen.MazeConfig(
                    height=self.info.level[self.level].height,
                    width=self.info.level[self.level].width,
                    entry_coord=(0, 0),
                    exit_coord=(1, 0),
                    output_file="output.txt",
                    perfect=False,
                    seed=seed,
                )
            )
            self.maze.generate()
            self.map = Map(self.maze.maze, self.sprites)
            self.map.create()
            self.add_entity(self.map.entity)
        except (ValueError, StopIteration) as e:
            raise GameError(f"Error while loading the maze: {e}")
        if not pacman:
            for i in range(1, self.player + 1):
                self.add_entity(
                    Pacman(
                        (
                            (
                                self.info.level[self.level].width
                                if self.info.level[self.level].width % 2 == 1
                                else self.info.level[self.level].width + 1
                            ),
                            (
                                (self.info.level[self.level].height + i * 2)
                                if (self.info.level[self.level].height + i * 2)
                                % 2
                                == 1
                                else (
                                    self.info.level[self.level].height + i * 2
                                )
                                - 1
                            ),
                        ),
                        (0, 0),
                        self.map.start,
                        i,
                        self.font,
                        (16, 16),
                        self.info.lives,
                        0,
                        self.sprites,
                    )
                )
        else:
            for i, pac in enumerate(pacman):
                pac.spawn = (
                    (
                        self.info.level[self.level].width
                        if self.info.level[self.level].width % 2 == 1
                        else self.info.level[self.level].width + 1
                    ),
                    (
                        (self.info.level[self.level].height + i * 2)
                        if (self.info.level[self.level].height + i * 2) % 2
                        == 1
                        else (self.info.level[self.level].height + i * 2) - 1
                    ),
                )
                x, y = pac.spawn
                pac.pos = x, y
                c_x, c_y = self.map.start
                pac.coord = x * 20 + c_x + 2, y * 20 + c_y + 2

        valid = self.check_valid()

        if not ghosts:
            corners = self.get_corners()
            nb_ghosts = 4
            for i in range(1, nb_ghosts + 1):
                corner = corners[(i - 1) % len(corners)]
                ghost_spawn = self.closest_valid(valid, corner)
                g_x, g_y = ghost_spawn
                c_x, c_y = self.map.start
                self.add_entity(
                    Ghost(
                        ghost_spawn,
                        (g_x * 20 + c_x + 2, g_y * 20 + c_y + 2),
                        i,
                        Algo(self.map),
                        self.sprites,
                        self.info.points_per_ghost,
                        speed=0.75,
                    )
                )
                self.add_entity(
                    SuperPacGum(
                        ghost_spawn,
                        (0, 0),
                        (g_x * 20 + c_x + 4, g_y * 20 + c_y + 4),
                        self.info.points_per_super_pacgum,
                        (12, 12),
                        self.sprites,
                    )
                )
        else:
            corners = self.get_corners()
            for ghost in ghosts:
                corner = corners[(ghost.ghost - 1) % len(corners)]
                ghost_spawn = self.closest_valid(valid, corner)
                g_x, g_y = ghost_spawn
                c_x, c_y = self.map.start
                ghost.pos = ghost_spawn
                ghost.coord = g_x * 20 + c_x + 2, g_y * 20 + c_y + 2
                ghost.spawn = ghost_spawn
                ghost.algo = Algo(self.map)
                self.add_entity(ghost)

        for i in range(self.info.pacgum):
            if i > len(valid):
                raise ValueError("To many PacGum")
            idc = random.randint(0, len(valid) - 1)
            m_x, m_y = self.map.start
            v_x, v_y = valid[idc]
            self.add_entity(
                PacGum(
                    valid[idc],
                    (0, 0),
                    (v_x * 20 + m_x + 6, v_y * 20 + m_y + 6),
                    self.info.points_per_pacgum,
                    (8, 8),
                    self.sprites,
                )
            )
            valid.pop(idc)

    def check_valid(self) -> list[tuple[int, int]]:
        """Collect all corridor cells adjacent to at least one corridor cell.

        Returns:
            List of valid ``(x, y)`` grid coordinates for placing items.
        """
        valid: list[tuple[int, int]] = []
        for i, line in enumerate(self.maze.maze):
            for j, col in enumerate(line):
                if col == "*" and (
                    self.maze.maze[i - 1][j] in ["*", "p"]
                    or self.maze.maze[i + 1][j] in ["*", "p"]
                    or self.maze.maze[i][j - 1] in ["*", "p"]
                    or self.maze.maze[i][j + 1] in ["*", "p"]
                ):
                    valid.append((j, i))
        return valid

    def reset_positions(self) -> None:
        """Reset living Pac-Man players and ghosts to their spawn cells."""
        self.wait = True
        self.start_time = pygame.time.get_ticks()
        c_x, c_y = self.map.start
        for ent in self.entity:
            if isinstance(ent, Pacman) and ent.live > 0:
                x, y = ent.spawn
                ent.pos = x, y
                ent.coord = x * 20 + c_x + 2, y * 20 + c_y + 2
                ent.moove = (0, 0)
                ent.next = (0, 0)
            elif isinstance(ent, Ghost):
                x, y = ent.spawn
                ent.pos = x, y
                ent.coord = x * 20 + c_x + 2, y * 20 + c_y + 2
                ent.moove = (0, 0)
                ent.direction = None

    def draw(self) -> None:
        """Render the pause menu or all game entities, timer, and level HUD."""
        if self.pause:
            self.menu.draw()
            return
        w_x, w_y = pygame.display.get_window_size()
        now = pygame.time.get_ticks()
        hide_ghosts = any(
            isinstance(e, Pacman)
            and e.death_start is not None
            and self.sprites.death_hides_ghosts(now - e.death_start)
            for e in self.entity
        )
        for ent in self.entity:
            if hide_ghosts and isinstance(ent, Ghost):
                continue
            if (
                isinstance(ent, Pacman)
                and ent.live <= 0
                and not ent.death_start
            ):
                continue
            ent.draw(self.surface)
        if not self.wait:
            time = (
                self.time - (pygame.time.get_ticks() - self.start_time) // 1000
            )
        else:
            self.start_time = pygame.time.get_ticks()
            time = self.time
        f_x, f_y = self.font.size(str(time))
        self.surface.blit(
            self.font.render(str(time), False, "white"),
            (w_x - f_x, w_y - f_y * 4),
        )
        self.surface.blit(
            self.font.render("level: " + str(self.level + 1), False, "white"),
            (0, w_x // 2),
        )


class End:
    """Handle the victory or game-over screen and highscore persistence."""

    def __init__(self, state: Game, win: bool) -> None:
        """Initialize the end screen and load existing highscores.

        Args:
            state: Completed Game instance.
            win: True if the player won, False on game over.
        """
        self.player = Player(
            scores=sum(
                [i.score for i in state.entity if isinstance(i, Pacman)]
            )
        )
        self.win = win
        self.surface = state.surface
        self.font = state.font
        self.end = False
        self.letter = 0
        self.player_num = state.player
        self.hi_score = state.info.highscore_filename
        self.d_score = []
        try:
            path = Path(self.hi_score)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.hi_score, "r") as file:
                tmp_dict = json.load(file)
            if tmp_dict != {}:
                self.d_score = [Player(**i) for i in tmp_dict.get("hi_score")]
                self.d_score = list(
                    sorted(
                        self.d_score,
                        key=lambda item: item.scores,
                    )
                )
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            self.d_score = []

    def loop(self) -> None:
        """Update end-screen state each frame (no-op)."""
        ...

    def event(self, event: pygame.event.Event) -> None:
        """Handle player name entry and save the updated top-10 highscores.

        Args:
            event: Pygame event to process.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                if self.player_num == 1:
                    self.d_score.append(self.player)
                else:
                    self.player.name = "duo " + self.player.name
                    self.d_score.append(self.player)
                self.d_score = list(
                    sorted(
                        self.d_score,
                        key=lambda player: player.scores,
                        reverse=True,
                    )
                )
                if len(self.d_score) > 10:
                    self.d_score = self.d_score[:10]
                with open(self.hi_score, "w") as file:
                    json.dump(
                        {
                            "hi_score": [
                                asdict(player) for player in self.d_score
                            ]
                        },
                        file,
                        indent=4,
                    )
                self.end = True
            if (
                (event.key < 255
                 and len(self.player.name) < 10
                 and chr(event.key).isalnum() or event.key == pygame.K_SPACE)
            ):
                self.player.name += chr(event.key)

    def draw(self) -> None:
        """Render the victory/game-over banner,
            final score, and name prompt."""
        w_x, w_y = pygame.display.get_window_size()
        if self.win:
            f_x, f_y = self.font.size("Victory")
            self.surface.blit(
                self.font.render("Victory", False, "green"),
                (w_x / 2 - f_x / 2, w_y / 2 - f_y),
            )
        else:
            f_x, f_y = self.font.size("GAME OVER")
            self.surface.blit(
                self.font.render("GAME OVER", False, "red"),
                (w_x / 2 - f_x / 2, w_y / 2 - f_y),
            )
        f_x, f_y = self.font.size(f"{self.player.scores!s}")
        self.surface.blit(
            self.font.render(f"{self.player.scores!s}", False, "white"),
            (w_x / 2 - f_x / 2, w_y / 3 + f_y),
        )
        f_x, f_y = self.font.size("Name ")
        self.surface.blit(
            self.font.render("Name :", False, "white"),
            (w_x / 2 - f_x, w_y / 2 + f_y),
        )
        f_x, f_y = self.font.size(" ")
        self.surface.blit(
            self.font.render(self.player.name, False, "white"),
            (w_x / 2 + f_x, w_y / 2 + f_y),
        )
