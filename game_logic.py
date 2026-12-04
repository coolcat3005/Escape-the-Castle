"""
game_logic.py - the rules of Escape the Castle.

This file never uses print() or input(). It only changes the game state and
returns text. That means the SAME logic can be used by:
    - the terminal version (main.py) now, and
    - a Streamlit version later, without rewriting any rules.
"""

import random

# ---------------------------------------------------------------------------
# Game settings (constants are written in CAPITALS)
# ---------------------------------------------------------------------------
STARTING_HEALTH = 80     # the player wakes up weak and hungry
MAX_HEALTH = 100
MOVE_LIMIT = 30          # the guards change shift after this many moves
WARNING_MOVES = 25       # when the bell warning rings

ROOM_NAMES = {
    "dungeon": "The Dungeon",
    "corridor": "The Corridor",
    "armoury": "The Armoury",
    "great_hall": "The Great Hall",
    "gate": "The Castle Gate",
}

ITEM_DESCRIPTIONS = {
    "hairpin": "A bent hairpin. Thin enough to pick a simple lock.",
    "sword": "A sharp steel sword. Useful in a fight, and for climbing.",
    "shield": "A sturdy wooden shield. Softens blows from enemies.",
    "potion": "A healing potion. Restores 30 health when you drink it.",
    "gate key": "A heavy iron key. It looks like it fits the castle gate.",
}

ENDINGS = {
    "hero": {
        "title": "The Hero's Escape",
        "success": True,
        "text": ("{name} turns the heavy iron key. With a deep groan the castle gate "
                 "swings open and sunlight floods in. You walk out into the fresh "
                 "morning air. You are free!"),
    },
    "clever": {
        "title": "The Clever Escape",
        "success": True,
        "text": ("The stone face smiles. 'Wise words, {name}.' The gate slides open "
                 "by itself and you step out into the dawn. Your quick thinking "
                 "won your freedom!"),
    },
    "daring": {
        "title": "The Daring Escape",
        "success": True,
        "text": ("Hand over hand, {name} climbs the ivy to the top of the wall and "
                 "drops down into the soft grass outside. You run towards the "
                 "forest and never look back. What a daring escape!"),
    },
    "fallen": {
        "title": "The Adventure Ends Here",
        "success": False,
        "text": ("{name}'s strength finally runs out. You sink to the cold stone "
                 "floor as the torches flicker. The castle has claimed another "
                 "prisoner."),
    },
    "captured": {
        "title": "Captured!",
        "success": False,
        "text": ("The bell rings out and the new guards march in for their shift. "
                 "They spot {name} at once and drag you back to the dungeon. "
                 "You took too long to escape."),
    },
}


# ---------------------------------------------------------------------------
# Basic helpers
# ---------------------------------------------------------------------------
def roll_dice(sides=6):
    """Roll a dice. The tests replace this function to get predictable rolls."""
    return random.randint(1, sides)


def new_game(player_name):
    """Create a fresh game state. Calling this again restarts the adventure."""
    name = player_name.strip() or "Traveller"
    return {
        "name": name,
        "health": STARTING_HEALTH,
        "inventory": [],
        "location": "dungeon",
        "visited": ["dungeon"],
        "moves": 0,
        "game_over": False,
        "ending": None,
        # flags remember decisions the player has already made
        "flags": {
            "found_hairpin": False,
            "ate_bread": False,
            "weapon_taken": False,
            "potion_taken": False,
            "guard_awake": False,
            "guard_defeated": False,
            "read_banner": False,
            "at_riddle": False,
            "bell_warning": False,
        },
    }


def has_item(state, item):
    return item in state["inventory"]


def add_item(state, item):
    if item not in state["inventory"]:
        state["inventory"].append(item)
    return f"[+] {item.title()} added to your inventory."


def change_health(state, amount):
    """Change health but keep it between 0 and MAX_HEALTH. Returns a message."""
    old_health = state["health"]
    state["health"] = max(0, min(MAX_HEALTH, old_health + amount))
    difference = state["health"] - old_health
    if difference < 0:
        return f"[-] You lose {-difference} health. (Health: {state['health']}/{MAX_HEALTH})"
    if difference > 0:
        return f"[+] You gain {difference} health. (Health: {state['health']}/{MAX_HEALTH})"
    return ""


def dice_message(roll, needed):
    return f"(Dice roll: {roll}. You needed {needed} or more.)"


def end_game(state, ending_key):
    state["game_over"] = True
    state["ending"] = ending_key


def move_to(state, room):
    """Move the player to a new room. Some rooms trigger an event on the first visit."""
    state["location"] = room
    messages = [f"You make your way to {ROOM_NAMES[room]}."]
    if room not in state["visited"]:
        state["visited"].append(room)
        if room == "corridor":
            messages += rat_event(state)
    return messages


# ---------------------------------------------------------------------------
# Random events
# ---------------------------------------------------------------------------
def rat_event(state):
    """Random event: a rat attacks the first time you enter the corridor."""
    roll = roll_dice()
    messages = ["A huge rat scurries out of the shadows and lunges at your ankle!",
                dice_message(roll, 3)]
    if roll >= 3:
        messages.append("You jump aside just in time and the rat vanishes into a crack in the wall.")
    else:
        messages.append("Ouch! The rat bites you before running away.")
        messages.append(change_health(state, -10))
    return messages


# ---------------------------------------------------------------------------
# Scenes: what the player sees and which choices they have
# ---------------------------------------------------------------------------
def get_scene(state):
    """Return the current scene as a dictionary: title, text and choices.
    Each choice is a pair: (choice_id, label shown to the player)."""
    room = state["location"]
    flags = state["flags"]
    name = state["name"]
    choices = []

    if room == "dungeon":
        text = (f"{name}, you wake up on a cold stone floor in a locked dungeon cell. "
                "You can't remember how you got here. A pile of old straw lies in one "
                "corner and the wall beside you is cracked. The cell door is made of "
                "thick wood with an iron lock.")
        if not flags["found_hairpin"]:
            choices.append(("search_straw", "Search the pile of straw"))
        if not flags["ate_bread"]:
            choices.append(("inspect_wall", "Inspect the cracked stone wall"))
        choices.append(("pick_lock", "Try to pick the lock on the cell door"))
        choices.append(("kick_door", "Kick the cell door as hard as you can"))

    elif room == "corridor":
        text = ("You stand in a long stone corridor lit by flickering torches. "
                "To the west you hear metal clanking (the Armoury). To the east you "
                "hear loud snoring (the Great Hall). To the north you feel a cold "
                "breeze (the Castle Gate).")
        choices.append(("go_armoury", "Go west to the Armoury"))
        choices.append(("go_hall", "Go east to the Great Hall"))
        choices.append(("go_gate", "Go north to the Castle Gate"))

    elif room == "armoury":
        text = "Racks of old weapons and armour line the walls of the Armoury."
        if not flags["weapon_taken"]:
            text += (" A sword and a shield hang side by side, but they are heavy. "
                     "You can only carry one of them.")
            choices.append(("take_sword", "Take the sword"))
            choices.append(("take_shield", "Take the shield"))
        if not flags["potion_taken"]:
            text += " Something glints on a dusty shelf at the back."
            choices.append(("search_shelf", "Search the dusty shelf"))
        choices.append(("go_corridor", "Return to the corridor"))

    elif room == "great_hall":
        text = "The Great Hall is huge, with a long table and a cold fireplace."
        if not has_item(state, "gate key"):
            if flags["guard_awake"]:
                text += (" A huge guard is awake and glaring at you. A heavy iron key "
                         "hangs from their belt.")
            else:
                text += (" A huge guard is slumped asleep in a chair, snoring loudly. "
                         "A heavy iron key hangs from their belt.")
                choices.append(("sneak_key", "Sneak up and steal the key"))
            choices.append(("fight_guard", "Fight the guard"))
        else:
            text += " The hall is quiet now."
        if not flags["read_banner"]:
            text += " A faded banner hangs above the fireplace."
            choices.append(("read_banner", "Read the banner"))
        choices.append(("go_corridor", "Return to the corridor"))

    elif room == "gate":
        if flags["at_riddle"]:
            text = ("The stone face speaks in a booming voice:\n"
                    "'I arrive each day without fail.\n"
                    " I paint the sky but leave no trail.\n"
                    " Speak my name and you may pass.'")
            if flags["read_banner"]:
                text += "\n(You remember the banner: 'The gate obeys the first light of morning.')"
            choices.append(("answer_night", "Answer: 'Night'"))
            choices.append(("answer_dawn", "Answer: 'Dawn'"))
            choices.append(("answer_fire", "Answer: 'Fire'"))
            choices.append(("answer_moon", "Answer: 'Moon'"))
            choices.append(("leave_riddle", "Step away from the stone face"))
        else:
            text = ("The great castle gate towers above you, locked with a huge iron "
                    "lock. A stone face is carved into the arch, its eyes glowing "
                    "faintly. Thick ivy climbs the castle wall beside the gate.")
            if has_item(state, "gate key"):
                choices.append(("use_key", "Unlock the gate with the iron key"))
            choices.append(("speak_face", "Speak to the stone face"))
            choices.append(("climb_wall", "Climb the ivy-covered wall"))
            choices.append(("go_corridor", "Return to the corridor"))
    else:
        text = "Something has gone wrong: unknown location."

    # Drinking the potion is possible anywhere
    if has_item(state, "potion") and state["health"] < MAX_HEALTH:
        choices.append(("drink_potion", "Drink the healing potion"))

    return {"title": ROOM_NAMES.get(room, room), "text": text, "choices": choices}


# ---------------------------------------------------------------------------
# Choice handlers: each one changes the state and returns a list of messages
# ---------------------------------------------------------------------------
def search_straw(state):
    state["flags"]["found_hairpin"] = True
    return ["You dig through the damp straw. Your fingers close around something thin and metal.",
            add_item(state, "hairpin")]


def inspect_wall(state):
    state["flags"]["ate_bread"] = True
    return ["One stone is loose. Behind it, someone has hidden a crust of bread and a "
            "small flask of water. You eat and drink gratefully.",
            change_health(state, 10)]


def pick_lock(state):
    if not has_item(state, "hairpin"):
        return ["You poke at the lock with your fingers, but you need something thin "
                "and metal to pick it. Maybe there is something in the cell you could use?"]
    roll = roll_dice()
    messages = ["You slide the hairpin into the lock and twist carefully...", dice_message(roll, 3)]
    if roll >= 3:
        messages.append("Click! The lock opens and the cell door creaks open.")
        messages += move_to(state, "corridor")
    else:
        messages.append("The hairpin slips and scrapes your hand. The door stays locked, but you can try again.")
        messages.append(change_health(state, -5))
    return messages


def kick_door(state):
    roll = roll_dice()
    messages = ["You take a step back and kick the door with all your strength!", dice_message(roll, 6)]
    if roll >= 6:
        messages.append("CRASH! The rotten hinges give way and the door falls open.")
        messages += move_to(state, "corridor")
    else:
        messages.append("The door shudders but holds. Pain shoots up your leg.")
        messages.append(change_health(state, -10))
    return messages


def take_weapon(state, item, left_behind):
    state["flags"]["weapon_taken"] = True
    return [f"You take the {item}. It is too heavy to carry both, so you leave the {left_behind} behind.",
            add_item(state, item)]


def search_shelf(state):
    state["flags"]["potion_taken"] = True
    return ["Behind a pile of rusty helmets you find a small bottle of glowing red liquid.",
            add_item(state, "potion"),
            "Tip: you can drink it at any time when you are hurt."]


def sneak_key(state):
    roll = roll_dice()
    messages = ["You creep across the hall, holding your breath...", dice_message(roll, 4)]
    if roll >= 4:
        messages.append("The guard keeps snoring as you gently lift the key from their belt.")
        messages.append(add_item(state, "gate key"))
        return messages
    state["flags"]["guard_awake"] = True
    messages.append("A floorboard creaks! The guard wakes up with a roar and swings at you.")
    if has_item(state, "shield"):
        messages.append("You raise your shield just in time and it takes most of the blow.")
        messages.append(change_health(state, -5))
    else:
        messages.append(change_health(state, -20))
    messages.append("The guard is awake now. Sneaking won't work any more.")
    return messages


def fight_guard(state):
    if has_item(state, "sword"):
        state["flags"]["guard_defeated"] = True
        return ["You raise your sword. The guard charges, and after a fierce fight they "
                "drop their club and run from the hall. The key falls to the floor.",
                change_health(state, -10),
                add_item(state, "gate key")]
    if has_item(state, "shield"):
        messages = ["You block blow after blow with your shield, but without a weapon you "
                    "can't win. You back out of the hall.",
                    change_health(state, -5)]
    else:
        messages = ["With bare hands you are no match for the guard. They throw you out of the hall!",
                    change_health(state, -25)]
    state["flags"]["guard_awake"] = True
    messages += move_to(state, "corridor")
    return messages


def read_banner(state):
    state["flags"]["read_banner"] = True
    return ["Stitched in faded gold thread, the banner reads: "
            "'The gate obeys the first light of morning.' Perhaps that will be useful later."]


def use_key(state):
    end_game(state, "hero")
    return ["The key fits perfectly. You turn it with both hands..."]


def speak_face(state):
    state["flags"]["at_riddle"] = True
    return ["The stone face's eyes blaze with light. 'Answer my riddle and I will open the gate.'"]


def leave_riddle(state):
    state["flags"]["at_riddle"] = False
    return ["You step back and the stone face's eyes dim again."]


def answer_riddle(state, answer):
    state["flags"]["at_riddle"] = False
    if answer == "dawn":
        end_game(state, "clever")
        return [f"'{answer.title()}!' you call out. The stone face is silent for a moment..."]
    messages = [f"'{answer.title()}?' The stone face frowns. 'WRONG!' A jolt of magic knocks you backwards.",
                change_health(state, -15)]
    if not state["flags"]["read_banner"]:
        messages.append("Maybe there is a clue somewhere in the castle...")
    return messages


def climb_wall(state):
    # The sword can be jammed into the stone as an extra handhold
    needed = 4 if has_item(state, "sword") else 5
    roll = roll_dice()
    messages = ["You grab the thick ivy and start to climb..."]
    if has_item(state, "sword"):
        messages.append("You jam your sword between the stones as an extra handhold.")
    messages.append(dice_message(roll, needed))
    if roll >= needed:
        end_game(state, "daring")
        messages.append("You pull yourself onto the top of the wall!")
    else:
        messages.append("The ivy tears away and you fall back to the ground.")
        messages.append(change_health(state, -20))
    return messages


def drink_potion(state):
    state["inventory"].remove("potion")
    return ["You drink the glowing potion. Warmth spreads through your whole body.",
            change_health(state, 30)]


# Which function runs for each choice id
CHOICE_HANDLERS = {
    "search_straw": search_straw,
    "inspect_wall": inspect_wall,
    "pick_lock": pick_lock,
    "kick_door": kick_door,
    "go_armoury": lambda s: move_to(s, "armoury"),
    "go_hall": lambda s: move_to(s, "great_hall"),
    "go_gate": lambda s: move_to(s, "gate"),
    "go_corridor": lambda s: move_to(s, "corridor"),
    "take_sword": lambda s: take_weapon(s, "sword", "shield"),
    "take_shield": lambda s: take_weapon(s, "shield", "sword"),
    "search_shelf": search_shelf,
    "sneak_key": sneak_key,
    "fight_guard": fight_guard,
    "read_banner": read_banner,
    "use_key": use_key,
    "speak_face": speak_face,
    "leave_riddle": leave_riddle,
    "answer_night": lambda s: answer_riddle(s, "night"),
    "answer_dawn": lambda s: answer_riddle(s, "dawn"),
    "answer_fire": lambda s: answer_riddle(s, "fire"),
    "answer_moon": lambda s: answer_riddle(s, "moon"),
    "climb_wall": climb_wall,
    "drink_potion": drink_potion,
}


def apply_choice(state, choice_id):
    """Carry out the player's choice. Returns a list of messages to show."""
    if state["game_over"]:
        return ["The adventure is over. Start a new game to play again."]

    valid_ids = [choice[0] for choice in get_scene(state)["choices"]]
    if choice_id not in valid_ids:
        return ["That isn't one of the options. Please choose again."]

    state["moves"] += 1
    messages = CHOICE_HANDLERS[choice_id](state)
    messages += check_for_ending(state)
    return [message for message in messages if message]   # remove empty lines


def check_for_ending(state):
    """Check health and the move limit after every choice."""
    if state["game_over"]:
        return []
    if state["health"] <= 0:
        end_game(state, "fallen")
        return []
    if state["moves"] >= MOVE_LIMIT:
        end_game(state, "captured")
        return []
    if state["moves"] >= WARNING_MOVES and not state["flags"]["bell_warning"]:
        state["flags"]["bell_warning"] = True
        return ["DONG... DONG... A bell rings somewhere in the castle. "
                "The guards will change shift soon. Hurry!"]
    return []


# ---------------------------------------------------------------------------
# Endings, score and map
# ---------------------------------------------------------------------------
def calculate_score(state):
    ending = ENDINGS[state["ending"]]
    if not ending["success"]:
        return len(state["visited"]) * 10
    moves_left = max(0, MOVE_LIMIT - state["moves"])
    return 100 + state["health"] + len(state["inventory"]) * 10 + moves_left * 5


def get_rank(state):
    if not ENDINGS[state["ending"]]["success"]:
        return "Prisoner of the Castle"
    score = calculate_score(state)
    if score >= 300:
        return "Legendary Escape Artist"
    if score >= 240:
        return "Castle Champion"
    if score >= 180:
        return "Brave Adventurer"
    return "Lucky Survivor"


def get_ending(state):
    """Return everything the screen needs to show the ending."""
    ending = ENDINGS[state["ending"]]
    return {
        "title": ending["title"],
        "success": ending["success"],
        "text": ending["text"].format(name=state["name"]),
        "score": calculate_score(state),
        "rank": get_rank(state),
        "moves": state["moves"],
        "rooms_visited": len(state["visited"]),
    }


def build_map(state):
    """Build a simple text map. * marks where you are, ??? marks unexplored rooms."""
    def label(room):
        if room == state["location"]:
            return f"*{ROOM_NAMES[room]}*"
        if room in state["visited"]:
            return ROOM_NAMES[room]
        return "???"

    return (
        f"                  [ {label('gate')} ]\n"
        f"                         |\n"
        f"[ {label('armoury')} ] -- [ {label('corridor')} ] -- [ {label('great_hall')} ]\n"
        f"                         |\n"
        f"                  [ {label('dungeon')} ]\n"
        f"(* = you are here, ??? = not explored yet)"
    )
