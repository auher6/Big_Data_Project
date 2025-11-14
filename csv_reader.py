import sqlite3
import random
from Misra_Gries import MisraGries
from collections import Counter

DB_PATH = r"C:\Users\auher\Downloads\archive\nba.sqlite"
K_VALUES = [510, 1000, 1500, 2000, 3000]  # include minimum k to detect 7229 plus higher
TOTAL_EVENTS = 0

def normalize(name):
    """Remove extra text like 'Free Throw' to unify names"""
    if name:
        return name.split(" Free")[0].strip()
    return None

def load_and_shuffle():
    """Load all scoring events and shuffle them"""
    global TOTAL_EVENTS
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT player1_name
        FROM play_by_play
        WHERE eventmsgtype IN (1, 3)
    """)

    players = [normalize(row['player1_name']) for row in cursor if normalize(row['player1_name'])]
    TOTAL_EVENTS = len(players)
    print(f"Loaded {TOTAL_EVENTS} scoring events. Shuffling...")
    random.shuffle(players)
    conn.close()
    return players

def run_mg(players, top_k):
    mg = MisraGries(top_k)
    for player in players:
        mg.update(player)

    exact_counts = Counter(players)
    top_exact = [p for p, _ in exact_counts.most_common(top_k)]
    top_mg = [p for p, _ in mg.topk()]

    overlap = len(set(top_mg) & set(top_exact))
    print(f"k={top_k}: top-k overlap = {overlap}/{top_k}")

    errors = []
    for p, est in mg.topk():
        exact = exact_counts.get(p, 0)
        errors.append(abs(est - exact) / exact if exact else 0)
    avg_error = sum(errors)/len(errors)
    print(f"k={top_k}: avg relative error = {avg_error:.2%}\n")

if __name__ == "__main__":
    players = load_and_shuffle()
    for k in K_VALUES:
        run_mg(players, k)

