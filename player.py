"""Player state and movement animation."""


class Player:
    def __init__(self, start_cell):
        self.row, self.col = start_cell
        self.x = float(self.col)
        self.y = float(self.row)
        self.is_moving = False

    @property
    def cell(self):
        return (self.row, self.col)

    def can_move(self, dr, dc, maze):
        return not maze.is_wall(self.row + dr, self.col + dc)

    def move(self, dr, dc, maze):
        if self.is_moving or not self.can_move(dr, dc, maze):
            return False
        self.row += dr
        self.col += dc
        self.is_moving = True
        return True

    def animate_step(self, speed=0.24):
        """Move the displayed coordinates toward the target cell."""
        target_x = float(self.col)
        target_y = float(self.row)
        dx = target_x - self.x
        dy = target_y - self.y

        if abs(dx) < 0.02 and abs(dy) < 0.02:
            self.x = target_x
            self.y = target_y
            self.is_moving = False
            return False

        self.x += dx * speed
        self.y += dy * speed
        return True
