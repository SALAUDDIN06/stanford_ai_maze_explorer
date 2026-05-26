"""Maze generation logic for AI Maze Explorer."""

import random
from dataclasses import dataclass


WALL = 1
PATH = 0


@dataclass(frozen=True)
class Level:
    name: str
    size: int
    coin_count: int
    base_score: int


LEVELS = {
    "Easy": Level("Easy", 8, 7, 600),
    "Medium": Level("Medium", 10, 12, 1000),
    "Hard": Level("Hard", 15, 24, 1700),
}


class Maze:
    """Creates a perfect maze, which means every open cell is reachable."""

    def __init__(self, size):
        self.size = size
        self.start = (0, 0)
        self.goal = (size - 1, size - 1)
        self.grid = []
        self.coins = set()
        self.generate()

    def generate(self):
        """Generate random walls while keeping start and goal connected.

        A simple random-wall maze is beginner-friendly to explain. To make it
        reliable, the code first opens a shuffled route from start to goal, then
        adds random walls everywhere else, and finally verifies reachability.
        """
        wall_chance = 0.28 if self.size <= 10 else 0.32

        while True:
            self.grid = [[PATH for _ in range(self.size)] for _ in range(self.size)]
            protected_route = self._make_main_route()

            for row in range(self.size):
                for col in range(self.size):
                    cell = (row, col)
                    if cell in protected_route or cell in (self.start, self.goal):
                        continue
                    if random.random() < wall_chance:
                        self.grid[row][col] = WALL

            self.grid[self.start[0]][self.start[1]] = PATH
            self.grid[self.goal[0]][self.goal[1]] = PATH
            if self.is_reachable(self.start, self.goal):
                break

    def _make_main_route(self):
        """Return a randomized route that protects a solvable path."""
        route = {self.start}
        row, col = self.start
        while (row, col) != self.goal:
            choices = []
            if row < self.goal[0]:
                choices.append((row + 1, col))
            if col < self.goal[1]:
                choices.append((row, col + 1))
            row, col = random.choice(choices)
            route.add((row, col))
        return route

    def is_reachable(self, start, goal):
        """Check reachability with a small BFS used by the generator."""
        queue = [start]
        visited = {start}
        for row, col in queue:
            if (row, col) == goal:
                return True
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = row + dr, col + dc
                if (nr, nc) not in visited and not self.is_wall(nr, nc):
                    visited.add((nr, nc))
                    queue.append((nr, nc))
        return False

    def is_wall(self, row, col):
        if row < 0 or col < 0 or row >= self.size or col >= self.size:
            return True
        return self.grid[row][col] == WALL

    def open_cells(self):
        cells = []
        for row in range(self.size):
            for col in range(self.size):
                cell = (row, col)
                if self.grid[row][col] == PATH and cell not in (self.start, self.goal):
                    cells.append(cell)
        return cells

    def place_coins(self, count):
        """Put coins on random open cells without blocking movement."""
        cells = self.open_cells()
        random.shuffle(cells)
        self.coins = set(cells[: min(count, len(cells))])
        return self.coins

    def remove_coin(self, position):
        if position in self.coins:
            self.coins.remove(position)
            return True
        return False
