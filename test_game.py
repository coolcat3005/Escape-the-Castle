"""
test_game.py - automatic tests for the game rules.

Run them in the VS Code terminal with:  python -m pytest -v

The dice are replaced with a fixed number so every test gives the same result.
"""

import game_logic as game


def set_dice(monkeypatch, value):
    """Make every dice roll return the same number."""
    monkeypatch.setattr(game, "roll_dice", lambda sides=6: value)


def escape_cell(state, monkeypatch):
    set_dice(monkeypatch, 6)
    game.apply_choice(state, "search_straw")
    game.apply_choice(state, "pick_lock")


# FR1 - Player identification
def test_name_is_stored_and_used():
    state = game.new_game("  Reem ")
    assert state["name"] == "Reem"
    assert "Reem" in game.get_scene(state)["text"]


def test_blank_name_gets_a_default():
    assert game.new_game("   ")["name"] == "Traveller"


# FR2 / quality - invalid choices
def test_invalid_choice_is_rejected_and_not_counted():
    state = game.new_game("Reem")
    messages = game.apply_choice(state, "fly_away")
    assert "isn't one of the options" in messages[0]
    assert state["moves"] == 0


# FR5 - items affect later actions
def test_cannot_pick_lock_without_hairpin():
    state = game.new_game("Reem")
    game.apply_choice(state, "pick_lock")
    assert state["location"] == "dungeon"


def test_hairpin_lets_you_escape_cell(monkeypatch):
    state = game.new_game("Reem")
    escape_cell(state, monkeypatch)
    assert state["location"] == "corridor"
    assert "hairpin" in state["inventory"]


# FR6 - random events
def test_failed_lock_pick_costs_health(monkeypatch):
    state = game.new_game("Reem")
    game.apply_choice(state, "search_straw")
    set_dice(monkeypatch, 1)
    game.apply_choice(state, "pick_lock")
    assert state["location"] == "dungeon"
    assert state["health"] == game.STARTING_HEALTH - 5


def test_rat_bites_on_low_roll(monkeypatch):
    state = game.new_game("Reem")
    game.apply_choice(state, "search_straw")
    rolls = iter([6, 1])  # lock succeeds, rat roll fails
    monkeypatch.setattr(game, "roll_dice", lambda sides=6: next(rolls))
    game.apply_choice(state, "pick_lock")
    assert state["health"] == game.STARTING_HEALTH - 10


# FR4 - health system
def test_health_stays_between_zero_and_max():
    state = game.new_game("Reem")
    game.change_health(state, 500)
    assert state["health"] == game.MAX_HEALTH
    game.change_health(state, -500)
    assert state["health"] == 0


def test_zero_health_ends_the_game(monkeypatch):
    state = game.new_game("Reem")
    state["health"] = 5
    set_dice(monkeypatch, 1)
    game.apply_choice(state, "kick_door")
    assert state["game_over"]
    assert game.get_ending(state)["success"] is False


# FR7 - progress is kept between scenes
def test_inventory_kept_when_moving_rooms(monkeypatch):
    state = game.new_game("Reem")
    escape_cell(state, monkeypatch)
    game.apply_choice(state, "go_armoury")
    game.apply_choice(state, "take_sword")
    game.apply_choice(state, "go_corridor")
    game.apply_choice(state, "go_hall")
    assert state["inventory"] == ["hairpin", "sword"]


def test_only_one_weapon_can_be_taken(monkeypatch):
    state = game.new_game("Reem")
    escape_cell(state, monkeypatch)
    game.apply_choice(state, "go_armoury")
    game.apply_choice(state, "take_shield")
    choice_ids = [c[0] for c in game.get_scene(state)["choices"]]
    assert "take_sword" not in choice_ids


def test_sword_beats_guard_and_gives_key(monkeypatch):
    state = game.new_game("Reem")
    escape_cell(state, monkeypatch)
    game.apply_choice(state, "go_armoury")
    game.apply_choice(state, "take_sword")
    game.apply_choice(state, "go_corridor")
    game.apply_choice(state, "go_hall")
    game.apply_choice(state, "fight_guard")
    assert "gate key" in state["inventory"]


def test_potion_heals_and_is_used_up(monkeypatch):
    state = game.new_game("Reem")
    escape_cell(state, monkeypatch)
    game.apply_choice(state, "go_armoury")
    game.apply_choice(state, "search_shelf")
    game.apply_choice(state, "drink_potion")
    assert state["health"] == min(game.MAX_HEALTH, game.STARTING_HEALTH + 30)
    assert "potion" not in state["inventory"]


# FR8 - endings
def test_key_gives_hero_ending():
    state = game.new_game("Reem")
    state["location"] = "gate"
    state["inventory"].append("gate key")
    game.apply_choice(state, "use_key")
    ending = game.get_ending(state)
    assert ending["success"] and ending["title"] == "The Hero's Escape"


def test_correct_riddle_gives_clever_ending():
    state = game.new_game("Reem")
    state["location"] = "gate"
    game.apply_choice(state, "speak_face")
    game.apply_choice(state, "answer_dawn")
    assert state["ending"] == "clever"


def test_wrong_riddle_answer_hurts():
    state = game.new_game("Reem")
    state["location"] = "gate"
    game.apply_choice(state, "speak_face")
    game.apply_choice(state, "answer_moon")
    assert not state["game_over"]
    assert state["health"] == game.STARTING_HEALTH - 15


def test_running_out_of_moves_means_capture():
    state = game.new_game("Reem")
    state["moves"] = game.MOVE_LIMIT - 1
    game.apply_choice(state, "inspect_wall")
    assert state["ending"] == "captured"


def test_no_choices_after_game_over():
    state = game.new_game("Reem")
    game.end_game(state, "hero")
    assert "over" in game.apply_choice(state, "pick_lock")[0]


def test_restart_gives_a_fresh_game(monkeypatch):
    state = game.new_game("Reem")
    escape_cell(state, monkeypatch)
    fresh = game.new_game("Reem")
    assert fresh["location"] == "dungeon"
    assert fresh["inventory"] == []
    assert fresh["health"] == game.STARTING_HEALTH


# FR10 - the game works without AI
def test_narration_falls_back_without_api_key(monkeypatch):
    from narrator import enhance_narration
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert enhance_narration("Hello", "Reem") == "Hello"


# Quality - every choice shown has a handler (no dead ends from bugs)
def test_every_choice_has_a_handler():
    state = game.new_game("Reem")
    state["inventory"] = ["potion", "gate key"]
    state["health"] = 50
    for room in game.ROOM_NAMES:
        state["location"] = room
        for riddle_mode in (False, True):
            state["flags"]["at_riddle"] = riddle_mode
            for choice_id, _ in game.get_scene(state)["choices"]:
                assert choice_id in game.CHOICE_HANDLERS
