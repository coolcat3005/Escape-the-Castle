"""
app.py - Escape the Castle (Streamlit version with Gemini AI narration).

Run it with:   py -m streamlit run app.py

Python decides every outcome (health, items, win or lose).
Gemini only describes what happened - it can never change the result.
If there is no API key or Gemini fails, the game uses normal text instead.
"""

import os
import random

import streamlit as st

# These two are optional: the game still works if they are not installed
try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

try:
    from google import genai
except ImportError:
    genai = None


# ================================================================
# 1. PAGE SETUP
# ================================================================
st.set_page_config(page_title="Escape the Castle", page_icon="🏰", layout="centered")
st.title("🏰 Escape the Castle")


# ================================================================
# 2. GEMINI SETUP - THE KEY IS READ FROM THE .env FILE, NEVER TYPED IN THE CODE
# ================================================================
from pathlib import Path

ENV_FILE = Path(__file__).parent / ".env"   # the .env file next to app.py


def read_key_from_env_file():
    """Read GEMINI_API_KEY from the .env file (works even without python-dotenv)."""
    if load_dotenv is not None:
        load_dotenv(ENV_FILE, override=True)
    if os.getenv("GEMINI_API_KEY"):
        return os.getenv("GEMINI_API_KEY").strip()
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            if line.strip().startswith("GEMINI_API_KEY"):
                return line.split("=", 1)[-1].strip().strip('"').strip("'")
    return None


def explain_missing_key():
    """Tell the player in plain words why the AI is off."""
    if genai is None:
        return "The google-genai package isn't installed. Run: py -m pip install google-genai"
    if not ENV_FILE.exists():
        if Path(str(ENV_FILE) + ".txt").exists():
            return "Your key file is called .env.txt - rename it to just .env"
        return "No .env file found next to app.py."
    if ENV_FILE.stat().st_size == 0:
        return "Your .env file is empty - paste your key in and press Ctrl + S to save."
    return "The .env file doesn't contain a line starting GEMINI_API_KEY="

GEMINI_MODEL = "gemini-3.5-flash-lite"   # the model used in class
BACKUP_MODEL = "gemini-2.5-flash"         # tried if the first one fails
api_key = read_key_from_env_file()
client = genai.Client(api_key=api_key) if (genai is not None and api_key) else None


def generate_story(room, action, outcome, fallback):
    """Ask Gemini to narrate an event. Returns (story, note about where it came from)."""
    if client is None:
        return fallback, "No API key found. Showing the standard description."

    inventory_text = ", ".join(st.session_state.inventory) or "nothing"

    prompt = f"""
You are the storyteller for a dark fantasy adventure game called Escape the Castle.

Player: {st.session_state.player_name}
Room: {room}
Health: {st.session_state.health} / {st.session_state.max_health}
Inventory: {inventory_text}

Action: {action}
Outcome: {outcome}

Describe what happens in 30-50 words.

Use second person.
Use atmospheric dark fantasy language.
Use simple, clear words that anyone can understand.
Do not change the outcome.
Do not change health or inventory.
Do not introduce new choices.
"""
    story, error = ask_gemini(prompt)
    if story:
        return story, "✨ Narrated by Gemini AI"
    # No internet, wrong key, model busy... the game carries on regardless
    return fallback, f"Gemini is unavailable, so the standard description is shown. ({error})"


def ask_gemini(prompt):
    """Send a prompt to Gemini. Returns (text, None) or (None, short error message).
    Tries the model from class first, then a backup model."""
    last_error = "unknown error"
    try:
        interaction = client.interactions.create(
            model=GEMINI_MODEL,
            input=prompt,
            generation_config={"thinking_level": "minimal"},
        )
        if interaction.output_text:
            return interaction.output_text.strip(), None
        last_error = "empty reply"
    except Exception as error:
        last_error = str(error)[:150]

    # Backup: the standard way of calling Gemini
    try:
        response = client.models.generate_content(model=BACKUP_MODEL, contents=prompt)
        if response.text:
            return response.text.strip(), None
    except Exception as error:
        last_error = str(error)[:150]
    return None, last_error


def narrate(room, action, outcome, result_type="story", value="", note_prefix=""):
    """Decide nothing - just ask Gemini to describe the outcome, then save it."""
    story, note = generate_story(room, action, outcome, outcome)
    set_result(result_type, note_prefix + story, value=value, note=note)


# ================================================================
# 3. GAME SETUP - INITIALISE VALUES ONCE
# ================================================================
if "game_started" not in st.session_state:
    st.session_state.game_started = False


def start_game(name):
    """Set the starting values and the seven-room route."""
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.health = 5
    st.session_state.max_health = 5
    st.session_state.inventory = []
    st.session_state.rooms = ["cell", "corridor", "crypt", "library",
                              "guard_room", "dungeon", "castle_gate"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.result_note = ""
    st.session_state.action_complete = False
    st.session_state.game_won = False
    st.session_state.ending = ""


def restart_game():
    """Clear saved game values and return to the start screen."""
    st.session_state.clear()
    st.rerun()


def continue_game():
    """Clear the last action and move to the next room."""
    st.session_state.room_number += 1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.result_note = ""
    st.rerun()


def get_current_room():
    """Use the room number to find the name of the current room."""
    return st.session_state.rooms[st.session_state.room_number]


def add_item(item):
    """Avoid duplicate items when a button is clicked again."""
    if item not in st.session_state.inventory:
        st.session_state.inventory.append(item)


def change_health(amount):
    """Change health, but never below 0 or above the maximum."""
    new_health = st.session_state.health + amount
    st.session_state.health = max(0, min(st.session_state.max_health, new_health))


def roll_dice():
    """Random number from 1 to 6 for chance-based events."""
    return random.randint(1, 6)


# ================================================================
# 4. REUSABLE DISPLAY FUNCTIONS - KEEP EVERY ROOM CONSISTENT
# ================================================================
def show_room(title, description):
    """Display a room heading and its description.
    Gemini retells the description once per room; it is saved so it doesn't change."""
    st.header(title)
    saved = st.session_state.setdefault("room_stories", {})
    if title not in saved:
        story, note = generate_story(title, "enter the room and look around",
                                     description, description)
        saved[title] = (story, note)
    story, note = saved[title]
    st.write(story)
    if story != description:
        st.caption(f"In short: {description}")


def show_player_info():
    """Show the player's name, health and inventory at the top of the page."""
    st.subheader(f"🧑 {st.session_state.player_name}")
    left_col, right_col = st.columns(2)
    with left_col:
        health = st.session_state.health
        max_health = st.session_state.max_health
        st.write(f"❤️ Health: {health} / {max_health}")
        st.progress(health / max_health)
    with right_col:
        items = ", ".join(st.session_state.inventory) or "Empty"
        st.write(f"🎒 Inventory: {items}")
    st.caption(f"Room {st.session_state.room_number + 1} of {len(st.session_state.rooms)}")
    st.divider()


def set_result(result_type, message, value="", note="", complete=True):
    """Save the outcome so it stays visible after the page reruns."""
    st.session_state.result_type = result_type
    st.session_state.result_message = message
    st.session_state.result_value = value
    st.session_state.result_note = note
    st.session_state.action_complete = complete
    st.rerun()


def show_result():
    """Show an appropriate message based on the saved result type."""
    kind = st.session_state.result_type
    message = st.session_state.result_message
    if not message:
        return
    if kind == "item":
        st.success(f"NEW ITEM: {st.session_state.result_value}")
        st.write(message)
    elif kind == "success":
        st.success(message)
    elif kind == "danger":
        st.error(message)
    else:
        st.info(message)
    if st.session_state.result_note:
        st.caption(st.session_state.result_note)


def show_continue_button(text="Continue ➡️"):
    """Only offer Continue after the room action is finished."""
    if st.button(text):
        continue_game()


def show_sidebar():
    """Sidebar: help, potion, AI status and restart."""
    with st.sidebar:
        st.header("🏰 Game Menu")

        if st.session_state.game_started:
            st.metric("❤️ Health", f"{st.session_state.health} / {st.session_state.max_health}")
            game_running = st.session_state.health > 0 and not st.session_state.game_won
            needs_healing = st.session_state.health < st.session_state.max_health
            if "Red Potion" in st.session_state.inventory and needs_healing and game_running:
                if st.button("🧪 Drink the Red Potion"):
                    st.session_state.inventory.remove("Red Potion")
                    change_health(2)
                    st.toast("You drink the potion. +2 health!")
                    st.rerun()

        with st.expander("❓ How to play"):
            st.write("Click the buttons to make your choices.")
            st.write("Collect items - some of them help you later.")
            st.write("Watch your health. If it reaches 0, the adventure is over.")
            st.write("Some actions depend on a dice roll 🎲, so luck matters too!")

        if client is not None:
            st.success("✨ AI narration is ON")
            if st.button("🧪 Test Gemini connection"):
                with st.spinner("Asking Gemini..."):
                    text, error = ask_gemini("Say hello to a brave adventurer in one short sentence.")
                if text:
                    st.write(f"Gemini says: {text}")
                else:
                    st.error(f"Gemini error: {error}")
        else:
            st.warning("📜 AI narration is OFF. The game still works normally.")
            st.caption(f"Why: {explain_missing_key()}")

        if st.session_state.game_started:
            st.divider()
            if st.button("🔄 Restart game"):
                restart_game()


def show_game_over():
    """The unsuccessful ending."""
    st.header("💀 The Castle Claims You")
    if "ending_story" not in st.session_state:
        fallback = (f"{st.session_state.player_name}'s strength runs out on the cold stone floor. "
                    "The torches flicker... and the castle is silent once more.")
        st.session_state.ending_story, _ = generate_story(
            "The castle", "collapse from their injuries",
            "The player's health reaches zero and they fail to escape", fallback)
    st.write(st.session_state.ending_story)
    st.error("GAME OVER - you did not escape.")
    st.divider()
    if st.button("🔄 Try Again"):
        restart_game()


def show_victory():
    """The successful ending."""
    show_result()
    st.header("🏆 YOU ESCAPED THE CASTLE!")
    st.subheader(st.session_state.ending)
    st.write(f"Health left: {st.session_state.health} / {st.session_state.max_health}")
    st.write(f"Items collected: {', '.join(st.session_state.inventory) or 'none'}")
    st.balloons()
    st.divider()
    if st.button("🔄 Play Again"):
        restart_game()


# ================================================================
# 5. START SCREEN
# ================================================================
show_sidebar()

if not st.session_state.game_started:
    st.write("You wake beneath an ancient castle. Your goal is to escape.")
    st.subheader("Create your Character:")
    entered_name = st.text_input("What is your name?", max_chars=20)
    if st.button("⚔️ Start Adventure"):
        if entered_name.strip():
            start_game(entered_name.strip())
            st.rerun()
        else:
            st.warning("Please enter your name first")

elif st.session_state.health <= 0:
    show_player_info()
    show_result()
    show_game_over()

elif st.session_state.game_won:
    show_player_info()
    show_victory()

else:
    show_player_info()
    room = get_current_room()

    # ============================================================
    # ROOM 1 - CELL
    # ============================================================
    if room == "cell":
        show_room("⛓️ The Cell", "You wake up in a dark castle cell. The rusty iron door "
                                 "creaks open by itself. You can leave.")
        show_continue_button("🚪 Leave the Cell")

    # ============================================================
    # ROOM 2 - CORRIDOR
    # ============================================================
    elif room == "corridor":
        show_room("🕯️ The Corridor", "You enter a long, dark corridor. "
                                     "You notice an old wooden cabinet.")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("🗄️ Open the cabinet"):
                    add_item("Rusty Dagger")
                    narrate("The Corridor", "open the old wooden cabinet",
                            "You find a Rusty Dagger inside. It might help in a fight.",
                            "item", "Rusty Dagger")
            with right:
                if st.button("🚶 Leave the cabinet"):
                    narrate("The Corridor", "leave the cabinet alone",
                            "You decide to leave the cabinet alone and walk on.")
        else:
            show_result()
            show_continue_button()

    # ============================================================
    # ROOM 3 - CRYPT
    # ============================================================
    elif room == "crypt":
        show_room("⚰️ The Crypt", "A heavy iron key glints beside a stone coffin.")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("🔎 Investigate"):
                    add_item("Iron Key")
                    narrate("The Crypt", "investigate the stone coffin",
                            "You find an Iron Key beside the coffin. It looks old and important.",
                            "item", "Iron Key")
            with right:
                if st.button("🚪 Leave the crypt"):
                    narrate("The Crypt", "leave the crypt",
                            "You leave the crypt without taking the key.")
        else:
            show_result()
            show_continue_button()

    # ============================================================
    # ROOM 4 - LIBRARY (RANDOM EVENT)
    # ============================================================
    elif room == "library":
        show_room("📚 The Forgotten Library", "A strange green light shines from an old book.")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("📖 Read the book"):
                    roll = roll_dice()
                    if roll >= 3:
                        change_health(1)
                        narrate("The Forgotten Library", "read the glowing green book",
                                "The pages glow softly and warmth fills you. You gain 1 health.",
                                "success", note_prefix=f"🎲 You rolled {roll} (needed 3+). ")
                    else:
                        change_health(-1)
                        narrate("The Forgotten Library", "read the glowing green book",
                                "Green flames leap from the pages and burn your hands. You lose 1 health.",
                                "danger", note_prefix=f"🎲 You rolled {roll} (needed 3+). ")
            with right:
                if st.button("🚪 Leave it alone"):
                    narrate("The Forgotten Library", "leave the book alone",
                            "You leave the glowing book on its shelf and move on.")
        else:
            show_result()
            show_continue_button()

    # ============================================================
    # ROOM 5 - GUARD ROOM (AI NARRATION, ITEM MATTERS)
    # ============================================================
    elif room == "guard_room":
        show_room("⚔️ The Guard Room",
                  'A ghostly knight blocks the doorway. "No prisoner leaves this castle."')
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("⚔️ Fight the knight"):
                    # IMPORTANT: Python decides the result BEFORE AI is called
                    if "Rusty Dagger" in st.session_state.inventory:
                        outcome = "The player defeats the knight with the rusty dagger and is not hurt"
                        fallback = ("You strike with your Rusty Dagger. The knight's armour "
                                    "crashes to the floor and the ghost fades away.")
                        result_type = "success"
                    else:
                        change_health(-2)
                        outcome = ("The player has no weapon, is hurt (loses 2 health) "
                                   "but forces their way past the knight")
                        fallback = ("Without a weapon, the knight's blade cuts you before you "
                                    "shove past. -2 health.")
                        result_type = "danger"
                    story, note = generate_story("The Guard Room", "fight the ghostly knight",
                                                 outcome, fallback)
                    set_result(result_type, story, note=note)
            with right:
                if st.button("🏃 Run past"):
                    roll = roll_dice()
                    if roll >= 4:
                        outcome = "The player escapes past the knight without injury"
                        fallback = "You sprint past the knight and escape through the doorway."
                        result_type = "success"
                    else:
                        change_health(-1)
                        outcome = "The knight's sword grazes the player (loses 1 health) as they run past"
                        fallback = "The knight's sword grazes your arm as you dash past. -1 health."
                        result_type = "danger"
                    story, note = generate_story("The Guard Room", "run past the ghostly knight",
                                                 outcome, fallback)
                    set_result(result_type, f"🎲 You rolled {roll} (needed 4+). {story}", note=note)
        else:
            show_result()
            show_continue_button()

    # ============================================================
    # ROOM 6 - DUNGEON
    # ============================================================
    elif room == "dungeon":
        show_room("⛓️ The Dungeon", "A bottle of red liquid lies among abandoned belongings.")
        if not st.session_state.action_complete:
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("🧪 Drink it now"):
                    change_health(2)
                    narrate("The Dungeon", "drink the red potion",
                            "The potion tastes of cherries and strength floods back. You gain 2 health.",
                            "success")
            with col2:
                if st.button("🎒 Take it with you"):
                    add_item("Red Potion")
                    narrate("The Dungeon", "put the red potion in their bag",
                            "You put the potion in your bag to drink later "
                            "(you can drink it from the sidebar).",
                            "item", "Red Potion")
            with col3:
                if st.button("🚶 Leave it"):
                    narrate("The Dungeon", "leave the red potion",
                            "You don't trust strange potions, so you leave it behind.")
        else:
            show_result()
            show_continue_button()

    # ============================================================
    # ROOM 7 - CASTLE GATE (FINAL CHALLENGE)
    # ============================================================
    elif room == "castle_gate":
        show_room("🌙 The Castle Gate", "You reach the iron gate. Freedom is beyond it.")
        show_result()   # shows the last failed attempt, if there was one

        left, right = st.columns(2)
        with left:
            if "Iron Key" in st.session_state.inventory:
                if st.button("🗝️ Unlock the gate"):
                    story, note = generate_story(
                        "The Castle Gate", "unlock the gate with the Iron Key",
                        "The gate opens and the player escapes the castle",
                        "The Iron Key turns with a heavy clunk. The gate swings open "
                        "and moonlight pours in. You are free!")
                    st.session_state.game_won = True
                    st.session_state.ending = "🗝️ The Key Bearer's Escape"
                    set_result("success", story, note=note)
            else:
                st.caption("🔒 The gate is locked. If only you had a key...")
        with right:
            if st.button("💪 Force the gate open"):
                roll = roll_dice()
                if roll >= 5:
                    story, note = generate_story(
                        "The Castle Gate", "force the gate open with their bare hands",
                        "The rusty hinges snap and the player escapes the castle",
                        "With one last heave the rusty hinges snap. You squeeze through "
                        "into the cold night air. You are free!")
                    st.session_state.game_won = True
                    st.session_state.ending = "💪 The Daring Escape"
                    set_result("success", f"🎲 You rolled {roll} (needed 5+). {story}", note=note)
                else:
                    change_health(-2)
                    # complete=False so the player can try again (if they survive)
                    set_result("danger", f"🎲 You rolled {roll} (needed 5+). The gate won't "
                                         "budge and you strain yourself. -2 health. Try again?",
                               complete=False)
