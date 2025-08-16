# Pac-Man (Minimal Pygame)

A minimal, self-contained Pac-Man clone built with Pygame.

## Setup

1. Python 3.9+ recommended.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python pacman.py
```

## Controls

- Arrow keys or WASD to move
- R to restart on win/lose
- ESC to quit

## Notes

- Basic ghost AI: BFS chase when normal, run away when frightened (after power pellet).
- Map, pellets, and power pellets are in `pacman.py` `MAP_STR`.
- Game targets 60 FPS.
