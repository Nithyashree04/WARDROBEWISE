
from itertools import combinations, product

# ============================================================
# WARDROBEWISE - SMART OUTFIT RECOMMENDATION ENGINE
# Improved outfit diversity with Dress outfit support.
#
# Clothing tuple structure:
# (id, name, category, colour, season, image_path, created_at)
# ============================================================


COLOUR_COMPATIBILITY = {
    "Black": [
        "White", "Grey", "Red", "Pink", "Blue", "Black",
        "Green", "Yellow", "Brown", "Beige", "Purple", "Orange"
    ],
    "White": [
        "Black", "Blue", "Red", "Green", "Grey", "Brown",
        "Pink", "Yellow", "Beige", "Purple", "Orange"
    ],
    "Blue": [
        "White", "Black", "Grey", "Beige", "Brown",
        "Pink", "Yellow", "Blue", "Orange"
    ],
    "Red": [
        "Black", "White", "Blue", "Grey", "Beige", "Brown", "Red"
    ],
    "Green": [
        "White", "Black", "Beige", "Brown", "Grey", "Yellow", "Green"
    ],
    "Yellow": [
        "Black", "White", "Blue", "Grey", "Brown", "Green", "Yellow"
    ],
    "Pink": [
        "White", "Black", "Grey", "Blue", "Beige", "Brown", "Pink"
    ],
    "Brown": [
        "White", "Beige", "Black", "Blue", "Green", "Pink", "Brown"
    ],
    "Grey": [
        "Black", "White", "Blue", "Red", "Pink", "Yellow",
        "Green", "Grey", "Purple"
    ],
    "Purple": [
        "White", "Black", "Grey", "Pink", "Beige", "Purple"
    ],
    "Orange": [
        "White", "Black", "Blue", "Brown", "Beige", "Orange"
    ],
    "Beige": [
        "Black", "White", "Blue", "Brown", "Green",
        "Pink", "Red", "Beige"
    ],
    "Other": [
        "Black", "White", "Grey", "Beige", "Brown", "Other"
    ]
}


# ------------------------------------------------------------
# 1. BASIC HELPERS
# ------------------------------------------------------------

def get_item_id(item):
    return item[0]


def get_item_name(item):
    return str(item[1])


def get_item_category(item):
    return str(item[2]).strip().lower()


def get_item_colour(item):
    return str(item[3]).strip().title()


def get_item_season(item):
    return str(item[4]).strip().title()


def normalize_category(category):

    category = (
        str(category)
        .strip()
        .lower()
        .replace("_", " ")
        .replace("-", " ")
    )

    aliases = {
        "topwear": "top",
        "tops": "top",
        "shirt": "top",
        "shirts": "top",
        "t shirt": "top",
        "tshirts": "top",
        "t shirts": "top",
        "blouse": "top",
        "blouses": "top",
        "kurta": "top",
        "kurtas": "top",

        "bottomwear": "bottom",
        "bottoms": "bottom",
        "trousers": "bottom",
        "pants": "bottom",
        "jeans": "bottom",
        "shorts": "bottom",
        "skirt": "bottom",
        "skirts": "bottom",

        "one piece": "dress",
        "onepiece": "dress",
        "dresses": "dress",
        "gown": "dress",
        "gowns": "dress",
        "jumpsuit": "dress",
        "jumpsuits": "dress",

        "shoes": "footwear",
        "sneakers": "footwear",
        "sandals": "footwear",
        "boots": "footwear",

        "jackets": "outerwear",
        "coat": "outerwear",
        "coats": "outerwear",

        "accessory": "accessories",
        "jewellery": "accessories",
        "jewelry": "accessories",
        "watches": "accessories",
        "bags": "accessories"
    }

    return aliases.get(category, category)


# ------------------------------------------------------------
# 2. SEASON AND COLOUR FILTERS
# ------------------------------------------------------------

def seasons_compatible(season1, season2):

    season1 = str(season1).strip().lower()
    season2 = str(season2).strip().lower()

    all_seasons = ["all season", "all seasons"]

    return (
        season1 == season2
        or season1 in all_seasons
        or season2 in all_seasons
    )


def filter_by_season(items, selected_season):

    if selected_season in [None, "All Season", "All Seasons"]:
        return list(items)

    return [
        item for item in items
        if seasons_compatible(item[4], selected_season)
    ]


def colours_compatible(colour1, colour2):

    colour1 = str(colour1).strip().title()
    colour2 = str(colour2).strip().title()

    if colour1 == colour2:
        return True

    if colour2 in COLOUR_COMPATIBILITY.get(colour1, []):
        return True

    return colour1 in COLOUR_COMPATIBILITY.get(colour2, [])


def filter_by_colour(items, preferred_colour):

    if not preferred_colour or preferred_colour == "Any Colour":
        return list(items)

    return [
        item for item in items
        if get_item_colour(item) == str(preferred_colour).title()
    ]


# ------------------------------------------------------------
# 3. OUTFIT SCORING
# ------------------------------------------------------------

def calculate_outfit_score(top, bottom):

    score = 0

    score += 60 if colours_compatible(top[3], bottom[3]) else 15
    score += 40 if seasons_compatible(top[4], bottom[4]) else -20

    return score


def calculate_colour_score(items):

    if len(items) < 2:
        return 100

    pairs = list(combinations(items, 2))

    compatible = sum(
        1 for first, second in pairs
        if colours_compatible(first[3], second[3])
    )

    return (
        (compatible / len(pairs)) * 100
        if pairs else 100
    )


def calculate_season_score(items):

    if len(items) < 2:
        return 100

    pairs = list(combinations(items, 2))

    compatible = sum(
        1 for first, second in pairs
        if seasons_compatible(first[4], second[4])
    )

    return (
        (compatible / len(pairs)) * 100
        if pairs else 100
    )


def calculate_completeness_score(items):

    categories = {
        normalize_category(item[2])
        for item in items
    }

    has_main_outfit = (
        "dress" in categories
        or ("top" in categories and "bottom" in categories)
    )

    score = 60 if has_main_outfit else 30

    if "footwear" in categories:
        score += 20

    if "outerwear" in categories:
        score += 15

    if "accessories" in categories:
        score += 5

    return min(score, 100)


# ------------------------------------------------------------
# 4. WEATHER SCORING
# ------------------------------------------------------------

def calculate_weather_score(items, weather):

    if not weather:
        return 100, ["Weather information not provided."]

    try:

        from weather_recommendations import analyse_weather

        analysis = analyse_weather(weather)

        suitable_seasons = [
            str(season).strip().lower()
            for season in analysis.get("suitable_seasons", [])
        ]

        score = 100
        reasons = []

        for item in items:

            item_season = str(item[4]).strip().lower()

            if (
                item_season in suitable_seasons
                or item_season in ["all season", "all seasons"]
            ):

                reasons.append(
                    f"{item[1]} is suitable for the current weather."
                )

            else:

                score -= 20

                reasons.append(
                    f"{item[1]} may not be ideal for the current weather."
                )

        return max(0, score), reasons

    except (KeyError, TypeError, ValueError, ImportError):

        return 75, [
            "Weather suitability could not be fully evaluated."
        ]


# ------------------------------------------------------------
# 5. COMPLETE OUTFIT SCORE
# ------------------------------------------------------------

def calculate_complete_outfit_score(items, weather=None):

    colour_score = calculate_colour_score(items)
    season_score = calculate_season_score(items)
    completeness_score = calculate_completeness_score(items)

    if weather:

        weather_score, weather_reasons = calculate_weather_score(
            items,
            weather
        )

        final_score = (
            colour_score * 0.40
            + season_score * 0.25
            + completeness_score * 0.20
            + weather_score * 0.15
        )

    else:

        weather_score = None
        weather_reasons = []

        final_score = (
            colour_score * 0.50
            + season_score * 0.30
            + completeness_score * 0.20
        )

    reasons = [
        f"Colour coordination: {colour_score:.1f}/100",
        f"Season compatibility: {season_score:.1f}/100",
        f"Outfit completeness: {completeness_score:.1f}/100"
    ]

    if weather:

        reasons.append(
            f"Weather suitability: {weather_score:.1f}/100"
        )

        reasons.extend(weather_reasons)

    return round(max(0, min(100, final_score)), 2), reasons


# ------------------------------------------------------------
# 6. OUTFIT DIVERSITY
# ------------------------------------------------------------

def calculate_similarity(outfit1, outfit2):

    ids1 = {
        get_item_id(item)
        for item in outfit1
    }

    ids2 = {
        get_item_id(item)
        for item in outfit2
    }

    if not ids1 or not ids2:
        return 0

    return (
        len(ids1.intersection(ids2))
        / len(ids1.union(ids2))
    )


def select_diverse_outfits(candidates, number):
    """
    Select outfits with stronger clothing-item diversity.

    First pass: prefer substantially different combinations.
    Second pass: relax the similarity threshold.
    Final pass: fill remaining slots with unique combinations.
    """

    selected = []
    selected_keys = set()

    number = max(1, int(number))

    # First pass: strongly diverse combinations.
    for candidate in candidates:

        if len(selected) >= number:
            break

        candidate_key = tuple(
            sorted(
                get_item_id(item)
                for item in candidate["items"]
            )
        )

        if candidate_key in selected_keys:
            continue

        if all(
            calculate_similarity(
                candidate["items"],
                existing["items"]
            ) < 0.50
            for existing in selected
        ):

            selected.append(candidate)
            selected_keys.add(candidate_key)

    # Second pass: allow moderate overlap.
    if len(selected) < number:

        for candidate in candidates:

            if len(selected) >= number:
                break

            candidate_key = tuple(
                sorted(
                    get_item_id(item)
                    for item in candidate["items"]
                )
            )

            if candidate_key in selected_keys:
                continue

            if all(
                calculate_similarity(
                    candidate["items"],
                    existing["items"]
                ) < 0.75
                for existing in selected
            ):

                selected.append(candidate)
                selected_keys.add(candidate_key)

    # Final pass: fill available slots with unique combinations.
    if len(selected) < number:

        for candidate in candidates:

            if len(selected) >= number:
                break

            candidate_key = tuple(
                sorted(
                    get_item_id(item)
                    for item in candidate["items"]
                )
            )

            if candidate_key not in selected_keys:

                selected.append(candidate)
                selected_keys.add(candidate_key)

    return selected


# ------------------------------------------------------------
# 7. CANDIDATE GENERATION HELPERS
# ------------------------------------------------------------

def _add_candidate(
    outfit,
    candidates,
    seen_outfits,
    weather,
    preferred_colour
):
    """Validate, score and add one unique outfit candidate."""

    if len(outfit) < 2:
        return

    outfit_key = tuple(
        sorted(get_item_id(item) for item in outfit)
    )

    if outfit_key in seen_outfits:
        return

    if not all(
        seasons_compatible(first[4], second[4])
        for first, second in combinations(outfit, 2)
    ):
        return

    seen_outfits.add(outfit_key)

    score, reasons = calculate_complete_outfit_score(
        outfit,
        weather
    )

    if preferred_colour and preferred_colour != "Any Colour":

        preferred = str(preferred_colour).title()

        if any(
            get_item_colour(item) == preferred
            for item in outfit
        ):

            score = min(100, score + 5)

            reasons.append(
                f"Matches your preferred colour: {preferred}."
            )

    candidates.append({
        "items": outfit,
        "score": round(score, 2),
        "reasons": reasons
    })


def _generate_variants(
    base_outfit,
    optional_groups,
    candidates,
    seen_outfits,
    weather,
    preferred_colour
):
    """Add base outfit, individual additions and complete combinations."""

    _add_candidate(
        base_outfit,
        candidates,
        seen_outfits,
        weather,
        preferred_colour
    )

    # Add each optional item individually.
    for group in optional_groups:

        for item in group:

            _add_candidate(
                base_outfit + [item],
                candidates,
                seen_outfits,
                weather,
                preferred_colour
            )

    # Add combinations using up to eight items per optional category.
    available_groups = [
        group[:8]
        for group in optional_groups
        if group
    ]

    if available_groups:

        for combination in product(*available_groups):

            _add_candidate(
                base_outfit + list(combination),
                candidates,
                seen_outfits,
                weather,
                preferred_colour
            )


# ------------------------------------------------------------
# 8. GENERATE SMART RECOMMENDATIONS
# ------------------------------------------------------------

def generate_recommendations(
    clothing_items,
    number=5,
    selected_season="All Season",
    preferred_colour="Any Colour",
    weather=None
):
    """
    Generate diverse outfit recommendations.

    Supported outfit structures:

    - Top + Bottom
    - Top + Bottom + optional footwear/outerwear/accessories
    - Dress + optional footwear/outerwear/accessories

    Returns the existing dictionary structure expected by app.py.
    """

    if not clothing_items:
        return []

    filtered_items = filter_by_season(
        clothing_items,
        selected_season
    )

    category_items = {
        "top": [],
        "bottom": [],
        "dress": [],
        "footwear": [],
        "outerwear": [],
        "accessories": []
    }

    for item in filtered_items:

        category = normalize_category(item[2])

        if category in category_items:
            category_items[category].append(item)

    tops = category_items["top"]
    bottoms = category_items["bottom"]
    dresses = category_items["dress"]

    footwear = category_items["footwear"]
    outerwear = category_items["outerwear"]
    accessories = category_items["accessories"]

    candidates = []
    seen_outfits = set()

    # A. Traditional top + bottom combinations.
    if tops and bottoms:

        optional_groups = [
            footwear,
            outerwear,
            accessories
        ]

        for top in tops:

            for bottom in bottoms:

                if not seasons_compatible(top[4], bottom[4]):
                    continue

                _generate_variants(
                    [top, bottom],
                    optional_groups,
                    candidates,
                    seen_outfits,
                    weather,
                    preferred_colour
                )

    # B. One-piece dress combinations.
    if dresses:

        optional_groups = [
            footwear,
            outerwear,
            accessories
        ]

        for dress in dresses:

            _generate_variants(
                [dress],
                optional_groups,
                candidates,
                seen_outfits,
                weather,
                preferred_colour
            )

    # Sort by compatibility score.
    candidates.sort(
        key=lambda candidate: candidate["score"],
        reverse=True
    )

    # Return diverse recommendations.
    return select_diverse_outfits(
        candidates,
        max(1, int(number))
    )
