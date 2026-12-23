
def analyse_weather(weather):

    temperature = weather["temperature"]
    rain = weather["rain"]
    precipitation = weather["precipitation"]
    code = weather["weather_code"]

    rainy_codes = [
        51, 53, 55,
        61, 63, 65,
        80, 81, 82,
        95, 96, 99
    ]

    if code in rainy_codes or rain > 0 or precipitation > 0:

        season = "Monsoon"

        suitable_seasons = [
            "Monsoon",
            "All Season",
            "Winter"
        ]

        advice = "Rainy conditions detected. Choose comfortable rain-friendly clothing."

    elif temperature >= 30:

        season = "Summer"

        suitable_seasons = [
            "Summer",
            "All Season"
        ]

        advice = "Warm weather detected. Lightweight clothing is recommended."

    elif temperature <= 18:

        season = "Winter"

        suitable_seasons = [
            "Winter",
            "All Season"
        ]

        advice = "Cool weather detected. Warmer clothing may be suitable."

    else:

        season = "All Season"

        suitable_seasons = [
            "All Season",
            "Summer",
            "Monsoon"
        ]

        advice = "Moderate weather detected. Comfortable everyday clothing is suitable."

    return {
        "season": season,
        "suitable_seasons": suitable_seasons,
        "advice": advice
    }


def get_weather_suitable_clothing(clothing_items, weather):

    analysis = analyse_weather(weather)

    suitable_seasons = analysis["suitable_seasons"]

    suitable_items = [
        item for item in clothing_items
        if item[4] in suitable_seasons
    ]

    return analysis, suitable_items
