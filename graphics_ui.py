"""Graphics-library interface for AI Maze Explorer."""

import json
import math
import os
import random
import time

from ai_solver import bfs_shortest_path, next_hint_cell
from graphics import Canvas
from maze import LEVELS, Maze, WALL
from player import Player


try:
    import winsound
except ImportError:
    winsound = None


WIDTH = 980
HEIGHT = 720
SAVE_FILE = os.path.join(os.path.dirname(__file__), "high_score.json")
ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets")


THEMES = {
    "dark": {
        "bg": "#101828",
        "panel": "#172033",
        "text": "#F8FAFC",
        "muted": "#AAB4C6",
        "wall": "#263B61",
        "path": "#EAF1F8",
        "grid": "#C7D2E4",
        "player": "#2563EB",
        "goal": "#16A34A",
        "coin": "#F59E0B",
        "hint": "#E11D48",
        "button": "#2563EB",
    },
    "light": {
        "bg": "#EEF4F8",
        "panel": "#FFFFFF",
        "text": "#111827",
        "muted": "#526173",
        "wall": "#23395D",
        "path": "#FFFFFF",
        "grid": "#D7DFEA",
        "player": "#1D4ED8",
        "goal": "#15803D",
        "coin": "#D97706",
        "hint": "#BE123C",
        "button": "#0F766E",
    },
}


class Button:
    def __init__(self, x1, y1, x2, y2, text, action):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.text = text
        self.action = action

    def contains(self, x, y):
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2


class SoundManager:
    def __init__(self):
        self.enabled = True
        self.music_enabled = False

    def play(self, filename, frequency=650, duration=45):
        if not self.enabled or winsound is None:
            return
        path = os.path.join(ASSET_DIR, filename)
        try:
            if os.path.exists(path) and os.path.getsize(path) > 16:
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                winsound.Beep(frequency, duration)
        except RuntimeError:
            pass

    def move(self):
        self.play("move.wav", 540, 35)

    def win(self):
        self.play("win.wav", 820, 180)

    def toggle_music(self):
        if winsound is None:
            return
        self.music_enabled = not self.music_enabled
        if not self.music_enabled:
            winsound.PlaySound(None, winsound.SND_PURGE)
            return
        path = os.path.join(ASSET_DIR, "background.wav")
        if os.path.exists(path) and os.path.getsize(path) > 16:
            winsound.PlaySound(
                path,
                winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP,
            )


class GraphicsMazeExplorer:
    def __init__(self):
        self.canvas = Canvas(WIDTH, HEIGHT, "AI Maze Explorer")
        self.theme_name = "dark"
        self.theme = THEMES[self.theme_name]
        self.sound = SoundManager()
        self.high_score = self.load_high_score()
        self.screen = "menu"
        self.buttons = []
        self.level = LEVELS["Medium"]
        self.maze = None
        self.player = None
        self.start_time = 0
        self.elapsed = 0
        self.moves = 0
        self.score = 0
        self.hint_cell = None
        self.coin_bursts = []
        self.last_move_time = 0

    def run(self):
        self.loop()
        self.canvas.mainloop()

    def loop(self):
        self.theme = THEMES[self.theme_name]
        self.handle_click()
        if self.screen == "game":
            self.handle_keyboard()
            self.player.animate_step()
            self.elapsed = time.time() - self.start_time
        self.draw()
        self.canvas.after(16, self.loop)

    def load_high_score(self):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                return int(json.load(file).get("high_score", 0))
        except (OSError, ValueError, json.JSONDecodeError):
            return 0

    def save_high_score(self):
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump({"high_score": self.high_score}, file, indent=2)

    def start_game(self, level_name):
        self.level = LEVELS[level_name]
        self.maze = Maze(self.level.size)
        self.maze.place_coins(self.level.coin_count)
        self.player = Player(self.maze.start)
        self.start_time = time.time()
        self.elapsed = 0
        self.moves = 0
        self.score = self.level.base_score
        self.hint_cell = None
        self.coin_bursts = []
        self.screen = "game"

    def finish_game(self):
        bonus = max(0, 300 - int(self.elapsed * 6))
        path_bonus = max(0, 200 - self.moves * 3)
        self.score += bonus + path_bonus
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
        self.sound.win()
        self.screen = "win"

    def handle_keyboard(self):
        if self.player.is_moving:
            return
        if time.time() - self.last_move_time < 0.1:
            return
        directions = {
            "Up": (-1, 0),
            "Down": (1, 0),
            "Left": (0, -1),
            "Right": (0, 1),
        }
        for key, (dr, dc) in directions.items():
            if self.canvas.key_down(key):
                self.try_move(dr, dc)
                self.last_move_time = time.time()
                break

    def try_move(self, dr, dc):
        if self.player.move(dr, dc, self.maze):
            self.moves += 1
            self.score = max(0, self.score - 2)
            self.hint_cell = None
            self.sound.move()
            if self.maze.remove_coin(self.player.cell):
                self.score += 75
                self.coin_bursts.append({"cell": self.player.cell, "age": 0})
            if self.player.cell == self.maze.goal:
                self.finish_game()

    def handle_click(self):
        click = self.canvas.get_click()
        if click is None:
            return
        x, y = click
        for button in self.buttons:
            if button.contains(x, y):
                button.action()
                return

    def draw(self):
        self.canvas.clear()
        self.buttons = []
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, self.theme["bg"], self.theme["bg"])
        if self.screen == "menu":
            self.draw_menu()
        elif self.screen == "game":
            self.draw_game()
        else:
            self.draw_win()

    def draw_menu(self):
        self.text(54, 46, "AI Maze Explorer", 34, "bold", self.theme["text"], "nw")
        self.text(56, 98, "Intelligent Pathfinding Adventure", 17, "normal", self.theme["muted"], "nw")
        self.panel(54, 154, 360, 602)
        self.text(84, 184, "Choose Level", 22, "bold", self.theme["text"], "nw")

        y = 240
        for name, level in LEVELS.items():
            self.button(84, y, 326, y + 48, f"{name}  |  {level.size}x{level.size}", lambda n=name: self.start_game(n))
            y += 64

        self.button(84, 462, 326, 510, "Switch Theme", self.toggle_theme)
        self.button(84, 526, 326, 574, "Sound On/Off", self.toggle_sound)

        self.panel(410, 154, 910, 602)
        self.text(444, 188, "How to Play", 22, "bold", self.theme["text"], "nw")
        lines = [
            "Use arrow keys to guide the blue explorer.",
            "Collect coins to increase your score.",
            "Press AI Hint to reveal the shortest-path move.",
            "Reach the green destination box to win.",
            "The maze is random, but always solvable.",
        ]
        for i, line in enumerate(lines):
            self.text(446, 248 + i * 38, line, 14, "normal", self.theme["muted"], "nw")
        self.text(446, 500, f"Highest Score: {self.high_score}", 20, "bold", self.theme["coin"], "nw")

    def draw_game(self):
        self.panel(18, 16, 962, 78)
        stats = [
            f"Level: {self.level.name}",
            f"Time: {int(self.elapsed)}s",
            f"Score: {self.score}",
            f"Moves: {self.moves}",
            f"High: {self.high_score}",
        ]
        for i, stat in enumerate(stats):
            self.text(36 + i * 136, 38, stat, 13, "bold", self.theme["text"], "w")

        self.button(706, 27, 790, 66, "AI Hint", self.show_hint)
        self.button(802, 27, 878, 66, "Restart", lambda: self.start_game(self.level.name))
        self.button(890, 27, 944, 66, "Menu", self.go_menu)

        self.panel(704, 104, 946, 648)
        self.text(728, 132, "Instructions", 17, "bold", self.theme["text"], "nw")
        for i, line in enumerate(["Arrow keys move.", "Coins add 75 points.", "AI Hint uses BFS.", "Walls block movement.", "Green box wins."]):
            self.text(728, 182 + i * 32, line, 13, "normal", self.theme["muted"], "nw")
        self.button(728, 484, 922, 526, "Theme", self.toggle_theme)
        self.button(728, 542, 922, 584, "Music On/Off", self.sound.toggle_music)

        self.draw_board(34, 104, 650)

    def draw_board(self, left, top, board_size):
        cell = board_size / self.maze.size
        path = bfs_shortest_path(self.maze, self.player.cell, self.maze.goal)

        for row in range(self.maze.size):
            for col in range(self.maze.size):
                x1 = left + col * cell
                y1 = top + row * cell
                color = self.theme["wall"] if self.maze.grid[row][col] == WALL else self.theme["path"]
                self.canvas.create_rectangle(x1, y1, x1 + cell, y1 + cell, color, self.theme["grid"])

        if self.hint_cell and path:
            for row, col in path[1:]:
                cx = left + col * cell + cell / 2
                cy = top + row * cell + cell / 2
                r = cell * 0.09
                self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, "#FB7185", "#FB7185")
            hr, hc = self.hint_cell
            self.canvas.create_rectangle(left + hc * cell + 5, top + hr * cell + 5, left + (hc + 1) * cell - 5, top + (hr + 1) * cell - 5, "", self.theme["hint"], 4)

        for row, col in self.maze.coins:
            cx = left + col * cell + cell / 2
            cy = top + row * cell + cell / 2
            pulse = math.sin(time.time() * 6 + row + col) * 0.06
            r = cell * (0.22 + pulse)
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, self.theme["coin"], "#FDE68A", 2)
            self.text(cx, cy, "$", max(9, int(cell * 0.3)), "bold", "white")

        gr, gc = self.maze.goal
        self.canvas.create_rectangle(left + gc * cell + 5, top + gr * cell + 5, left + (gc + 1) * cell - 5, top + (gr + 1) * cell - 5, self.theme["goal"], "#BBF7D0", 2)

        px = left + self.player.x * cell + cell / 2
        py = top + self.player.y * cell + cell / 2
        r = cell * 0.32
        self.canvas.create_oval(px - r, py - r, px + r, py + r, self.theme["player"], "#BFDBFE", 3)
        self.canvas.create_oval(px - r * 0.35, py - r * 0.25, px - r * 0.05, py + r * 0.05, "#DBEAFE", "#DBEAFE")
        self.draw_coin_bursts(left, top, cell)

    def draw_coin_bursts(self, left, top, cell):
        alive = []
        for burst in self.coin_bursts:
            row, col = burst["cell"]
            age = burst["age"]
            cx = left + col * cell + cell / 2
            cy = top + row * cell + cell / 2
            radius = cell * (0.25 + age * 0.04)
            self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, "", self.theme["coin"], 3)
            self.text(cx, cy - age * 2, "+75", 13, "bold", self.theme["coin"])
            burst["age"] += 1
            if burst["age"] < 18:
                alive.append(burst)
        self.coin_bursts = alive

    def draw_win(self):
        self.panel(265, 170, 715, 548)
        self.text(490, 230, "Mission Complete!", 30, "bold", self.theme["goal"])
        self.text(490, 292, f"Final Score: {self.score}", 21, "bold", self.theme["text"])
        self.text(490, 338, f"Moves: {self.moves}    Time: {int(self.elapsed)}s", 14, "normal", self.theme["muted"])
        self.text(490, 378, f"Highest Score: {self.high_score}", 17, "bold", self.theme["coin"])
        self.button(352, 430, 628, 478, "Play Again", lambda: self.start_game(self.level.name))
        self.button(352, 494, 628, 542, "Level Menu", self.go_menu)

    def panel(self, x1, y1, x2, y2):
        self.canvas.create_rectangle(x1, y1, x2, y2, self.theme["panel"], self.theme["panel"])

    def button(self, x1, y1, x2, y2, text, action):
        self.canvas.create_rectangle(x1, y1, x2, y2, self.theme["button"], self.theme["button"])
        self.text((x1 + x2) / 2, (y1 + y2) / 2, text, 12, "bold", "white")
        self.buttons.append(Button(x1, y1, x2, y2, text, action))

    def text(self, x, y, value, size, weight, color, anchor="center"):
        self.canvas.create_text(x, y, value, color=color, font=("Arial", size, weight), anchor=anchor)

    def show_hint(self):
        self.hint_cell = next_hint_cell(self.maze, self.player.cell, self.maze.goal)

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"

    def toggle_sound(self):
        self.sound.enabled = not self.sound.enabled

    def go_menu(self):
        self.screen = "menu"
