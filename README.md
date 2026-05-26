# AI Maze Explorer: Intelligent Pathfinding Adventure

A graphics-based Python final project for Stanford Code in Place. The game uses the Code in Place `graphics` library with `from graphics import Canvas`, object-oriented design, maze generation, animated player movement, collectibles, live statistics, local high-score saving, themes, and an AI hint system powered by breadth-first search.

## Features

- Random reachable mazes
- Easy, Medium, and Hard levels
- Blue animated player controlled with arrow keys
- Collision detection against walls
- Green goal tile with win screen
- AI Hint button that uses BFS to recommend the next shortest-path move
- Coins with score bonuses and collection animation
- Live timer, score, move counter, and high score
- Dark and light theme switching
- Optional movement and win sound effects

## Project Structure

```text
AI_Maze_Explorer/
|-- main.py
|-- graphics_ui.py
|-- maze.py
|-- player.py
|-- ai_solver.py
|-- ui.py
|-- assets/
|   |-- background.png
|   |-- background.wav
|   |-- player.png
|   |-- coin.png
|   |-- win.wav
|   `-- move.wav
|-- requirements.txt
`-- README.md
```

The active project runs from `main.py` through `graphics_ui.py`. It expects the Code in Place `graphics` library to be available.

## Setup in VS Code

1. Open the project folder in VS Code.
2. Activate the virtual environment:

   ```bash
   source .venv/Scripts/activate
   ```

   In PowerShell, use:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. Run the game:

   ```bash
   python main.py
   ```

No pip packages are required. Make sure the Code in Place `graphics.py` file is available in the same folder or provided by your course environment.

## How to Play

- Choose Easy, Medium, or Hard from the start screen.
- Use the arrow keys to move the blue player.
- Avoid walls and collect coins.
- Press AI Hint to highlight the next recommended move.
- Reach the green destination box to win.

## Algorithm Documentation

### Maze Generation

The maze generator creates a random wall layout and protects one randomized route from the start to the destination. It then checks reachability, so every maze is playable and solvable.

### AI Hint System

The AI hint uses Breadth-First Search. BFS explores all nearby cells first, then gradually explores farther cells. Because every move has the same cost, the first path BFS finds to the goal is the shortest possible path. The game highlights the next cell on that path.

## Scoring

- Each level starts with a base score.
- Moving costs 2 points.
- Each coin gives 75 points.
- Finishing quickly and using fewer moves gives bonus points.
- The highest score is saved locally in `high_score.json`.

## Code in Place Submission Notes

This project demonstrates:

- Graphics programming with `from graphics import Canvas`
- Object-oriented design across multiple files
- Event handling and keyboard input
- Random maze generation
- BFS pathfinding
- Animation using a game loop
- Local file saving
- Clear beginner-friendly structure
