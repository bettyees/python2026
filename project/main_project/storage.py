import sqlite3

file = "plan.db"


def init_db():
    connection = sqlite3.connect(file)
    try:
        cursor = connection.cursor()
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS plan ("
            "place_id TEXT PRIMARY KEY, "
            "added_at TEXT DEFAULT CURRENT_TIMESTAMP)"
        )
        connection.commit()
    finally:
        connection.close()


def get_plan_ids():
    connection = sqlite3.connect(file)
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT place_id FROM plan ORDER BY rowid")
        rows = cursor.fetchall()
        return [row[0] for row in rows]
    finally:
        connection.close()


def count_plan():
    connection = sqlite3.connect(file)
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM plan")
        return cursor.fetchone()[0]
    finally:
        connection.close()


def add_to_plan(place_id):
    connection = sqlite3.connect(file)
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT place_id FROM plan WHERE place_id = ?", (place_id,))
        if cursor.fetchone() is None:
            cursor.execute(
                "INSERT INTO plan (place_id) VALUES (?)",
                (place_id,),
            )
            connection.commit()
    finally:
        connection.close()


def remove_from_plan(place_id):
    connection = sqlite3.connect(file)
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM plan WHERE place_id = ?", (place_id,))
        connection.commit()
    finally:
        connection.close()

init_db()
