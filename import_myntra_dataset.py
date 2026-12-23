
import sqlite3
from pathlib import Path
from collections import Counter

import pandas as pd
from PIL import Image

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "fashion_dataset"

CSV_PATH = DATASET_DIR / "images" / "styles.csv"
SOURCE_IMAGES = DATASET_DIR / "images"

DB_PATH = BASE_DIR / "wardrobe.db"

DESTINATION = BASE_DIR / "assets" / "dataset_clothes"
DESTINATION.mkdir(parents=True, exist_ok=True)

MAX_ITEMS = 200

# ==========================================
# 2. CLOTHING CATEGORY MAPPING
# ==========================================

OUTERWEAR_TYPES = {
    "Jackets",
    "Sweaters",
    "Sweatshirts",
    "Blazers",
    "Coats",
    "Waistcoat"
}

def get_category(row):

    master = str(row["masterCategory"]).strip()
    sub = str(row["subCategory"]).strip()
    article = str(row["articleType"]).strip()

    if master == "Footwear":
        return "Footwear"

    if sub == "Topwear":
        return "Top"

    if sub == "Bottomwear":
        return "Bottom"

    if article in OUTERWEAR_TYPES:
        return "Outerwear"

    if sub in {"Dress", "Dresses"} or article in {
        "Dresses", "Dress"
    }:
        return "Dress"

    return None


# ==========================================
# 3. VERIFY DATASET
# ==========================================

print("\n===================================")
print("WARDROBEWISE - MYNTRA IMPORTER")
print("===================================")

if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"CSV file not found: {CSV_PATH}"
    )

if not SOURCE_IMAGES.exists():
    raise FileNotFoundError(
        f"Images folder not found: {SOURCE_IMAGES}"
    )

print("\nDataset files verified!")

# ==========================================
# 4. READ CSV
# ==========================================

print("\nReading clothing information...")

df = pd.read_csv(
    CSV_PATH,
    encoding="latin1",
    engine="python",
    on_bad_lines="warn"
)

id_column = df.columns[0]

required_columns = [
    "gender",
    "masterCategory",
    "subCategory",
    "articleType",
    "baseColour",
    "season",
    "productDisplayName"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing CSV columns: {missing_columns}"
    )

df["gender"] = df["gender"].astype(str).str.strip()

# Women's clothing only
df = df[df["gender"] == "Women"].copy()

# Identify clothing categories
df["category"] = df.apply(
    get_category,
    axis=1
)

df = df[df["category"].notna()].copy()

# Shuffle for variety
df = df.sample(
    frac=1,
    random_state=42
)

df = df.head(MAX_ITEMS)

print("Selected women's products:", len(df))

# ==========================================
# 5. DATABASE CONNECTION
# ==========================================

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

added = 0
skipped = 0
missing_images = 0
failed_images = 0

category_counts = Counter()
season_counts = Counter()

# ==========================================
# 6. IMPORT CLOTHING AND IMAGES
# ==========================================

for _, row in df.iterrows():

    product_id = str(row[id_column]).strip()

    if product_id.endswith(".0"):
        product_id = product_id[:-2]

    source_image = (
        SOURCE_IMAGES / f"{product_id}.jpg"
    )

    if not source_image.exists():
        missing_images += 1
        continue

    product_name = str(
        row["productDisplayName"]
    ).strip()

    if not product_name or product_name.lower() == "nan":
        product_name = f"Women's Clothing {product_id}"

    name = f"[Women] {product_name}"

    category = row["category"]

    colour = str(row["baseColour"]).strip()

    if colour.lower() == "nan":
        colour = "Unknown"

    season = str(row["season"]).strip()

    if season.lower() in {"nan", "none", ""}:
        season = "All Season"

    # Convert dataset seasons to project seasons
    if season == "Fall":
        season = "Winter"

    # Check duplicate names
    cursor.execute(
        "SELECT id FROM clothing WHERE name = ?",
        (name,)
    )

    if cursor.fetchone():
        skipped += 1
        continue

    destination_image = (
        DESTINATION / f"women_{product_id}.jpg"
    )

    # Process and save image
    try:

        with Image.open(source_image) as img:

            img = img.convert("RGB")

            img.thumbnail((500, 650))

            img.save(
                destination_image,
                "JPEG",
                quality=82,
                optimize=True
            )

        # Save to existing clothing table
        cursor.execute(
            """
            INSERT INTO clothing
            (
                name,
                category,
                color,
                season,
                image_path
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                category,
                colour,
                season,
                str(destination_image)
            )
        )

        added += 1

        category_counts[category] += 1
        season_counts[season] += 1

    except Exception as error:

        failed_images += 1

        print(
            f"Image skipped: {product_id} - {error}"
        )

        if destination_image.exists():
            destination_image.unlink()

# ==========================================
# 7. SAVE DATABASE
# ==========================================

conn.commit()

cursor.execute(
    "SELECT COUNT(*) FROM clothing"
)

total_items = cursor.fetchone()[0]

conn.close()

# ==========================================
# 8. IMPORT REPORT
# ==========================================

print("\n===================================")
print("MYNTRA IMPORT COMPLETED!")
print("===================================")

print("New items imported:", added)
print("Duplicate items skipped:", skipped)
print("Missing images:", missing_images)
print("Failed images:", failed_images)

print("\nCATEGORY-WISE IMPORT")

for category, count in category_counts.items():
    print(f"{category}: {count}")

print("\nSEASON-WISE IMPORT")

for season, count in season_counts.items():
    print(f"{season}: {count}")

print("\nTOTAL CLOTHING IN DATABASE:", total_items)

print("\nIMAGE LOCATION:")
print(DESTINATION)

print("\nExisting wardrobe records preserved!")

print("===================================")
