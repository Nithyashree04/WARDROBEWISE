
import streamlit as st
import sqlite3
import json
import uuid
import pandas as pd
import plotly.express as px
from three_d_boutique import show_3d_boutique
from pathlib import Path
from datetime import date
from image_paths import resolve_image_path


from database import (
    DB_PATH,
    get_all_clothing,
    add_clothing,
    delete_clothing,
    update_clothing,
    save_outfit_plan,
    get_all_outfit_plans
)

from recommendations import generate_recommendations
from outfit_preview import create_outfit_preview
from wardrobe_intelligence import analyse_wardrobe

from weather_service import get_weather

from weather_recommendations import (
    analyse_weather,
    get_weather_suitable_clothing
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="WARDROBEWISE",
    page_icon="👗",
    layout="wide",
    initial_sidebar_state="expanded"
)




# =====================================================
# CUSTOM CSS — DARK LUXURY FASHION THEME
# =====================================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: #171719;
    color: #F5F0E7;
}

/* Main content */
.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #202023;
    border-right: 1px solid #48403A;
}

section[data-testid="stSidebar"] > div {
    padding-top: 2rem;
}

/* Typography */
h1, h2, h3 {
    color: #D9BD83 !important;
    font-family: Georgia, "Times New Roman", serif;
    letter-spacing: 0.3px;
}

h1 {
    font-size: 2.5rem !important;
}

h2 {
    font-size: 1.8rem !important;
}

/* General text */
.stMarkdown, p, label {
    color: #E5DED2;
}

/* Sidebar typography */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #D9BD83 !important;
}

/* Navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 9px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: #29282A;
    border: 1px solid #48403A;
    border-radius: 10px;
    padding: 10px 13px;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #40352E;
    border-color: #D9BD83;
}

/* Buttons */
.stButton button,
.stDownloadButton button {
    background: #D9BD83;
    color: #171719;
    border: 1px solid #D9BD83;
    border-radius: 9px;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #F0D9A8;
    color: #171719;
    border-color: #F0D9A8;
    transform: translateY(-2px);
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: #252427;
    border: 1px solid #514638;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(0, 0, 0, 0.18);
}

div[data-testid="stMetricLabel"] {
    color: #C5B99F;
}

div[data-testid="stMetricValue"] {
    color: #D9BD83;
}

/* Form inputs */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #29282A;
    color: #F5F0E7;
    border: 1px solid #514638;
    border-radius: 9px;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: #29282A;
    color: #F5F0E7;
    border-color: #514638;
    border-radius: 9px;
}

/* Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #222124;
    border-color: #514638;
    border-radius: 14px;
}

/* Dividers */
hr {
    border-color: #48403A;
}

/* Images */
.stImage img {
    border-radius: 12px;
}

/* Dataframes */
div[data-testid="stDataFrame"] {
    border: 1px solid #514638;
    border-radius: 12px;
    overflow: hidden;
}

/* Heading anchor icons */
[data-testid="stHeaderActionElements"],
.st-emotion-cache-1ob0h8a,
h1 a, h2 a, h3 a {
    display: none !important;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-thumb {
    background: #A88D59;
    border-radius: 10px;
}

::-webkit-scrollbar-track {
    background: #171719;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# CONSTANTS
# =====================================================

CATEGORIES = [
    "Top",
    "Bottom",
    "Dress",
    "Outerwear",
    "Footwear",
    "Accessories"
]

COLOURS = [
    "Black",
    "White",
    "Blue",
    "Red",
    "Green",
    "Yellow",
    "Pink",
    "Brown",
    "Grey",
    "Purple",
    "Orange",
    "Beige",
    "Other"
]

SEASONS = [
    "Summer",
    "Winter",
    "Monsoon",
    "All Season"
]

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "assets" / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# DATABASE HELPERS
# =====================================================

def get_saved_outfits():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, outfit_name, clothing_ids, explanation
        FROM outfits
        ORDER BY id DESC
    """)

    outfits = cursor.fetchall()

    conn.close()

    return outfits


def save_outfit_to_database(outfit_name, items, explanation):

    clothing_ids = [item[0] for item in items]

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO outfits
        (outfit_name, clothing_ids, explanation)
        VALUES (?, ?, ?)
    """, (
        outfit_name,
        json.dumps(clothing_ids),
        explanation
    ))

    conn.commit()
    conn.close()


def get_saved_outfit_count():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM outfits")

    count = cursor.fetchone()[0]

    conn.close()

    return count


def delete_saved_outfit(outfit_id):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM outfits WHERE id = ?",
        (outfit_id,)
    )

    conn.commit()
    conn.close()


def delete_outfit_plan(plan_id):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM outfit_plans WHERE id = ?",
        (plan_id,)
    )

    conn.commit()
    conn.close()


def get_clothing_by_ids(clothing_ids):

    all_items = get_all_clothing()

    id_set = set(clothing_ids)

    return [
        item for item in all_items
        if item[0] in id_set
    ]


# =====================================================
# IMAGE HELPERS
# =====================================================

def get_image_path(item):

    if len(item) > 5 and item[5]:
        return resolve_image_path(item[5])

    return None


def display_clothing_image(item, width="stretch"):

    image_path = get_image_path(item)

    if image_path:

        st.image(
            image_path,
            width=width
        )

    else:

        st.info("No image available")


def save_uploaded_image(uploaded_image):

    if uploaded_image is None:
        return None

    extension = Path(uploaded_image.name).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png", ".webp"]:

        st.error("Please upload a JPG, JPEG, PNG or WEBP image.")

        return None

    filename = f"{uuid.uuid4().hex}{extension}"

    save_path = UPLOAD_DIR / filename

    with open(save_path, "wb") as file:

        file.write(uploaded_image.getbuffer())

    return str(save_path)


# =====================================================
# SESSION STATE
# =====================================================

if "recommendations" not in st.session_state:

    st.session_state.recommendations = []

if "recommendation_filters" not in st.session_state:

    st.session_state.recommendation_filters = None

if "weather_result" not in st.session_state:

    st.session_state.weather_result = None

if "weather_city" not in st.session_state:

    st.session_state.weather_city = "Bengaluru"


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("WARDROBEWISE")

st.sidebar.caption("Your Smart Digital Wardrobe")

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Add Clothing",
        "Outfit Studio",
        "Saved Outfits",
        "Smart Outfit Calendar",
        "Weather Outfit Suggestions",
        "Analytics",
        "Wardrobe Intelligence",
        "3D Smart Wardrobe"

    ]
)

st.sidebar.divider()



# =====================================================
# LOAD DATA
# =====================================================

clothing_items = get_all_clothing()

saved_outfits = get_saved_outfits()


# =====================================================
# HOME
# =====================================================

if page == "Home":

    st.title("Welcome to WARDROBEWISE")

    st.divider()

    total_items = len(clothing_items)

    total_outfits = get_saved_outfit_count()

    total_categories = len(
        set(item[2] for item in clothing_items)
    )

    total_colours = len(
        set(item[3] for item in clothing_items)
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Wardrobe Items", total_items)

    col2.metric("Saved Outfits", total_outfits)

    col3.metric("Categories", total_categories)

    col4.metric("Unique Colours", total_colours)

    st.divider()

    st.subheader("Your Wardrobe Overview")

    if clothing_items:

        recent_items = clothing_items[-4:]

        cols = st.columns(2)

        for index, item in enumerate(recent_items):

            with cols[index % 2]:

                display_clothing_image(item)

                st.markdown(f"**{item[1]}**")

                st.caption(
                    f"{item[2]} | {item[3]}"
                )

    else:

        st.info(
            "Your wardrobe is empty. "
            "Start by adding your first clothing item!"
        )

    st.divider()

    st.subheader("Explore WARDROBEWISE")

    st.markdown("""
    - 👚 My Wardrobe: Manage clothing.
    - ➕ Add Clothing: Upload clothing items.
    - ✨ Outfit Studio: Generate smart combinations.
    - 💾 Saved Outfits: View saved combinations.
    - 📅 Smart Outfit Calendar: Plan outfits.
    - 🌦️ Weather Outfit Suggestions: Get weather-aware clothing recommendations.
    - 📊 Analytics: Explore wardrobe statistics.
    - 🧠 Wardrobe Intelligence: Get wardrobe insights.
    """)


# =====================================================
# 3D SMART WARDROBE
# =====================================================

elif page == "3D Smart Wardrobe":
    show_3d_boutique(clothing_items)


# =====================================================
# ADD CLOTHING
# =====================================================

elif page == "Add Clothing":

    st.title("➕ Add Clothing")

    st.write(
        "Add new clothing items to your digital wardrobe."
    )

    with st.form("add_clothing_form"):

        name = st.text_input(
            "Clothing Name",
            placeholder="Example: Blue Denim Jacket"
        )

        category = st.selectbox(
            "Category",
            CATEGORIES
        )

        colour = st.selectbox(
            "Colour",
            COLOURS
        )

        season = st.selectbox(
            "Season",
            SEASONS
        )

        uploaded_image = st.file_uploader(
            "Upload Clothing Image",
            type=["jpg", "jpeg", "png", "webp"]
        )

        submitted = st.form_submit_button(
            "Add to My Wardrobe"
        )

        if submitted:

            if not name.strip():

                st.error("Please enter a clothing name.")

            else:

                image_path = save_uploaded_image(
                    uploaded_image
                )

                add_clothing(
                    name,
                    category,
                    colour,
                    season,
                    image_path
                )

                st.success(
                    f"{name} added successfully!"
                )

                st.rerun()



# =====================================================
# OUTFIT STUDIO
# =====================================================

elif page == "Outfit Studio":

    st.title("✨ Smart Outfit Studio")

    st.write(
        "Generate personalised outfits using colour, "
        "season and live weather intelligence."
    )

    st.divider()

    # Independent Outfit Studio weather state
    if "outfit_studio_weather" not in st.session_state:
        st.session_state.outfit_studio_weather = None

    # City input
    st.subheader("🌍 Your City & Current Weather")

    city = st.text_input(
        "Enter your city",
        placeholder="Example: Bengaluru",
        key="outfit_studio_city"
    )

    if st.button(
        "🌤️ Check Weather",
        use_container_width=True,
        key="outfit_studio_weather_button"
    ):

        if not city.strip():

            st.warning("Please enter a city name.")

            st.session_state.outfit_studio_weather = None

        else:

            with st.spinner("Fetching current weather..."):

                weather, error = get_weather(city.strip())

            if error:

                st.error(error)

                st.session_state.outfit_studio_weather = None

            else:

                st.session_state.outfit_studio_weather = weather

                st.success(
                    f"Weather successfully loaded for "
                    f"{weather['city']}, {weather['country']}!"
                )

    weather = st.session_state.outfit_studio_weather

    # Display weather information
    if weather:

        analysis = analyse_weather(weather)

        st.markdown(
            f"### 📍 {weather['city']}, {weather['country']}"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Temperature",
            f"{weather['temperature']} °C"
        )

        col2.metric(
            "Feels Like",
            f"{weather['feels_like']} °C"
        )

        col3.metric(
            "Humidity",
            f"{weather['humidity']}%"
        )

        col4.metric(
            "Wind Speed",
            f"{weather['wind_speed']} km/h"
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Rain",
            f"{weather['rain']} mm"
        )

        col2.metric(
            "Weather Condition",
            weather["condition"]
        )

        st.info(
            f"🧠 Weather Intelligence: {analysis['advice']}"
        )

        st.success(
            f"Detected Season: {analysis['season']}"
        )

    st.divider()

    # Check wardrobe
    if len(clothing_items) < 2:

        st.warning(
            "Add more clothing items to generate smart outfits."
        )

    else:

        st.subheader("🎨 Outfit Preferences")

        col1, col2 = st.columns(2)

        with col1:

            season_options = [
                "Automatic (Current Weather)"
            ] + SEASONS

            selected_season = st.selectbox(
                "Select Season",
                season_options,
                key="outfit_studio_season"
            )

        with col2:

            preferred_colour = st.selectbox(
                "Preferred Colour",
                ["Any Colour"] + COLOURS,
                key="outfit_studio_colour"
            )

        number = st.slider(
            "Number of Outfit Recommendations",
            min_value=1,
            max_value=10,
            value=5,
            key="outfit_studio_number"
        )

        # Generate outfits
        if st.button(
            "✨ Generate Smart Outfits",
            use_container_width=True,
            type="primary"
        ):

            if (
                selected_season == "Automatic (Current Weather)"
                and not weather
            ):

                st.warning(
                    "Please enter your city and check the weather "
                    "before using automatic season selection."
                )

            else:

                if selected_season == "Automatic (Current Weather)":

                    final_season = analyse_weather(
                        weather
                    )["season"]

                else:

                    final_season = selected_season

                with st.spinner(
                    "Creating your personalised outfits..."
                ):

                    recommendations = generate_recommendations(
                        clothing_items,
                        number=number,
                        selected_season=final_season,
                        preferred_colour=preferred_colour,
                        weather=weather
                    )

                st.session_state.recommendations = recommendations

                st.session_state.recommendation_filters = (
                    final_season,
                    preferred_colour,
                    number
                )

        # Display recommendations
        recommendations = st.session_state.recommendations

        if recommendations:

            st.divider()

            st.subheader("👗 Your Smart Outfit Recommendations")

            st.success(
                f"{len(recommendations)} unique outfit "
                f"recommendation(s) generated!"
            )

            for index, outfit in enumerate(recommendations):

                items = outfit["items"]

                with st.container(border=True):

                    st.subheader(
                        f"✨ Outfit {index + 1}"
                    )

                    st.metric(
                        "Compatibility Score",
                        f"{outfit['score']}%"
                    )

                    # Display every clothing photograph
                    image_cols = st.columns(
                        min(len(items), 4)
                    )

                    for item_index, item in enumerate(items):

                        with image_cols[
                            item_index % len(image_cols)
                        ]:

                            display_clothing_image(item)

                            st.markdown(
                                f"**{item[1]}**"
                            )

                            st.caption(
                                f"Category: {item[2]}"
                            )

                            st.caption(
                                f"Colour: {item[3]}"
                            )

                            st.caption(
                                f"Season: {item[4]}"
                            )

                    st.divider()

                    st.markdown(
                        "**🧠 Why this outfit works:**"
                    )

                    for reason in outfit["reasons"]:

                        st.write(f"✓ {reason}")

                    # Generate outfit preview
                    preview = create_outfit_preview(
                        items,
                        outfit_name=(
                            f"WARDROBEWISE Outfit {index + 1}"
                        ),
                        score=outfit["score"]
                    )

                    st.image(
                        preview,
                        caption="Generated Outfit Preview",
                        width="stretch"
                    )

                    # Download preview
                    st.download_button(
                        "⬇️ Download Outfit Preview",
                        data=preview.getvalue(),
                        file_name=(
                            f"wardrobewise_outfit_{index + 1}.png"
                        ),
                        mime="image/png",
                        key=f"download_outfit_{index}"
                    )

                    # Save outfit
                    if st.button(
                        "💾 Save This Outfit",
                        key=f"save_outfit_{index}"
                    ):

                        save_outfit_to_database(
                            f"WARDROBEWISE Outfit {index + 1}",
                            items,
                            "; ".join(outfit["reasons"])
                        )

                        st.success(
                            "Outfit saved successfully!"
                        )

                        st.rerun()

        elif st.session_state.recommendation_filters is not None:

            st.info(
                "No suitable outfit combinations found. "
                "Try changing your filters or adding more clothing."
            )



# =====================================================
# SAVED OUTFITS
# =====================================================

elif page == "Saved Outfits":

    st.title("💾 Saved Outfits")

    st.write(
        "Your collection of saved outfit combinations."
    )

    saved_outfits = get_saved_outfits()

    if not saved_outfits:

        st.info(
            "No saved outfits yet. Generate and save an outfit "
            "in Outfit Studio."
        )

    else:

        for outfit in saved_outfits:

            outfit_id = outfit[0]

            outfit_name = outfit[1]

            try:

                clothing_ids = json.loads(outfit[2])

            except (json.JSONDecodeError, TypeError):

                clothing_ids = []

            explanation = outfit[3]

            outfit_items = get_clothing_by_ids(clothing_ids)

            with st.container(border=True):

                st.subheader(outfit_name)

                cols = st.columns(
                    min(len(outfit_items), 4)
                    if outfit_items else 1
                )

                for index, item in enumerate(outfit_items):

                    with cols[index % len(cols)]:

                        display_clothing_image(item)

                        st.caption(item[1])

                if explanation:

                    st.write("**Outfit Explanation:**")

                    st.write(explanation)

                if st.button(
                    "🗑️ Delete Outfit",
                    key=f"delete_saved_{outfit_id}"
                ):

                    delete_saved_outfit(outfit_id)

                    st.success("Saved outfit deleted.")

                    st.rerun()


# =====================================================
# SMART OUTFIT CALENDAR
# =====================================================

elif page == "Smart Outfit Calendar":

    st.title("📅 Smart Outfit Calendar")

    st.write(
        "Plan your outfits in advance and organise "
        "what you want to wear on different dates."
    )

    st.divider()

    saved_outfits = get_saved_outfits()

    if not saved_outfits:

        st.warning(
            "Save an outfit in Outfit Studio before scheduling it."
        )

    else:

        st.subheader("➕ Schedule an Outfit")

        outfit_options = {}

        for outfit in saved_outfits:

            outfit_options[
                f"{outfit[1]} (ID: {outfit[0]})"
            ] = outfit

        with st.form("outfit_calendar_form"):

            selected_date = st.date_input(
                "Choose a Date",
                value=date.today(),
                min_value=date.today()
            )

            selected_outfit_label = st.selectbox(
                "Choose a Saved Outfit",
                list(outfit_options.keys())
            )

            schedule_button = st.form_submit_button(
                "📅 Add to Calendar"
            )

            if schedule_button:

                selected_outfit = outfit_options[
                    selected_outfit_label
                ]

                save_outfit_plan(
                    selected_date.isoformat(),
                    selected_outfit[1],
                    selected_outfit[2]
                )

                st.success(
                    f"{selected_outfit[1]} scheduled for "
                    f"{selected_date.strftime('%d %B %Y')}!"
                )

                st.rerun()

    st.divider()

    st.subheader("🗓️ Your Planned Outfits")

    outfit_plans = get_all_outfit_plans()

    if not outfit_plans:

        st.info("No outfit plans yet.")

    else:

        selected_view_date = st.date_input(
            "View Plans for a Date",
            value=date.today(),
            key="calendar_view_date"
        )

        filtered_plans = [
            plan for plan in outfit_plans
            if plan[1] == selected_view_date.isoformat()
        ]

        st.markdown(
            f"### Plans for {selected_view_date.strftime('%d %B %Y')}"
        )

        if filtered_plans:

            for plan in filtered_plans:

                plan_id = plan[0]

                clothing_ids = json.loads(plan[3])

                planned_items = get_clothing_by_ids(clothing_ids)

                with st.container(border=True):

                    st.subheader(f"👗 {plan[2]}")

                    st.caption(f"Scheduled date: {plan[1]}")

                    if planned_items:

                        cols = st.columns(
                            min(len(planned_items), 4)
                        )

                        for index, item in enumerate(planned_items):

                            with cols[index % len(cols)]:

                                display_clothing_image(item)

                                st.caption(item[1])

                    else:

                        st.warning(
                            "Some clothing items are no longer available."
                        )

                    if st.button(
                        "🗑️ Remove Plan",
                        key=f"remove_plan_{plan_id}"
                    ):

                        delete_outfit_plan(plan_id)

                        st.success("Outfit plan removed.")

                        st.rerun()

        else:

            st.info("No outfits scheduled for this date.")

        st.divider()

        st.subheader("📋 All Upcoming Plans")

        upcoming_plans = [
            plan for plan in outfit_plans
            if plan[1] >= date.today().isoformat()
        ]

        if upcoming_plans:

            upcoming_data = [
                {
                    "Date": plan[1],
                    "Outfit": plan[2]
                }
                for plan in upcoming_plans
            ]

            upcoming_df = pd.DataFrame(upcoming_data)

            st.dataframe(
                upcoming_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No upcoming outfit plans.")


# =====================================================
# WEATHER OUTFIT SUGGESTIONS
# =====================================================

elif page == "Weather Outfit Suggestions":

    st.title("🌦️ Weather-Based Outfit Suggestions")

    st.write(
        "Discover clothing recommendations based on "
        "live weather conditions and your wardrobe."
    )

    st.divider()

    st.subheader("🌍 Check Current Weather")

    city = st.text_input(
        "Enter City",
        value=st.session_state.weather_city,
        placeholder="Example: Bengaluru"
    )

    if st.button(
        "🌤️ Get Weather & Outfit Suggestions",
        use_container_width=True
    ):

        if not city.strip():

            st.error("Please enter a city name.")

        else:

            weather, error = get_weather(city.strip())

            if error:

                st.error(error)

            else:

                st.session_state.weather_result = weather

                st.session_state.weather_city = city.strip()

    weather = st.session_state.weather_result

    if weather:

        st.divider()

        st.subheader(
            f"📍 Current Weather: {weather['city']}, {weather['country']}"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Temperature",
            f"{weather['temperature']} °C"
        )

        col2.metric(
            "Feels Like",
            f"{weather['feels_like']} °C"
        )

        col3.metric(
            "Humidity",
            f"{weather['humidity']}%"
        )

        col4.metric(
            "Wind Speed",
            f"{weather['wind_speed']} km/h"
        )

        st.markdown(
            f"### 🌤️ Weather Condition: {weather['condition']}"
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Rain",
            f"{weather['rain']} mm"
        )

        col2.metric(
            "Precipitation",
            f"{weather['precipitation']} mm"
        )

        st.divider()

        analysis, suitable_items = get_weather_suitable_clothing(
            clothing_items,
            weather
        )

        st.subheader("🧠 Weather Intelligence Analysis")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Detected Season",
                analysis["season"]
            )

        with col2:

            st.info(analysis["advice"])

        st.divider()

        st.subheader("👚 Weather-Suitable Clothing")

        if suitable_items:

            st.success(
                f"{len(suitable_items)} suitable clothing items found!"
            )

            cols = st.columns(3)

            for index, item in enumerate(suitable_items):

                with cols[index % 3]:

                    with st.container(border=True):

                        display_clothing_image(item)

                        st.markdown(f"**{item[1]}**")

                        st.caption(
                            f"Category: {item[2]}"
                        )

                        st.caption(
                            f"Colour: {item[3]}"
                        )

                        st.caption(
                            f"Season: {item[4]}"
                        )

        else:

            st.warning(
                "No suitable clothing items found for "
                "the current weather conditions. "
                "Try adding more clothing to your wardrobe."
            )

        st.divider()

        st.subheader("📊 Weather Recommendation Summary")

        summary_df = pd.DataFrame({
            "Weather Detail": [
                "City",
                "Temperature",
                "Condition",
                "Detected Season",
                "Suitable Clothing Items"
            ],
            "Result": [
                weather["city"],
                f"{weather['temperature']} °C",
                weather["condition"],
                analysis["season"],
                len(suitable_items)
            ]
        })

        st.dataframe(
            summary_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Enter a city and click the weather button "
            "to generate recommendations."
        )


# =====================================================
# ANALYTICS
# =====================================================

elif page == "Analytics":

    st.title("📊 Wardrobe Analytics")

    st.write(
        "Explore the statistics and distribution "
        "of your clothing collection."
    )

    if not clothing_items:

        st.info(
            "Add clothing items to generate analytics."
        )

    else:

        df = pd.DataFrame(
            clothing_items,
            columns=[
                "ID",
                "Name",
                "Category",
                "Colour",
                "Season",
                "Image Path",
                "Created At"
            ]
        )

        st.subheader("Wardrobe Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Items", len(df))

        col2.metric("Categories", df["Category"].nunique())

        col3.metric("Colours", df["Colour"].nunique())

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Category Distribution")

            category_data = (
                df["Category"]
                .value_counts()
                .reset_index()
            )

            category_data.columns = ["Category", "Count"]

            fig = px.pie(
                category_data,
                names="Category",
                values="Count",
                hole=0.4,
                title="Clothing by Category"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            st.subheader("Colour Distribution")

            colour_data = (
                df["Colour"]
                .value_counts()
                .reset_index()
            )

            colour_data.columns = ["Colour", "Count"]

            fig = px.bar(
                colour_data,
                x="Colour",
                y="Count",
                title="Clothing by Colour"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        st.subheader("Season Distribution")

        season_data = (
            df["Season"]
            .value_counts()
            .reset_index()
        )

        season_data.columns = ["Season", "Count"]

        fig = px.bar(
            season_data,
            x="Season",
            y="Count",
            title="Clothing by Season"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        st.subheader("Complete Wardrobe Dataset")

        st.dataframe(
            df.drop(columns=["Image Path"]),
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# WARDROBE INTELLIGENCE
# =====================================================

elif page == "Wardrobe Intelligence":

    st.title("🧠 Wardrobe Intelligence")

    st.write(
        "Explore intelligent insights and suggestions "
        "based on your clothing collection."
    )

    if not clothing_items:

        st.info(
            "Add clothing items to generate wardrobe insights."
        )

    else:

        report = analyse_wardrobe(clothing_items)

        st.subheader("Wardrobe Health Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Items", report["total_items"])

        col2.metric("Unique Colours", report["unique_colours"])

        col3.metric("Categories", report["unique_categories"])

        col4.metric("Possible Outfits", report["possible_outfits"])

        st.divider()

        st.subheader("Category Analysis")

        category_counts = report["category_counts"]

        if category_counts:

            category_df = pd.DataFrame(
                list(category_counts.items()),
                columns=["Category", "Count"]
            )

            col1, col2 = st.columns(2)

            with col1:

                fig = px.pie(
                    category_df,
                    names="Category",
                    values="Count",
                    title="Category Distribution"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with col2:

                fig = px.bar(
                    category_df,
                    x="Category",
                    y="Count",
                    title="Clothing Category Count"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        st.divider()

        st.subheader("Colour Distribution")

        colour_counts = report["colour_counts"]

        if colour_counts:

            colour_df = pd.DataFrame(
                list(colour_counts.items()),
                columns=["Colour", "Count"]
            )

            fig = px.bar(
                colour_df,
                x="Colour",
                y="Count",
                title="Wardrobe Colour Analysis"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        st.subheader("Season Distribution")

        season_counts = report["season_counts"]

        if season_counts:

            season_df = pd.DataFrame(
                list(season_counts.items()),
                columns=["Season", "Count"]
            )

            fig = px.bar(
                season_df,
                x="Season",
                y="Count",
                title="Seasonal Clothing Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        st.subheader("Missing Categories")

        missing_categories = report["missing_categories"]

        if missing_categories:

            for category in missing_categories:

                st.warning(
                    f"Your wardrobe is missing: {category}"
                )

        else:

            st.success(
                "Your wardrobe contains all supported categories!"
            )

        st.divider()

        st.subheader("💡 Smart Wardrobe Suggestions")

        suggestions = report["suggestions"]

        if suggestions:

            for suggestion in suggestions:

                st.info(suggestion)

        else:

            st.success(
                "Your wardrobe is looking well organised!"
            )

        st.divider()

        st.subheader("Wardrobe Intelligence Summary")

        summary_df = pd.DataFrame({
            "Metric": [
                "Total Clothing Items",
                "Unique Colours",
                "Unique Categories",
                "Possible Outfit Combinations"
            ],
            "Value": [
                report["total_items"],
                report["unique_colours"],
                report["unique_categories"],
                report["possible_outfits"]
            ]
        })

        st.dataframe(
            summary_df,
            use_container_width=True,
            hide_index=True
        )
