import pandas as pd
from Misra_Gries import MisraGries
from Space_Saving import space_saving
import re
from collections import Counter
import matplotlib.pyplot as plt

# Update to your local CSV path
CSV_PATH = r"C:\Users\auher\Downloads\archive (3)\spotify_history.csv" 
TOP_K = 100  # How many top artists to compare

def clean_artist(name):
    """Return a cleaned artist name, or None if invalid"""
    if not isinstance(name, str):
        return None
    name = name.strip()
    if not name:
        return None
    if not re.match(r'^[\w\s\'&.-]+$', name):
        return None
    return name.lower()  # optional: lowercase to unify names

# Load CSV
df = pd.read_csv(CSV_PATH, low_memory=False, encoding='utf-8')

# Extract artist column and clean
artists = df['artist_name'].dropna().apply(clean_artist)
artists = artists[artists.notnull()].tolist()

print(f"Total valid entries: {len(artists)}\n")

# Get exact counts once (for comparison)
exact_counts = Counter(artists)
top_exact = exact_counts.most_common(TOP_K)

# Test different counter values
counter_values = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 525, 550, 575, 600]

# For plotting
mg_overlaps = []
ss_overlaps = []

print(f"Comparing Misra-Gries vs Space-Saving for Top-{TOP_K} Heavy Hitters:")
print("=" * 60)
print(f"{'Counters':>8} | {'MG Overlap':>15} | {'SS Overlap':>15}")
print("=" * 60)

for counters in counter_values:
    # Run Misra-Gries
    mg = MisraGries(counters)
    for artist in artists:
        mg.update(artist)
    
    all_mg_results = mg.topk()
    top_mg = all_mg_results[:TOP_K]
    
    # Run Space-Saving
    ss_counters = space_saving(artists, counters)
    top_ss = sorted(ss_counters.items(), key=lambda x: x[1][0], reverse=True)[:TOP_K]
    top_ss = [(artist, count) for artist, (count, error) in top_ss]
    
    # Compute overlap with exact top-K
    mg_overlap = len(set(a for a, _ in top_mg) & set(a for a, _ in top_exact))
    ss_overlap = len(set(a for a, _ in top_ss) & set(a for a, _ in top_exact))
    
    mg_overlap_pct = mg_overlap / TOP_K * 100
    ss_overlap_pct = ss_overlap / TOP_K * 100
    
    mg_overlaps.append(mg_overlap_pct)
    ss_overlaps.append(ss_overlap_pct)
    
    print(f"{counters:8d} | {mg_overlap:3d}/{TOP_K} ({mg_overlap_pct:.1f}%) | "
          f"{ss_overlap:3d}/{TOP_K} ({ss_overlap_pct:.1f}%)")

print("=" * 60)
print(f"\nKey Takeaway:")
print(f"- Both algorithms identify heavy hitters effectively")
print(f"- Need ~6x counters (600) to guarantee finding all top-{TOP_K} items")
print(f"- Overlap is what matters for heavy hitter detection, not count accuracy")

# Plotting
plt.figure(figsize=(10,6))
plt.plot(counter_values, mg_overlaps, marker='o', label='Misra-Gries', color='blue')
plt.plot(counter_values, ss_overlaps, marker='o', label='Space-Saving', color='red')
plt.title(f'Overlap with True Top-{TOP_K} Heavy Hitters')
plt.xlabel('Number of Counters')
plt.ylabel('% Overlap')
plt.xticks(counter_values, rotation=45)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
