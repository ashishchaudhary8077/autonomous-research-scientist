import sqlite3

def inspect_db():
    try:
        conn = sqlite3.connect('research_sessions.db')
        cursor = conn.cursor()

        # Get table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("Tables:", tables)

        if tables:
            table_name = tables[0][0] # Assuming the first table is ResearchSession
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            print("Columns:", [col[1] for col in columns])

            # Check for data
            cursor.execute(f"SELECT id, state, final_report FROM {table_name};")
            data = cursor.fetchall()
            for row in data:
                print(f"Row: ID={row[0]}, State={row[1]}, ReportLength={len(row[2]) if row[2] else 0}")
                if row[2]:
                    print(f"Report Preview: {row[2][:50]}")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_db()
