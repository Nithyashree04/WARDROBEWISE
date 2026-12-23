
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "wardrobe.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Clothing table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clothing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            color TEXT NOT NULL,
            season TEXT,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Saved outfits table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS outfits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            outfit_name TEXT NOT NULL,
            clothing_ids TEXT NOT NULL,
            explanation TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def add_clothing(name, category, color, season, image_path=None):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO clothing
        (name, category, color, season, image_path)
        VALUES (?, ?, ?, ?, ?)
    """, (name, category, color, season, image_path))

    conn.commit()
    conn.close()


def get_all_clothing():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM clothing ORDER BY id DESC")

    records = cursor.fetchall()

    conn.close()

    return records


def delete_clothing(item_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM clothing WHERE id = ?",
        (item_id,)
    )

    conn.commit()
    conn.close()


# Initialise database
create_tables()

def update_clothing(item_id, name, category, color, season, image_path=None):

    conn = get_connection()
    cursor = conn.cursor()

    if image_path is None:
        cursor.execute("""
            UPDATE clothing
            SET name = ?, category = ?, color = ?, season = ?
            WHERE id = ?
        """, (name, category, color, season, item_id))

    else:
        cursor.execute("""
            UPDATE clothing
            SET name = ?, category = ?, color = ?,
                season = ?, image_path = ?
            WHERE id = ?
        """, (name, category, color, season, image_path, item_id))

    conn.commit()
    conn.close()
def create_outfit_plans_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS outfit_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_date TEXT NOT NULL,
            outfit_name TEXT NOT NULL,
            clothing_ids TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


create_outfit_plans_table()
def save_outfit_plan(plan_date, outfit_name, clothing_ids):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO outfit_plans
        (plan_date, outfit_name, clothing_ids)
        VALUES (?, ?, ?)
    """, (plan_date, outfit_name, clothing_ids))

    conn.commit()
    conn.close()


def get_all_outfit_plans():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, plan_date, outfit_name, clothing_ids
        FROM outfit_plans
        ORDER BY plan_date ASC
    """)

    plans = cursor.fetchall()

    conn.close()

    return plans