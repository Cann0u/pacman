"""Sprite sheet, tileset slicing, and animation helpers for Pac-Man."""

from pathlib import Path

import pygame

Color = tuple[int, int, int]
Recolor = tuple[Color, Color] | None

ASSETS = Path(__file__).resolve().parent.parent / "sprite"

CELL = 16
INNER = 14
ORIGIN = (457, 1)

PACMAN_ROW = {"right": 0, "left": 1, "up": 2, "down": 3}
PACMAN_CYCLE = (0, 1, 2, 1)
PACMAN_FRAME_MS = 60
PLAYER2_RECOLOR: tuple[Color, Color] = ((255, 255, 0), (0, 255, 255))

GHOST_FIRST_ROW = 4
GHOST_DIR_COL = {"right": 0, "left": 2, "up": 4, "down": 6}
GHOST_FRAME_MS = 150
FRIGHT_BLUE_COL = 8
FRIGHT_WHITE_COL = 10
FLASH_MS = 200
EYES_ROW = 5
EYES_DIR_COL = {"right": 8, "left": 9, "up": 10, "down": 11}

TILE_ORIGIN = (225, 0)
TILE_PITCH = 9
TILE = 8
CELL_PX = 20
PELLET_TILE = (13, 5)
SUPER_PELLET_TILE = (15, 5)
SUPER_BLINK_MS = 250

LOGICAL = 10
LINE_A = 2
LINE_B = 7
PX = CELL_PX // LOGICAL

DEATH_COLS = tuple(range(3, 14))
DEATH_FREEZE_MS = 150
DEATH_FRAME_MS = 150
DEATH_END_PAUSE_MS = 400
DEATH_TOTAL_MS = (
    DEATH_FREEZE_MS + len(DEATH_COLS) * DEATH_FRAME_MS + DEATH_END_PAUSE_MS
)


class Sprites:
    """Load, slice, cache, and animate sprites from the game asset sheets."""

    def __init__(
        self,
        sheet_path: Path = ASSETS / "spritesheet.png",
        tileset_path: Path = ASSETS / "tileset.png",
    ) -> None:
        """Load the sprite sheet and tileset and initialize the surface cache.

        Args:
            sheet_path: Path to the character sprite sheet image.
            tileset_path: Path to the maze tileset image.
        """
        self._sheet = self._load(sheet_path)
        self._tileset = self._load(tileset_path)
        self._cache: dict[tuple[object, ...], pygame.surface.Surface] = {}

    @staticmethod
    def _load(path: Path) -> pygame.surface.Surface | None:
        """Load an image from disk and set black as its transparent colorkey.

        Args:
            path: Path to the image file.

        Returns:
            Loaded pygame surface, or None if the file could not be loaded.
        """
        try:
            img = pygame.image.load(str(path)).convert()
        except (pygame.error, FileNotFoundError) as e:
            print(f"Image not found ({path}): {e}")
            return None
        img.set_colorkey((0, 0, 0))
        return img

    def available(self) -> bool:
        """Return whether the character sprite sheet was loaded."""
        return self._sheet is not None

    def tiles_available(self) -> bool:
        """Return whether the maze tileset was loaded."""
        return self._tileset is not None

    @staticmethod
    def _recolor(
        sprite: pygame.surface.Surface, old: Color, new: Color
    ) -> None:
        """Replace every pixel matching ``old`` color with ``new`` in place.

        Args:
            sprite: Target surface to recolor.
            old: RGB color to replace.
            new: Replacement RGB color.
        """
        for x in range(sprite.get_width()):
            for y in range(sprite.get_height()):
                if tuple(sprite.get_at((x, y)))[:3] == old:
                    sprite.set_at((x, y), new)

    @staticmethod
    def direction_from_move(move: tuple[int, int], default: str) -> str:
        """Convert a movement vector into a cardinal direction name.

        Args:
            move: Movement delta ``(dx, dy)``.
            default: Direction returned when ``move`` is ``(0, 0)``.

        Returns:
            One of ``"right"``, ``"left"``, ``"down"``, ``"up"``, or
            ``default``.
        """
        dx, dy = move
        if dx > 0:
            return "right"
        if dx < 0:
            return "left"
        if dy > 0:
            return "down"
        if dy < 0:
            return "up"
        return default

    def _character(
        self, col: int, row: int, size: int = CELL, recolor: Recolor = None
    ) -> pygame.surface.Surface:
        """Extract, optionally recolor and scale, and cache a character sprite.

        Args:
            col: Column index on the sprite sheet.
            row: Row index on the sprite sheet.
            size: Output square dimension in pixels.
            recolor: Optional ``(old_color, new_color)`` replacement pair.

        Returns:
            Cached pygame surface for the requested character frame.
        """
        key = ("char", col, row, size, recolor)
        if key not in self._cache:
            if self._sheet is None:
                raise RuntimeError("spritesheet not loaded")
            rect = pygame.Rect(
                ORIGIN[0] + col * CELL, ORIGIN[1] + row * CELL, INNER, INNER
            )
            sprite = pygame.surface.Surface((CELL, CELL))
            sprite.fill((0, 0, 0))
            sprite.blit(self._sheet.subsurface(rect), (1, 1))
            if recolor:
                self._recolor(sprite, *recolor)
            if size != CELL:
                sprite = pygame.transform.scale(sprite, (size, size))
            sprite.set_colorkey((0, 0, 0))
            self._cache[key] = sprite
        return self._cache[key]

    def pacman_frame(
        self, direction: str, moving: bool, player: int = 1
    ) -> pygame.surface.Surface:
        """Return the current animated sprite frame for Pac-Man.

        Args:
            direction: Facing direction (``"right"``, ``"left"``, ``"up"``,
                or ``"down"``).
            moving: Whether Pac-Man is currently moving.
            player: Player number (player 2 is recolored cyan).

        Returns:
            Pygame surface for the current Pac-Man animation frame.
        """
        if moving:
            step = (pygame.time.get_ticks() // PACMAN_FRAME_MS) % len(
                PACMAN_CYCLE
            )
            col = PACMAN_CYCLE[step]
        else:
            col = 1
        recolor = None if player == 1 else PLAYER2_RECOLOR
        return self._character(col, PACMAN_ROW[direction], recolor=recolor)

    def ghost_frame(
        self,
        ghost: int,
        direction: str,
        frightened: bool,
        flash: bool,
        ate: bool,
    ) -> pygame.surface.Surface:
        """Return the current animated sprite frame for a ghost.

        Args:
            ghost: Ghost identifier (1 to 4).
            direction: Current movement direction.
            frightened: Whether the ghost is in frightened mode.
            flash: Whether the frightened ghost should flash white.
            ate: Whether the ghost has been eaten (eyes only).

        Returns:
            Pygame surface for the current ghost animation frame.
        """
        t = pygame.time.get_ticks()
        anim = (t // GHOST_FRAME_MS) % 2
        if ate:
            return self._character(EYES_DIR_COL[direction], EYES_ROW)
        if frightened:
            white = flash and (t // FLASH_MS) % 2 == 1
            base = FRIGHT_WHITE_COL if white else FRIGHT_BLUE_COL
            return self._character(base + anim, GHOST_FIRST_ROW)
        return self._character(
            GHOST_DIR_COL[direction] + anim, GHOST_FIRST_ROW + ghost - 1
        )

    @staticmethod
    def death_duration() -> int:
        """Return the total duration of the death animation in milliseconds."""
        return DEATH_TOTAL_MS

    @staticmethod
    def death_hides_ghosts(elapsed: int) -> bool:
        """Return whether ghosts should be hidden during the death animation.

        Args:
            elapsed: Milliseconds elapsed since death started.

        Returns:
            True once the initial freeze phase has passed.
        """
        return elapsed >= DEATH_FREEZE_MS

    def _death_sprite(
        self, col: int, recolor: Recolor = None
    ) -> pygame.surface.Surface:
        """Extract, optionally recolor, and cache a Pac-Man death frame.

        Args:
            col: Column index on the sprite sheet for the death frame.
            recolor: Optional ``(old_color, new_color)`` replacement pair.

        Returns:
            Cached pygame surface for the death animation frame.
        """
        key = ("death", col, recolor)
        if key not in self._cache:
            if self._sheet is None:
                raise RuntimeError("spritesheet not loaded")
            height = 15 if col == DEATH_COLS[-1] else 14
            rect = pygame.Rect(
                ORIGIN[0] + col * CELL - 1, ORIGIN[1], CELL, height
            )
            sprite = pygame.surface.Surface((CELL, CELL))
            sprite.fill((0, 0, 0))
            sprite.blit(self._sheet.subsurface(rect), (0, 1))
            if recolor:
                self._recolor(sprite, *recolor)
            sprite.set_colorkey((0, 0, 0))
            self._cache[key] = sprite
        return self._cache[key]

    def pacman_death_frame(
        self, elapsed: int, direction: str, player: int = 1
    ) -> pygame.surface.Surface | None:
        """Return the Pac-Man death frame for the given elapsed time.

        Args:
            elapsed: Milliseconds elapsed since death started.
            direction: Facing direction used during the initial freeze.
            player: Player number (player 2 is recolored cyan).

        Returns:
            Pygame surface for the current death frame, or None during the
            final blank pause.
        """
        if elapsed < DEATH_FREEZE_MS:
            return self.pacman_frame(direction, False, player)
        index = (elapsed - DEATH_FREEZE_MS) // DEATH_FRAME_MS
        if index >= len(DEATH_COLS):
            return None
        recolor = None if player == 1 else PLAYER2_RECOLOR
        return self._death_sprite(DEATH_COLS[index], recolor)

    def tile(
        self, col: int, row: int, size: int = TILE
    ) -> pygame.surface.Surface:
        """Extract, optionally scale, and cache a tile from the tileset.

        Args:
            col: Tile column index.
            row: Tile row index.
            size: Output square dimension in pixels.

        Returns:
            Cached pygame surface for the requested tile.
        """
        key = ("tile", col, row, size)
        if key not in self._cache:
            if self._tileset is None:
                raise RuntimeError("tileset not loaded")
            rect = pygame.Rect(
                TILE_ORIGIN[0] + col * TILE_PITCH,
                TILE_ORIGIN[1] + row * TILE_PITCH,
                TILE,
                TILE,
            )
            t = self._tileset.subsurface(rect).copy()
            if size != TILE:
                t = pygame.transform.scale(t, (size, size))
            t.set_colorkey((0, 0, 0))
            self._cache[key] = t
        return self._cache[key]

    def pacgum_sprite(self) -> pygame.surface.Surface:
        """Return the scaled sprite for a standard pacgum pellet."""
        return self.tile(*PELLET_TILE, size=16)

    def super_pacgum_sprite(self) -> pygame.surface.Surface | None:
        """Return the blinking sprite for a super-pacgum, or None when off."""
        if (pygame.time.get_ticks() // SUPER_BLINK_MS) % 2:
            return None
        return self.tile(*SUPER_PELLET_TILE, size=12)

    @staticmethod
    def _wall_pixels(
        up: bool,
        down: bool,
        left: bool,
        right: bool,
        ul: bool,
        ur: bool,
        dl: bool,
        dr: bool,
    ) -> set[tuple[int, int]]:
        """Compute logical pixel coordinates for a wall cell's outline.

        Args:
            up: Whether the cell above is a wall.
            down: Whether the cell below is a wall.
            left: Whether the cell to the left is a wall.
            right: Whether the cell to the right is a wall.
            ul: Whether the upper-left diagonal cell is a wall.
            ur: Whether the upper-right diagonal cell is a wall.
            dl: Whether the lower-left diagonal cell is a wall.
            dr: Whether the lower-right diagonal cell is a wall.

        Returns:
            Set of ``(x, y)`` logical coordinates to fill.
        """
        px: set[tuple[int, int]] = set()
        a, b, end = LINE_A, LINE_B, LOGICAL - 1

        x0 = 0 if left else 4
        x1 = end if right else 5
        y0 = 0 if up else 4
        y1 = end if down else 5
        if not up:
            px.update((x, a) for x in range(x0, x1 + 1))
        if not down:
            px.update((x, b) for x in range(x0, x1 + 1))
        if not left:
            px.update((a, y) for y in range(y0, y1 + 1))
        if not right:
            px.update((b, y) for y in range(y0, y1 + 1))

        if not up and not left:
            px.add((3, 3))
        if not up and not right:
            px.add((6, 3))
        if not down and not left:
            px.add((3, 6))
        if not down and not right:
            px.add((6, 6))

        if up and left and not ul:
            px.update({(2, 0), (2, 1), (1, 2), (0, 2)})
        if up and right and not ur:
            px.update({(7, 0), (7, 1), (8, 2), (9, 2)})
        if down and left and not dl:
            px.update({(2, 9), (2, 8), (1, 7), (0, 7)})
        if down and right and not dr:
            px.update({(7, 9), (7, 8), (8, 7), (9, 7)})
        return px

    def wall_sprite(
        self,
        up: bool,
        down: bool,
        left: bool,
        right: bool,
        up_left: bool,
        up_right: bool,
        down_left: bool,
        down_right: bool,
    ) -> pygame.surface.Surface:
        """Build and cache a procedural wall sprite based on neighbor flags.

        Args:
            up: Whether the cell above is a wall.
            down: Whether the cell below is a wall.
            left: Whether the cell to the left is a wall.
            right: Whether the cell to the right is a wall.
            up_left: Whether the upper-left diagonal cell is a wall.
            up_right: Whether the upper-right diagonal cell is a wall.
            down_left: Whether the lower-left diagonal cell is a wall.
            down_right: Whether the lower-right diagonal cell is a wall.

        Returns:
            Cached pygame surface representing the connected wall cell.
        """
        flags = (
            up,
            down,
            left,
            right,
            up_left,
            up_right,
            down_left,
            down_right,
        )
        key = ("wall", *flags)
        if key not in self._cache:
            c = self.tile(4, 4).get_at((0, 3))
            color: Color = (c[0], c[1], c[2])
            surf = pygame.surface.Surface((CELL_PX, CELL_PX))
            surf.fill((0, 0, 0))
            for x, y in self._wall_pixels(*flags):
                surf.fill(color, (x * PX, y * PX, PX, PX))
            surf.set_colorkey((0, 0, 0))
            self._cache[key] = surf
        return self._cache[key]
