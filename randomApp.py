import random
import streamlit as st

# ================================================================
# 1. DICE: RANDOM NUMBER -> SUCCESS OR FAILURE
# ================================================================

def roll_dice():
    return random.randint(1, 6)


st.write("You need a 4, 5 or 6 to cross a narrow bridge")
if st.button("🎲 Attempt the bridge"):
    roll = roll_dice()
    st.write(f"You Rolled: {roll}")
    if roll == 6:
        st.success("Yippee! A perfect crossing!")
    elif roll >= 4:
        st.success("Success! You crossed the bridge")
    else:
        st.error("Failure! You have to return to the start")


# ================================================================
# 2. LIMITS: MIN AND MAX -> WATER BOTTLE BUTTONS
# ================================================================

if "water_ml" not in st.session_state:
    st.session_state.water_ml = 600

max_capacity = 1000
st.write(f"Bottle: {st.session_state.water_ml} / {max_capacity} ml")

water_left, water_right = st.columns(2)

with water_left:
    if st.button("💧 Refill 250 ml"):
        st.session_state.water_ml = min(max_capacity, st.session_state.water_ml + 250)
        st.rerun()
with water_right:
    if st.button("🥤 Drink 250 ml"):
        st.session_state.water_ml = max(0, st.session_state.water_ml - 250)
        st.rerun()

st.write(f"Now in bottle: **{st.session_state.water_ml} ml**")
