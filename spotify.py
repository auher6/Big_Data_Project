import pandas as pd
import re
import matplotlib.pyplot as plt
from collections import Counter
from Misra_Gries import MisraGries
from OptimizedSpaceSaving import SpaceSaving
import math

# -----------------------------
# Configuration
# -----------------------------
CSV_PATH = r"C:\Users\auher\Downloads\archive (3)\spotify_history.csv"
TOP_K = 100
counter_values = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 525, 550, 575, 600]
fixed_k_for_time_memory = 100  # fixed k for theoretical runtime & memory
subset_sizes = [1000, 5000, 10000, 50000, 100000, 200000]  # for scaling with m

# -----------------------------
# Helper Functions
# -----------------------------
def clean_artist(name):
    if not isinstance(name, str):
        return None
    name = name.strip()
    if not name:
        return None
    if not re.match(r'^[\w\s\'&.-]+$', name):
        return None
    return name.lower()

def theoretical_mg_time(m, k):
    return m * k * 1e-8  # O(mk)

def theoretical_ss_time(m, k):
    return m * k * 1e-8 + m * math.log2(k) * 1e-8  # O(mk + m log k)

def theoretical_mg_space(n, m, k):
    logn = math.ceil(math.log2(n)) if n > 0 else 1
    logm = math.ceil(math.log2(m)) if m > 0 else 1
    bits = k * (logn + logm)
    return bits / 8 / 1024  # KB

def theoretical_ss_space(n, m, k):
    logn = math.ceil(math.log2(n)) if n > 0 else 1
    logm = math.ceil(math.log2(m)) if m > 0 else 1
    bits = k * (logn + logm)
    return bits / 8 / 1024  # KB

# -----------------------------
# Load and clean data
# -----------------------------
df = pd.read_csv(CSV_PATH, low_memory=False, encoding='utf-8')
artists = df['artist_name'].dropna().apply(clean_artist)
artists = artists[artists.notnull()].tolist()
m_total = len(artists)
n_distinct = len(set(artists))
print(f"Total valid entries: {m_total}, distinct artists: {n_distinct}")

# Exact top-K for full dataset
exact_counts = Counter(artists)
top_exact = exact_counts.most_common(TOP_K)

# -----------------------------
# 1️⃣ Overlap vs counters (full stream)
# -----------------------------
mg_overlaps, ss_overlaps = [], []

for k in counter_values:
    # Misra-Gries
    mg = MisraGries(k)
    for artist in artists:
        mg.update(artist)
    top_mg = mg.topk()[:TOP_K]
    mg_overlap = len(set(a for a, _ in top_mg) & set(a for a, _ in top_exact))
    mg_overlaps.append(mg_overlap / TOP_K * 100)

    # Space-Saving
    ss = SpaceSaving(k)
    for artist in artists:
        ss.update(artist)
    top_ss = ss.topk(TOP_K)
    top_ss = [(artist, count) for artist, (count, error) in top_ss]
    ss_overlap = len(set(a for a, _ in top_ss) & set(a for a, _ in top_exact))
    ss_overlaps.append(ss_overlap / TOP_K * 100)

# Plot Overlap
plt.figure(figsize=(10,6))
plt.plot(counter_values, mg_overlaps, marker='o', label='Misra-Gries', color='blue')
plt.plot(counter_values, ss_overlaps, marker='o', label='Space-Saving', color='red')
plt.title(f'Overlap with True Top-{TOP_K} Heavy Hitters (Full Stream)')
plt.xlabel('Number of Counters (k)')
plt.ylabel('% Overlap')
plt.xticks(counter_values, rotation=45)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# -----------------------------
# 2️⃣ Theoretical Time & Memory vs dataset size (fixed k)
# -----------------------------
theo_mg_times, theo_ss_times = [], []
theo_mg_space, theo_ss_space = [], []

for m in subset_sizes:
    theo_mg_times.append(theoretical_mg_time(m, fixed_k_for_time_memory))
    theo_ss_times.append(theoretical_ss_time(m, fixed_k_for_time_memory))
    theo_mg_space.append(theoretical_mg_space(n_distinct, m, fixed_k_for_time_memory))
    theo_ss_space.append(theoretical_ss_space(n_distinct, m, fixed_k_for_time_memory))

# Plot Runtime
plt.figure(figsize=(10,6))
plt.plot(subset_sizes, theo_mg_times, marker='o', label='Misra-Gries', color='blue')
plt.plot(subset_sizes, theo_ss_times, marker='o', label='Space-Saving', color='red')
plt.title(f'Theoretical Runtime vs Dataset Size (k={fixed_k_for_time_memory})')
plt.xlabel('Number of entries (m)')
plt.ylabel('Time (seconds, theoretical)')
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# Plot Memory
plt.figure(figsize=(10,6))
plt.plot(subset_sizes, theo_mg_space, marker='o', label='Misra-Gries', color='blue')
plt.plot(subset_sizes, theo_ss_space, marker='o', label='Space-Saving', color='red')
plt.title(f'Theoretical Memory Usage vs Dataset Size (k={fixed_k_for_time_memory})')
plt.xlabel('Number of entries (m)')
plt.ylabel('Memory (KB, theoretical)')
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
