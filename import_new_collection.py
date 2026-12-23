
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "wardrobe.db"
COLLECTION_DIR = BASE_DIR / "assets" / "new_collection"

# Image name, database category, colour
ITEMS = [
    ("floral_sundress.jpg", "Dress", "Floral"),
    ("black_midi_dress.jpg", "Dress", "Black"),
    ("pink_summer_dress.jpg", "Dress", "Pink"),
    ("blue_denim_dress.jpg", "Dress", "Blue"),
    ("green_wrap_dress.jpg", "Dress", "Green"),

    ("black_puff_sleeve_top.jpg", "Top", "Black"),
    ("pink_tshirt.jpg", "Top", "Pink"),
    ("sage_green_blouse.jpg", "Top", "Sage Green"),
    ("striped_polo_top.jpg", "Top", "Striped"),
    ("white_button_shirt.jpg", "Top", "White"),

    ("cream_embroidered_kurta.jpg", "Top", "Cream"),
    ("maroon_embroidered_kurta.jpg", "Top", "Maroon"),
    ("pink_ethnic_suit.jpg", "Top", "Pink"),
    ("teal_embroidered_dress.jpg", "Top", "Teal"),
    ("yellow_printed_kurta.jpg", "Top", "Yellow"),

    ("black_pleated_skirt.jpg", "Bottom", "Black"),
    ("black_trousers.jpg", "Bottom", "Black"),
    ("blue_straight_jeans.jpg", "Bottom", "Blue"),
    ("cream_wide_leg_trousers.jpg", "Bottom", "Cream"),
    ("denim_shorts.jpg", "Bottom", "Blue"),

    ("beige_ballet_flats.jpg", "Footwear", "Beige"),
    ("black_ankle_boots.jpg", "Footwear", "Black"),
    ("black_block_heel_sandals.jpg", "Footwear", "Black"),
    ("white_lilac_sneakers.jpg", "Footwear", "White and Lilac"),
    ("white_pink_sneakers.jpg", "Footwear", "White and Pink"),

    ("black_sunglasses.jpg", "Accessories", "Black"),
    ("cream_shoulder_bag.jpg", "Accessories", "Cream"),
    ("pearl_bow_earrings.jpg", "Accessories", "Pearl"),
    ("pink_hair_scrunchie.jpg", "Accessories", "Pink"),
    ("rose_gold_watch.jpg", "Accessories", "Rose Gold"),
]

FOLDER_MAP = {
    "Dress": "Dresses",
    "Top": None,
    "Bottom": "Bottom_Wear",
    "Footwear": "Footwear",
    "Accessories": "Accessories",
}

def get_folder(category, filename):
    if category == "Top":
        if filename in {
            "cream_embroidered_kurta.jpg",
            "maroon_embroidered_kurta.jpg",
            "pink_ethnic_suit.jpg",
            "teal_embroidered_dress.jpg",
            "yellow_printed_kurta.jpg",
        }:
            return "Ethnic_Wear"
        return "Tops_Shirts"

    return FOLDER_MAP[category]


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError("wardrobe.db was not found.")

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        # Confirm the expected table exists.
        cursor.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name='clothing'"
        )
        if cursor.fetchone() is None:
            raise RuntimeError("The clothing table does not exist.")

        before = cursor.execute(
            "SELECT COUNT(*) FROM clothing"
        ).fetchone()[0]

        added = 0
        skipped = 0
        missing = []

        for filename, category, color in ITEMS:
            folder = get_folder(category, filename)
            image_file = COLLECTION_DIR / folder / filename

            if not image_file.is_file():
                missing.append(str(image_file))
                continue

            relative_path = (
                Path("assets") / "new_collection" / folder / filename
            ).as_posix()

            existing = cursor.execute(
                "SELECT id FROM clothing WHERE image_path = ?",
                (relative_path,)
            ).fetchone()

            if existing:
                skipped += 1
                continue

            name = Path(filename).stem.replace("_", " ").title()

            cursor.execute("""
                INSERT INTO clothing
                (name, category, color, season, image_path)
                VALUES (?, ?, ?, ?, ?)
            """, (
                name,
                category,
                color,
                "All Season",
                relative_path
            ))

            added += 1

        if missing:
            conn.rollback()
            print("IMPORT CANCELLED: Some image files are missing.")
            for path in missing:
                print("MISSING:", path)
            return

        conn.commit()

        after = cursor.execute(
            "SELECT COUNT(*) FROM clothing"
        ).fetchone()[0]

        print("\nIMPORT COMPLETED")
        print("Original records:", before)
        print("New records added:", added)
        print("Already registered:", skipped)
        print("Final records:", after)

        print("\nNew collection by category:")
        for row in cursor.execute("""
            SELECT category, COUNT(*)
            FROM clothing
            WHERE image_path LIKE 'assets/new_collection/%'
            GROUP BY category
            ORDER BY category
        """).fetchall():
            print(row)

    finally:
        conn.close()


if __name__ == "__main__":
    main()
