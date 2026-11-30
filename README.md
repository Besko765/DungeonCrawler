# Dungeon Crawler

A 2D top-down roguelike RPG built in Python using **Pygame**. 

The goal of the project was to migrate an existing terminal-based game (`Textual`) into a graphical interface while keeping the core game logic completely unchanged (MVC pattern).

## Features
* **Procedural Dungeons:** Random rooms, corridors, chests, enemies, and fog of war.
* **Turn-Based Combat:** Class-specific skills, potions, and loot drops.
* **Decoupled Architecture:** `models/` and `game/` handle all logic independently from the Pygame UI (`main_gui.py`).
* **Performance & Polish:** Surface caching for static dungeon tiles, smooth grid movement, and full mouse + keyboard support.

## Controls
* `WASD` / `Arrow Keys` — Move
* `E` — Interact (open chest, fight, use stairs)
* `I` — Inventory
* `1-3` — Quick combat actions (or use mouse)
* `ESC` — Back / Menu

## How to Run
```bash
git clone https://github.com/Besko765/DungeonCrawler
cd DungeonCrawler
pip install -r requirements.txt
python main_gui.py
