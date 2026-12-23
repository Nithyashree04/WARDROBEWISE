
import streamlit as st
import plotly.graph_objects as go
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


# =====================================================
# COLOUR MAPPING
# =====================================================

CLOTHING_COLOURS = {
    "Black": "#292929",
    "White": "#F5F5F5",
    "Blue": "#2874A6",
    "Red": "#C0392B",
    "Green": "#239B56",
    "Yellow": "#F4D03F",
    "Pink": "#E98AAE",
    "Brown": "#8E5B3A",
    "Grey": "#808080",
    "Purple": "#8E44AD",
    "Orange": "#E67E22",
    "Beige": "#D2B48C",
    "Navy": "#1B365D",
    "Maroon": "#800000"
}


CATEGORY_ORDER = [
    "Top",
    "Bottom",
    "Dress",
    "Outerwear",
    "Footwear",
    "Accessories"
]


# =====================================================
# 3D BOX CREATION
# =====================================================

def add_box(fig, x, y, z, dx, dy, dz, color):

    vertices = [
        (x, y, z),
        (x + dx, y, z),
        (x + dx, y + dy, z),
        (x, y + dy, z),
        (x, y, z + dz),
        (x + dx, y, z + dz),
        (x + dx, y + dy, z + dz),
        (x, y + dy, z + dz)
    ]

    fig.add_trace(
        go.Mesh3d(
            x=[v[0] for v in vertices],
            y=[v[1] for v in vertices],
            z=[v[2] for v in vertices],
            i=[
                0, 0, 4, 4, 0, 0,
                1, 1, 2, 2, 3, 3
            ],
            j=[
                1, 2, 6, 7, 4, 5,
                5, 6, 6, 7, 7, 4
            ],
            k=[
                2, 3, 5, 6, 5, 1,
                6, 2, 7, 3, 4, 0
            ],
            color=color,
            opacity=1,
            flatshading=True,
            showscale=False,
            hoverinfo="skip"
        )
    )


# =====================================================
# CREATE ORGANIZED 3D WARDROBE
# =====================================================

def create_3d_wardrobe(clothing_items):

    fig = go.Figure()

    # Cabinet dimensions
    left = -4
    right = 4
    depth = 1.8

    # Cabinet base
    add_box(
        fig, left, -1, 0,
        8, depth, 0.3,
        "#8B5E3C"
    )

    # Cabinet top
    add_box(
        fig, left, -1, 6.3,
        8, depth, 0.3,
        "#8B5E3C"
    )

    # Side panels
    add_box(
        fig, left, -1, 0.3,
        0.25, depth, 6,
        "#A47148"
    )

    add_box(
        fig, 3.75, -1, 0.3,
        0.25, depth, 6,
        "#A47148"
    )

    # Back panel
    add_box(
        fig, -3.75, 0.75, 0.3,
        7.5, 0.2, 6,
        "#D9C2A5"
    )

    # Six category compartments
    bay_width = 1.25

    for index in range(1, 6):

        divider_x = -4 + index * bay_width

        add_box(
            fig,
            divider_x,
            -0.8,
            0.3,
            0.08,
            1.55,
            6,
            "#A47148"
        )

    # Interior shelves
    for shelf_z in [2.25, 4.25]:

        add_box(
            fig,
            -3.75,
            -0.8,
            shelf_z,
            7.5,
            1.55,
            0.13,
            "#B88962"
        )

    # Group existing clothing records
    grouped_items = {
        category: [] for category in CATEGORY_ORDER
    }

    for item in clothing_items:

        category = str(item[2]).strip().title()

        if category in grouped_items:
            grouped_items[category].append(item)

    # Display up to six clothing representations
    # per compartment to keep the 3D scene organised.
    for category_index, category in enumerate(CATEGORY_ORDER):

        bay_start = -3.75 + category_index * bay_width

        items = grouped_items[category][:6]

        for item_index, item in enumerate(items):

            colour = str(item[3]).strip().title()

            item_colour = CLOTHING_COLOURS.get(
                colour,
                "#A78BFA"
            )

            column = item_index % 3
            row = item_index // 3

            x = bay_start + 0.12 + column * 0.34
            z = 5.55 - row * 0.85

            add_box(
                fig,
                x,
                -0.35,
                z,
                0.27,
                0.65,
                0.18,
                item_colour
            )

    # 3D layout
    fig.update_layout(
        title={
            "text": "WARDROBEWISE – 3D Smart Wardrobe",
            "x": 0.5
        },
        height=680,
        margin=dict(
            l=0,
            r=0,
            t=65,
            b=0
        ),
        paper_bgcolor="#FFFFFF",
        scene=dict(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            aspectmode="manual",
            aspectratio=dict(
                x=1.5,
                y=0.65,
                z=1.2
            ),
            camera=dict(
                eye=dict(
                    x=1.7,
                    y=-2.3,
                    z=1.5
                )
            )
        ),
        showlegend=False
    )

    return fig


# =====================================================
# IMAGE PATH
# =====================================================

def resolve_image_path(image_path):

    if not image_path:
        return None

    path = Path(str(image_path))

    if not path.is_absolute():
        path = BASE_DIR / path

    if path.exists():
        return path

    return None


# =====================================================
# MAIN STREAMLIT PAGE
# =====================================================

def show_3d_wardrobe(clothing_items):

    st.title("👗 3D Smart Wardrobe")

    st.write(
        "Explore your digital wardrobe through an "
        "interactive 3D cabinet and clothing gallery."
    )

    if not clothing_items:

        st.warning(
            "Your wardrobe is empty. Add clothing items first."
        )

        return

    # Category grouping
    grouped_items = {
        category: [] for category in CATEGORY_ORDER
    }

    for item in clothing_items:

        category = str(item[2]).strip().title()

        if category in grouped_items:
            grouped_items[category].append(item)

    # Collection summary
    st.subheader("Your Wardrobe Overview")

    cols = st.columns(3)

    for index, category in enumerate(CATEGORY_ORDER):

        with cols[index % 3]:

            st.metric(
                category,
                len(grouped_items[category])
            )

    st.divider()

    # 3D wardrobe
    st.subheader("Explore Your 3D Closet")

    st.info(
        "Rotate the cabinet, zoom in and explore "
        "your organised clothing compartments."
    )

    fig = create_3d_wardrobe(clothing_items)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True
        }
    )

    st.caption(
        "The 3D cabinet displays up to six representative "
        "items per category. Your complete collection "
        "remains available in the gallery below."
    )

    st.divider()

    # Actual clothing gallery
    st.subheader("My Clothing Collection")

    selected_category = st.selectbox(
        "Select Clothing Category",
        ["All Categories"] + CATEGORY_ORDER
    )

    if selected_category == "All Categories":

        filtered_items = clothing_items

    else:

        filtered_items = grouped_items[selected_category]

    if not filtered_items:

        st.info("No clothing items found in this category.")

        return

    item_options = {
        f"{item[1]} (ID: {item[0]})": item
        for item in filtered_items
    }

    selected_name = st.selectbox(
        "Select a clothing item",
        list(item_options.keys())
    )

    selected_item = item_options[selected_name]

    image_path = resolve_image_path(selected_item[5])

    image_col, details_col = st.columns([1, 1])

    with image_col:

        if image_path:

            st.image(
                str(image_path),
                caption=selected_item[1],
                use_container_width=True
            )

        else:

            st.warning("Image not available for this item.")

    with details_col:

        st.subheader(selected_item[1])

        st.write(f"**Item ID:** {selected_item[0]}")
        st.write(f"**Category:** {selected_item[2]}")
        st.write(f"**Colour:** {selected_item[3]}")
        st.write(f"**Season:** {selected_item[4]}")

    st.divider()

    st.caption(
        f"Total clothing records available: {len(clothing_items)}"
    )
