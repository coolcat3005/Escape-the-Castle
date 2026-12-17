"""
main.py - play Escape the Castle in the terminal.

Run it in VS Code with:  python main.py
This file only handles the screen (print and input).
All the game rules live in game_logic.py.
"""

import os
import time

import game_logic as game
from narrator import ai_is_available, enhance_narration

# Load the Gemini key from a .env file if python-dotenv is installed (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

os.system("")  # switches on colours in Windows terminals

# ---------------------------------------------------------------------------
# Screen helpers
# ---------------------------------------------------------------------------
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
GREY = "\033[90m"

TYPING_DELAY = 0.012  # set to 0 to turn off the typewriter effect


def colour(text, code):
    return f"{code}{text}{RESET}"


def slow_print(text, delay=TYPING_DELAY):
    """Print text one letter at a time, like a storyteller."""
    for letter in text:
        print(letter, end="", flush=True)
        time.sleep(delay)
    print()


def print_message(message):
    """Colour messages so players can spot gains, losses and dice rolls."""
    if message.startswith("[+]"):
        print(colour(message, GREEN))
    elif message.startswith("[-]"):
        print(colour(message, RED))
    elif message.startswith("(Dice roll"):
        print(colour(message, YELLOW))
    else:
        slow_print(message)


def health_bar(health):
    filled = health // 10
    bar = "#" * filled + "-" * (10 - filled)
    code = GREEN if health > 60 else YELLOW if health > 30 else RED
    return colour(f"[{bar}] {health}/{game.MAX_HEALTH}", code)


def show_status(state):
    items = ", ".join(item.title() for item in state["inventory"]) or "nothing yet"
    moves_left = game.MOVE_LIMIT - state["moves"]
    print(colour("-" * 60, GREY))
    print(f"Health: {health_bar(state['health'])}   Moves left: {moves_left}")
    print(f"Carrying: {items}")
    print(colour("-" * 60, GREY))


def show_inventory(state):
    print(colour("\nYOUR INVENTORY", BOLD))
    if not state["inventory"]:
        print("  Your pockets are empty.")
    for item in state["inventory"]:
        print(f"  - {item.title()}: {game.ITEM_DESCRIPTIONS[item]}")


def show_help():
    print(colour("\nHOW TO PLAY", BOLD))
    print("  Type the NUMBER of a choice and press Enter.")
    print("  You can also type:")
    print("    i = see your inventory      m = see the castle map")
    print("    h = show this help          q = quit the game")
    print("  Watch your health and your moves: the guards change shift")
    print(f"  after {game.MOVE_LIMIT} moves!")


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------
def get_player_name():
    while True:
        name = input("\nWhat is your name, adventurer? ").strip()
        if name and len(name) <= 20:
            return name
        print(colour("Please type a name (up to 20 letters).", RED))


def ask_for_choice(state, scene):
    """Keep asking until the player gives a valid choice. Returns a choice id or 'quit'."""
    choices = scene["choices"]
    while True:
        answer = input(colour("\nWhat will you do? ", CYAN)).strip().lower()

        if answer == "i":
            show_inventory(state)
        elif answer == "m":
            print("\n" + game.build_map(state))
        elif answer == "h":
            show_help()
        elif answer == "q":
            if input("Are you sure you want to quit? (y/n) ").strip().lower() == "y":
                return "quit"
        elif answer.isdigit() and 1 <= int(answer) <= len(choices):
            return choices[int(answer) - 1][0]
        else:
            print(colour(f"Please type a number from 1 to {len(choices)}, or h for help.", RED))


def ask_yes_no(question):
    while True:
        answer = input(question).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print(colour("Please type y or n.", RED))


# ---------------------------------------------------------------------------
# Game flow
# ---------------------------------------------------------------------------
def show_title():
    print(colour(r"""
   _____                              _   _            _____          _   _
  | ____|___  ___ __ _ _ __   ___    | |_| |__   ___  / ____|__ _ ___| |_| | ___
  |  _| / __|/ __/ _` | '_ \ / _ \   | __| '_ \ / _ \| |    / _` / __| __| |/ _ \
  | |___\__ \ (_| (_| | |_) |  __/   | |_| | | |  __/| |___| (_| \__ \ |_| |  __/
  |_____|___/\___\__,_| .__/ \___|    \__|_| |_|\___| \_____\__,_|___/\__|_|\___|
                      |_|
""", YELLOW))
    print("A short adventure from Castle Quest Games.")
    if ai_is_available():
        print(colour("AI narration: ON", GREEN))
    else:
        print(colour("AI narration: off (no Gemini key found - the game works normally)", GREY))


def show_ending(state):
    ending = game.get_ending(state)
    story = enhance_narration(ending["text"], state["name"])

    print()
    title_colour = GREEN if ending["success"] else RED
    print(colour("=" * 60, title_colour))
    print(colour(f"  {ending['title'].upper()}", BOLD + title_colour))
    print(colour("=" * 60, title_colour))
    slow_print(story)
    print()
    if ending["success"]:
        print(colour("YOU ESCAPED!", GREEN + BOLD))
    else:
        print(colour("YOU DID NOT ESCAPE.", RED + BOLD))
    print(f"Moves taken:   {ending['moves']}")
    print(f"Rooms explored: {ending['rooms_visited']} of {len(game.ROOM_NAMES)}")
    print(f"Final health:  {state['health']}")
    print(f"Score:         {ending['score']}")
    print(f"Rank:          {colour(ending['rank'], YELLOW)}")
    if ending["success"]:
        print(colour("Tip: there are three different ways to escape. Can you find them all?", GREY))


def play_one_game(name):
    """Play from the dungeon to an ending. Returns False if the player quit."""
    state = game.new_game(name)
    show_help()

    while not state["game_over"]:
        scene = game.get_scene(state)
        print("\n" + colour(f"=== {scene['title'].upper()} ===", CYAN + BOLD))
        slow_print(scene["text"])
        show_status(state)
        for number, (_, label) in enumerate(scene["choices"], start=1):
            print(f"  {number}. {label}")

        choice_id = ask_for_choice(state, scene)
        if choice_id == "quit":
            return False

        print()
        for message in game.apply_choice(state, choice_id):
            print_message(message)

    show_ending(state)
    return True


def main():
    show_title()
    name = get_player_name()
    slow_print(f"\nWelcome, {name}. Your adventure begins...")

    while True:
        finished = play_one_game(name)
        if not finished or not ask_yes_no("\nWould you like to play again? (y/n) "):
            break
        if not ask_yes_no(f"Keep the name {name}? (y/n) "):
            name = get_player_name()

    print(colour("\nThanks for playing Escape the Castle!", YELLOW))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGame closed. Goodbye!")
