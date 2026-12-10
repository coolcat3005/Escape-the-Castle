# Escape the Castle

A short, choice-based fantasy adventure written in Python for Castle Quest Games.
Wake up in a dungeon cell, explore the castle, collect items and find a way out
before the guards change shift.

## How to run it in VS Code

1. Open the `escape-the-castle` folder in VS Code (File > Open Folder).
2. Open a terminal (Terminal > New Terminal).
3. Install the extras (only needed once):
   ```
   pip install -r requirements.txt
   ```
4. Play the game:
   ```
   python main.py
   ```
   (On a Mac you may need to type `python3` instead of `python`.)
5. Run the automatic tests:
   ```
   python -m pytest -v
   ```

## Controls

Type the number of a choice and press Enter. You can also type:
`i` inventory, `m` map, `h` help, `q` quit.

## Project files

| File | What it does |
|------|--------------|
| `game_logic.py` | All the game rules: rooms, choices, health, inventory, dice, endings. No `print` or `input`, so it can be reused by Streamlit. |
| `main.py` | The terminal version: shows the story, reads the player's input, handles invalid input. |
| `narrator.py` | Optional Gemini AI narration for the ending. Falls back to normal text if there is no key or no internet. |
| `test_game.py` | 21 automatic tests (pytest). |
| `.env.example` | Template for your Gemini key. Copy it to `.env`. |

## How it meets the brief

| Requirement | Where |
|-------------|-------|
| FR1 Player name | Asked at the start and used in the story and endings |
| FR2 Choices | Numbered choices in every scene; invalid input is rejected |
| FR3 Locations | Dungeon, Corridor, Armoury, Great Hall, Castle Gate |
| FR4 Health | Starts at 80, max 100; game ends at 0 |
| FR5 Inventory | Hairpin, sword or shield, potion, gate key. The hairpin unlocks the cell, the sword wins the fight and helps you climb, the shield reduces damage, the key opens the gate |
| FR6 Random events | Dice rolls for lock picking, kicking the door, the rat, sneaking and climbing; each roll is shown on screen |
| FR7 Progress | One `state` dictionary keeps health, items, flags and visited rooms |
| FR8 Endings & restart | 3 successful endings, 2 unsuccessful endings, play-again option |
| FR10 AI narration | `narrator.py`; the AI only rewrites the ending text and never changes the rules |

## Extra features

- Three ways to escape: the gate key (Hero), the stone-face riddle (Clever), or climbing the wall (Daring)
- A riddle puzzle with a clue hidden on a banner in the Great Hall
- A choice that matters: you can only carry the sword OR the shield
- A move limit: a warning bell rings, and if you take too long the new guards capture you
- A text map showing explored rooms, plus inventory and help commands
- Coloured health bar, coloured dice rolls and a typewriter text effect
- A score and rank at the end (for example "Legendary Escape Artist")

## Gemini AI narration (optional)

1. Get a key from Google AI Studio.
2. Copy `.env.example`, rename the copy to `.env` and paste your key after `GEMINI_API_KEY=`.
3. Run `python main.py`. The title screen shows "AI narration: ON".

Never put the key in your code or commit `.env` (it is already in `.gitignore`).

## Git and GitHub

```
git init
git add .
git commit -m "Add Escape the Castle text version"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/escape-the-castle.git
git push -u origin main
```
Commit after each feature works (for example "Add inventory system") to keep a clear record of development.

## Streamlit version (app.py)

```
py -m streamlit run app.py
```
The game opens in your browser. Seven rooms: Cell, Corridor, Crypt, Library,
Guard Room, Dungeon and Castle Gate.

- Items matter: the Rusty Dagger wins the fight with the knight, the Iron Key
  unlocks the gate, the Red Potion can be drunk from the sidebar.
- Random events: dice rolls in the Library, the Guard Room and the Castle Gate.
- Two successful endings (unlock the gate or force it open) and one
  unsuccessful ending (health reaches 0). Play Again restarts the game.
- Sidebar with health, how-to-play help, AI status and a Restart button.

## Gemini AI narration

The Guard Room fight and the escape are narrated by Gemini. Python decides
the outcome first, and the AI only describes it, so it can never change health,
items or the result. If there is no key or Gemini fails, normal text is shown.
