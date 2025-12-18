import streamlit as st
import pandas as pd
import itertools
import time
from collections import Counter

st.set_page_config(page_title="Lowest Lottery Payout Finder", layout="wide")

st.title("🎯 Lowest Payout 4-Digit Lottery Finder")

st.markdown("""
**Rules applied:**
- 4-digit tickets  
- Digits from 0–9  
- One repeated digit preferred  
- Straight + Rumble + Chance payouts calculated  
""")

uploaded_file = st.file_uploader("📂 Upload Excel File", type=["xlsx", "xls"])

# -------------------------
# Payout Functions
# -------------------------
def straight_payout(candidate, ticket):
    match = sum(c == t for c, t in zip(candidate, ticket))
    if match == 4:
        return 18500
    elif match == 3:
        return 0
    return 0

def rumble_payout(candidate, ticket):
    match = sum((Counter(candidate) & Counter(ticket)).values())
    if match == 4:
        return 1750
    elif match == 3:
        return 100
    return 0

def chance_payout(candidate, ticket):
    forward = sum(c == t for c, t in zip(candidate, ticket))
    reverse = sum(c == t for c, t in zip(candidate, ticket[::-1]))
    match = max(forward, reverse)

    if match == 4:
        return 7500
    elif match == 3:
        return 1350
    elif match == 2:
        return 120
    elif match == 1:
        return 15
    return 0

def total_payout(candidate, tickets):
    total = 0
    for ticket in tickets:
        total += straight_payout(candidate, ticket)
        total += rumble_payout(candidate, ticket)
        total += chance_payout(candidate, ticket)
    return total

def valid_candidate(num):
    counts = Counter(num)
    repeated = sum(1 for v in counts.values() if v > 1)
    return repeated == 1  # only one repeated digit

# -------------------------
# Main Logic
# -------------------------
if uploaded_file:
    df = pd.read_excel(uploaded_file, header=None)
    tickets = df[0].astype(str).apply(lambda x: tuple(map(int, x.split(",")))).tolist()

    st.success(f"Loaded {len(tickets)} tickets")

    if st.button("🚀 Find Lowest Payout"):
        start = time.time()
        best_combo = None
        best_payout = float("inf")

        progress = st.progress(0)
        checked = 0

        for combo in itertools.product(range(10), repeat=4):
            if not valid_candidate(combo):
                continue

            payout = total_payout(combo, tickets)

            if payout < best_payout:
                best_payout = payout
                best_combo = combo

            checked += 1
            if checked % 500 == 0:
                progress.progress(min(checked / 10000, 1.0))

        end = time.time()

        st.subheader("✅ Result")
        st.write("**Best 4-Digit Number:**", best_combo)
        st.write("**Total Payout:**", best_payout)
        st.write("**Execution Time:**", round(end - start, 2), "seconds")
