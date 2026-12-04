"""Pathfinding and fleeing algorithms for Pac-Man ghosts."""

from collections import deque

from .map import Map


class Algo:
    """Compute grid walkability, BFS distances, shortest paths, and fleeing."""

    def __init__(self, map: Map) -> None:
        """Initialize the pathfinding helper with the current maze map.

        Args:
            map: Map instance containing the maze grid.
        """
        self.map: Map = map

    def is_walkable(self, x: int, y: int) -> bool:
        """Check whether a grid cell is within bounds and not a wall.

        Args:
            x: Column index in the maze grid.
            y: Row index in the maze grid.

        Returns:
            True if the cell can be traversed, False otherwise.
        """
        maze = self.map.maze
        if y < 0 or y >= len(maze) or x < 0 or x >= len(maze[0]):
            return False
        return maze[y][x] != "#"

    def distance_map(
        self, start: tuple[int, int]
    ) -> dict[tuple[int, int], int]:
        """Compute shortest step distances from ``start`` to reachable cells.

        Args:
            start: Starting grid coordinates ``(x, y)``.

        Returns:
            Mapping of each reachable ``(x, y)`` cell to its BFS distance.
        """
        dist = {start: 0}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in dist and self.is_walkable(*n):
                    dist[n] = dist[(x, y)] + 1
                    queue.append(n)
        return dist

    def next_move(
        self, ghost_pos: tuple[int, int], target_pos: tuple[int, int]
    ) -> str | None:
        """Determine the next cardinal direction toward ``target_pos``.

        Args:
            ghost_pos: Current grid coordinates of the ghost.
            target_pos: Desired target grid coordinates.

        Returns:
            One of ``"right"``, ``"left"``, ``"down"``, ``"up"``, or None if
            no move is needed or possible.
        """
        path = self._shortest_path(ghost_pos, target_pos)
        if not path or len(path) < 2:
            return None

        n_x, n_y = path[1]
        g_x, g_y = ghost_pos
        dx, dy = n_x - g_x, n_y - g_y

        if dx == 1:
            return "right"
        if dx == -1:
            return "left"
        if dy == 1:
            return "down"
        if dy == -1:
            return "up"
        return None

    def flee_target(
        self, ghost_pos: tuple[int, int], pacman_pos: tuple[int, int]
    ) -> tuple[int, int]:
        """Select a safe cell to flee toward when frightened.

        Args:
            ghost_pos: Current grid coordinates of the ghost.
            pacman_pos: Current grid coordinates of Pac-Man.

        Returns:
            Grid coordinates ``(x, y)`` of the chosen flee target.
        """
        from_pac = self.distance_map(pacman_pos)
        from_ghost = self.distance_map(ghost_pos)

        best, best_key = None, None
        for cell, gd in from_ghost.items():
            pd = from_pac.get(cell)
            if pd is None or gd >= pd:
                continue
            key = (pd, -gd)
            if best_key is None or key > best_key:
                best, best_key = cell, key
        if best is not None:
            return best
        x, y = ghost_pos
        neighbors = [
            n
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
            if self.is_walkable(*n)
        ]
        return max(
            neighbors, key=lambda n: from_pac.get(n, 0), default=ghost_pos
        )

    def _shortest_path(
        self, start: tuple[int, int], goal: tuple[int, int]
    ) -> list[tuple[int, int]]:
        """Find the shortest BFS path to ``goal`` or the closest reachable cell.

        Args:
            start: Starting grid coordinates ``(x, y)``.
            goal: Target grid coordinates ``(x, y)``.

        Returns:
            List of grid coordinates from ``start`` to ``goal`` (or to the
            closest reachable cell by squared Euclidean distance).
        """
        if start == goal:
            return [start]

        visited = {start}
        queue = deque([[start]])
        best_path, best_dist = [start], self._dist(start, goal)

        while queue:
            path = queue.popleft()
            x, y = path[-1]
            for n_x, n_y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (n_x, n_y) in visited or not self.is_walkable(n_x, n_y):
                    continue
                new_path = path + [(n_x, n_y)]
                if (n_x, n_y) == goal:
                    return new_path
                d = self._dist((n_x, n_y), goal)
                if d < best_dist:
                    best_dist = d
                    best_path = new_path
                visited.add((n_x, n_y))
                queue.append(new_path)

        return best_path

    @staticmethod
    def _dist(a: tuple[int, int], b: tuple[int, int]) -> int:
        """Return the squared Euclidean distance between two grid cells.

        Args:
            a: First cell coordinates ``(x, y)``.
            b: Second cell coordinates ``(x, y)``.

        Returns:
            Squared Euclidean distance between ``a`` and ``b``.
        """
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
