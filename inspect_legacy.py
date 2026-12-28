import sqlite3

connection = sqlite3.connect("fixtrack.db")
cursor = connection.cursor()

tables = ["repair_order", "repair_orders"]

for table in tables:
    print(f"\n--- {table} ---")

    try:
        cursor.execute(f'SELECT COUNT(*) FROM "{table}"')
        count = cursor.fetchone()[0]

        print("Number of records:", count)

        cursor.execute(f'PRAGMA table_info("{table}")')

        columns = cursor.fetchall()

        print("Columns:")

        for column in columns:
            print(" ", column[1], "-", column[2])

    except sqlite3.OperationalError as error:
        print("Table unavailable:", error)

connection.close()
