import pandas as pd
from Misra_Gries import MisraGries
from collections import Counter

# ==========================
# Parameters
# ==========================
CSV_PATH = r"C:\Users\auher\Downloads\archive (1)\PlayerStatistics.csv"
TOP_K_VALUES = [10, 50, 100, 200, 500, 1000]  # try different k values

# ==========================
# Load and filter 30+ point games
# ==========================
df = pd.read_csv(CSV_PATH)
df_30 = df[df['PTS'] >= 30]

# Shuffle to remove chronological bias
df_30 = df_30.sample(frac=1, random_state=42).reset_index(drop=True)
print(f"Total 30+ point games: {len(df_30)}\n")

# Exact counts
exact_counts = Counter(df_30['Player'])
top_exact_global = [p for p, _ in exact_counts.most_common(max(TOP_K_VALUES))]

# ==========================
# Function to run MG for a given k
# ==========================
def run_mg(top_k):
    mg = MisraGries(top_k)

    # Feed the stream
    for player in df_30['Player']:
        mg.update(player)

    top_mg = [p for p, _ in mg.topk()]

    # Compute overlap
    overlap = len(set(top_mg) & set(top_exact_global[:top_k]))
    print(f"k={top_k}: top-k overlap = {overlap}/{top_k}")

    # Compute average relative error for MG items
    errors = []
    for p, est in mg.topk():
        exact = exact_counts.get(p, 0)
        errors.append(abs(est - exact) / exact if exact else 0)
    avg_error = sum(errors)/len(errors)
    print(f"k={top_k}: avg relative error = {avg_error:.2%}\n")

# ==========================
# Run MG for multiple k values
# ==========================
for k in TOP_K_VALUES:
    run_mg(k)
