import time
import sys
from collections import Counter
from data_stream import fetch_30pt_games_parallel
from Misra_Gries import misra_gries
from Space_Saving import space_saving

if __name__ == "__main__":
    #Data parameters
    SEASON = "2023-24"
    NUM_PLAYERS = 28
    MAX_WORKERS = 5
    K = 10

    print(f"{'='*70}")
    print(f"NBA Heavy Hitters (30+ point games) — Season {SEASON}")
    print(f"{'='*70}\n")

    #Fetch data
    start_fetch = time.time()
    stream_list = fetch_30pt_games_parallel(season=SEASON, num_players=NUM_PLAYERS, max_workers=MAX_WORKERS)
    end_fetch = time.time()

    if not stream_list:
        print("\n No 30+ point games found!")
        sys.exit(1)

    print(f"\n Data fetched in {end_fetch - start_fetch:.2f} seconds")
    print(f" Collected {len(stream_list)} total 30+ point game instances\n")

    #Get an exact count to test against
    exact = Counter(stream_list)
    print(f"{'='*70}\nRunning Misra–Gries and Space-Saving (k={K})\n{'='*70}")

    #Run our data stream through misra gries and time it
    start_mg = time.time()
    mg_result = misra_gries(stream_list, K)
    end_mg = time.time()

    #Run our data stream through space-saving algorithm and time it
    start_ss = time.time()
    ss_result = space_saving(stream_list, K)
    end_ss = time.time()

    #Compare results between exact, misra gries, and space saving
    top_true = [item for item, _ in exact.most_common(K)]
    mg_top = list(mg_result.keys())
    ss_top = [p for p, _ in sorted(ss_result.items(), key=lambda x: x[1][0], reverse=True)]

    overlap_mg = len(set(top_true) & set(mg_top))
    overlap_ss = len(set(top_true) & set(ss_top))

    print("\n--- Misra–Gries Results ---")
    for p, c in sorted(mg_result.items(), key=lambda x: x[1], reverse=True):
        print(f"{p:30s} : {c} games")

    print(f"\n--- Space Saving Results ---")
    for p, (count, error) in sorted(ss_result.items(), key=lambda x: x[1][0], reverse=True):
        print(f"{p:30s} : {count} ±{error}")

    #Print analysis
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"Misra–Gries Accuracy: {overlap_mg/len(top_true)*100:.1f}%")
    print(f"Space-Saving Accuracy: {overlap_ss/len(top_true)*100:.1f}%")
    print(f"Fetch time: {end_fetch - start_fetch:.2f}s")
    print(f"Misra–Gries time: {end_mg - start_mg:.6f}s")
    print(f"Space-Saving time: {end_ss - start_ss:.6f}s")
    print(f"{'='*70}")
