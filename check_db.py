import argparse
import sqlite3

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="transactions.db")
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    rows = conn.execute("select * from transactions").fetchall()
    conn.close()

    for row in rows:
        print(row)

if __name__ == "__main__":
    main()