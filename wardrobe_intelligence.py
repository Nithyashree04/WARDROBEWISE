
from collections import Counter


# ==========================================
# WARDROBE INTELLIGENCE
# ==========================================

def analyse_wardrobe(clothing_items):

    if not clothing_items:

        return {
            "total_items": 0,
            "unique_colours": 0,
            "unique_categories": 0,
            "possible_outfits": 0,
            "category_counts": {},
            "colour_counts": {},
            "season_counts": {},
            "missing_categories": [],
            "suggestions": [
                "Start building your wardrobe by adding clothing items."
            ]
        }

    # --------------------------------------
    # Extract wardrobe information
    # --------------------------------------

    categories = [
        item[2] for item in clothing_items
    ]

    colours = [
        item[3] for item in clothing_items
    ]

    seasons = [
        item[4] for item in clothing_items
        if item[4]
    ]

    # --------------------------------------
    # Count categories, colours and seasons
    # --------------------------------------

    category_counts = dict(
        Counter(categories)
    )

    colour_counts = dict(
        Counter(colours)
    )

    season_counts = dict(
        Counter(seasons)
    )

    # --------------------------------------
    # Calculate outfit potential
    # --------------------------------------

    top_count = category_counts.get("Top", 0)

    bottom_count = category_counts.get("Bottom", 0)

    possible_outfits = top_count * bottom_count

    # --------------------------------------
    # Identify missing categories
    # --------------------------------------

    all_categories = [
        "Top",
        "Bottom",
        "Outerwear",
        "Footwear",
        "Accessories"
    ]

    missing_categories = [
        category
        for category in all_categories
        if category_counts.get(category, 0) == 0
    ]

    # --------------------------------------
    # Generate suggestions
    # --------------------------------------

    suggestions = []

    if top_count == 0:
        suggestions.append(
            "Add tops to start creating outfit combinations."
        )

    if bottom_count == 0:
        suggestions.append(
            "Add bottoms to increase outfit possibilities."
        )

    if possible_outfits > 0:
        suggestions.append(
            f"Your wardrobe has {possible_outfits} possible "
            "Top-Bottom combinations."
        )

    if len(colour_counts) < 3:
        suggestions.append(
            "Explore more colour variety in your wardrobe."
        )

    if not category_counts.get("Footwear", 0):
        suggestions.append(
            "Your wardrobe currently has no footwear items."
        )

    if not category_counts.get("Outerwear", 0):
        suggestions.append(
            "Consider adding outerwear for more outfit combinations."
        )

    if not suggestions:
        suggestions.append(
            "Your wardrobe has a good range of clothing categories!"
        )

    # --------------------------------------
    # Return analysis
    # --------------------------------------

    return {

        "total_items": len(clothing_items),

        "unique_colours": len(colour_counts),

        "unique_categories": len(category_counts),

        "possible_outfits": possible_outfits,

        "category_counts": category_counts,

        "colour_counts": colour_counts,

        "season_counts": season_counts,

        "missing_categories": missing_categories,

        "suggestions": suggestions

    }


# ==========================================
# PRINT WARDROBE REPORT
# ==========================================

if __name__ == "__main__":

    from database import get_all_clothing

    items = get_all_clothing()

    report = analyse_wardrobe(items)

    print("\n========== WARDROBE INTELLIGENCE ==========")

    print("Total Items:", report["total_items"])

    print("Unique Colours:", report["unique_colours"])

    print("Unique Categories:", report["unique_categories"])

    print("Possible Outfits:", report["possible_outfits"])

    print("\nCATEGORY DISTRIBUTION")

    for category, count in report["category_counts"].items():
        print(category, ":", count)

    print("\nCOLOUR DISTRIBUTION")

    for colour, count in report["colour_counts"].items():
        print(colour, ":", count)

    print("\nSEASON DISTRIBUTION")

    for season, count in report["season_counts"].items():
        print(season, ":", count)

    print("\nMISSING CATEGORIES")

    print(report["missing_categories"])

    print("\nSMART SUGGESTIONS")

    for suggestion in report["suggestions"]:
        print("-", suggestion)

    print("\n========== ANALYSIS COMPLETED ==========")
