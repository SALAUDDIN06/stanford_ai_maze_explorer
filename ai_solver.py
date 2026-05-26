"""Breadth-first search shortest path solver."""

from collections import deque


def neighbors(position, maze):
    row, col = position
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = row + dr, col + dc
        if not maze.is_wall(nr, nc):
            yield (nr, nc)


def bfs_shortest_path(maze, start, goal):
    """Return the shortest path from start to goal using BFS.

    BFS explores the maze in expanding rings. The first time it reaches the
    goal, that path is guaranteed to use the fewest moves on an unweighted grid.
    """
    queue = deque([start])
    came_from = {start: None}

    while queue:
        current = queue.popleft()
        if current == goal:
            break

        for next_cell in neighbors(current, maze):
            if next_cell not in came_from:
                came_from[next_cell] = current
                queue.append(next_cell)

    if goal not in came_from:
        return []

    path = []
    current = goal
    while current is not None:
        path.append(current)
        current = came_from[current]
    path.reverse()
    return path


def next_hint_cell(maze, start, goal):
    path = bfs_shortest_path(maze, start, goal)
    if len(path) >= 2:
        return path[1]
    return None
