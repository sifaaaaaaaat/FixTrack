import sqlite3

connection = sqlite3.connect("fixtrack.db")
cursor = connection.cursor()

tables = {
    "repair_orders": [
        "received_at",
        "promised_at",
        "completed_at"
    ],
    "payments": [
        "paid_at"
    ]
}

for table, columns in tables.items():

    print(f"\n========== {table} ==========")

    cursor.execute(
        f'SELECT {", ".join(columns)} FROM "{table}" LIMIT 10'
    )

    for row in cursor.fetchall():
        print(row)

connection.close()