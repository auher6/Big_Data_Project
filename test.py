import sqlite3

DB_PATH = r"C:\Users\auher\Downloads\archive\nba.sqlite"

def inspect_play_by_play():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Print all column names
    cursor.execute("PRAGMA table_info(play_by_play)")
    columns = [col[1] for col in cursor.fetchall()]
    print("Columns in play_by_play:")
    print(columns)
    print("\n---\n")

    # Show first 20 rows for inspection
    cursor.execute("SELECT * FROM play_by_play LIMIT 20")
    rows = cursor.fetchall()
    for i, row in enumerate(rows):
        print(f"Row {i+1}:")
        for col, val in zip(columns, row):
            print(f"{col}: {val}")
        print("---")

    conn.close()

if __name__ == "__main__":
    import pandas as pd

    CSV_PATH = r"C:\Users\auher\Downloads\archive (3)\spotify_history.csv" # update this
    df = pd.read_csv(CSV_PATH, low_memory=False)

    print("Total entries:", len(df))
