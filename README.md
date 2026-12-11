# 🏰 Escape the Castle

**An interactive fantasy adventure game built in Python, Streamlit and Google Gemini AI.**

## ▶️ [Click here to play the game online](https://escape-the-castle-tkwmkhvgpn8jbkiknkgcst.streamlit.app/)

No download needed. It runs in your web browser on a computer, tablet or phone.

---

## 📖 The story

You wake up on a cold stone floor beneath an ancient castle. You can't remember
how you got here. The air is damp, the torches flicker, and somewhere in the
darkness a ghostly knight guards the way out.

Your goal is simple: **escape the castle alive**.

Along the way you'll explore seven rooms, find useful items, face a ghostly
knight and make choices that decide whether you walk free... or become the
castle's next prisoner.

A full adventure takes about **5 to 10 minutes**, and no gaming experience is needed.

---

## 🎮 How to play

1. **Enter your name** and click **⚔️ Start Adventure**. The story uses your name.
2. **Read what's happening** in each room.
3. **Click a button** to make your choice.
4. Read the result, then click **Continue ➡️** to move to the next room.

That's it! There's nothing to type and no controls to learn.

### Things to keep an eye on

| | What it means |
|---|---|
| ❤️ **Health** | You start with 5. Some choices hurt you, some heal you. If it reaches **0**, the game is over. |
| 🎒 **Inventory** | The items you're carrying. Some of them help you later! |
| 🎲 **Dice rolls** | Some actions depend on luck. The game shows what you rolled and what you needed. |
| 📜 **Sidebar** | Shows your health, a "How to play" guide, and a **🔄 Restart** button. |

---

## 🗺️ The seven rooms

### 1. ⛓️ The Cell
Where you wake up. The rusty door creaks open by itself... time to go.

### 2. 🕯️ The Corridor
A long, dark corridor with an old wooden cabinet. Do you open it or walk on by?

### 3. ⚰️ The Crypt
Something metal glints beside a stone coffin. Will you investigate?
🎲 *Roll 3 or more to find something useful, but be careful what's in the coffin...*

### 4. 📚 The Forgotten Library
A strange green book glows on a shelf. It could heal you, or it could be cursed.
🎲 *Roll 3 or more for the good outcome.*

### 5. ⚔️ The Guard Room
A ghostly knight blocks the doorway: *"No prisoner leaves this castle."*
Do you **fight** or **run past**? 🎲 *You need 4 or more. Carrying a weapon gives you +2.*

### 6. ⛓️ The Dungeon
A bottle of red liquid lies among abandoned belongings. Drink it now, save it
for later, or leave it alone?

### 7. 🌙 The Castle Gate
The final challenge. Freedom is on the other side of a huge locked iron gate.
How will you get through?

---

## 🎒 Items you can find

| Item | Where | What it does |
|------|-------|--------------|
| 🗡️ Rusty Dagger | The Corridor | Adds **+2** to your dice roll when you fight the knight |
| 🗝️ Iron Key | The Crypt | Unlocks the castle gate, a guaranteed escape |
| 🧪 Red Potion | The Dungeon | Restores **2 health**. Drink it straight away, or save it and drink it from the sidebar when you need it |

---

## 🏁 Endings

There are **three** different endings. Can you find them all?

| Ending | How |
|--------|-----|
| 🗝️ **The Key Bearer's Escape** | Unlock the gate with the key |
| 🧗 **The Daring Escape** | Make it out without the key... if luck is on your side |
| 💀 **The Castle Claims You** | Your health runs out before you escape |

When the game ends, click **🔄 Play Again** to start a new adventure.
Every playthrough is different because of the dice!

### 💡 Tips

- Explore! The items you pick up early can save you later.
- Watch your health before taking risks.
- If you're hurt, a potion in your bag can be drunk at any time from the sidebar.

---

## 🤖 AI narration

The story is narrated by **Google Gemini AI**. Every room and every choice is
described in atmospheric, dark-fantasy style, so the wording is a little
different every time you play.

**The AI never changes the game.** Python decides everything first (dice rolls,
health, items, winning or losing), and Gemini is only asked to *describe* what
happened. The prompt tells it not to change the outcome, health or inventory.

If the AI is unavailable, the game shows a standard description instead, so it
**always keeps working**.

---

## 💻 Run it on your own computer

You'll need Python installed.

```
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

The game opens in your browser.

**Optional: turn on AI narration.** Create a file called `.env` in the project folder containing:

```
GEMINI_API_KEY=your-key-here
```

You can get a free key from [Google AI Studio](https://aistudio.google.com/api-keys).

> 🔒 The `.env` file is listed in `.gitignore`, so API keys are never uploaded to GitHub.
> Online, the key is stored in Streamlit Cloud's private **Secrets** settings.

---

## 📁 Project files

| File | What it does |
|------|--------------|
| `app.py` | The main game: Streamlit interface, rooms, dice, items and Gemini narration |
| `main.py` + `game_logic.py` | The first version of the game, played by typing in the terminal |
| `narrator.py` | AI narration for the terminal version |
| `test_game.py` | 21 automatic tests (run with `py -m pytest -v`) |
| `requirements.txt` | The Python packages the game needs |
| `.gitignore` | Keeps secret keys and clutter off GitHub |

---

## 🛠️ Built with

- **Python 3**: game logic, functions, lists, dictionaries, loops and random numbers
- **Streamlit**: the web interface (buttons, columns, sidebar, progress bar, session state)
- **Google Gemini API** (`google-genai`): AI-generated narration
- **python-dotenv**: loading the API key securely
- **pytest**: automatic testing
- **Git & GitHub**: version control
- **Streamlit Community Cloud**: hosting the game online

---

## 👩‍💻 Author

**Reem Jouzaa**, created as part of the Code Nation Python course, December 2026.

Thanks for playing! 🏰
