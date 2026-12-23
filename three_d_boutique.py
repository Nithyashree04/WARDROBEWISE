
import streamlit as st
import streamlit.components.v1 as components

from pathlib import Path
from PIL import Image
from io import BytesIO
import base64
import json


# --------------------------------------------------
# IMAGE PROCESSING
# --------------------------------------------------

def image_to_data_uri(image_path):

    if not image_path:
        return ""

    try:
        path = Path(str(image_path))

        if not path.exists():
            path = Path.cwd() / path

        if not path.exists():
            return ""

        with Image.open(path) as img:

            img = img.convert("RGB")
            img.thumbnail((280, 360))

            buffer = BytesIO()

            img.save(
                buffer,
                format="JPEG",
                quality=75,
                optimize=True
            )

            encoded = base64.b64encode(
                buffer.getvalue()
            ).decode("utf-8")

            return f"data:image/jpeg;base64,{encoded}"

    except Exception:
        return ""


# --------------------------------------------------
# DATABASE DATA PREPARATION
# --------------------------------------------------

def prepare_clothing_data(clothing_items):

    items = []

    for item in clothing_items:

        try:

            items.append({
                "id": int(item[0]),
                "name": str(item[1]),
                "category": str(item[2]),
                "colour": str(item[3]),
                "season": str(item[4]),
                "image": image_to_data_uri(item[5])
            })

        except (IndexError, TypeError, ValueError):
            continue

    return items


# --------------------------------------------------
# MAIN 3D BOUTIQUE
# --------------------------------------------------

def show_3d_boutique(clothing_items):

    st.markdown(
        """
        <div style="
            background:linear-gradient(120deg,#171426,#302044);
            padding:25px;
            border-radius:18px;
            margin-bottom:18px;
            color:white;
        ">
            <h1 style="margin:0;color:#F7F2E8 !important;">
                ✨ WARDROBEWISE 3D BOUTIQUE
            </h1>
            <p style="margin:8px 0 0;color:#d7c7e9;">
                Your personal interactive fashion showroom.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not clothing_items:

        st.warning("Your wardrobe is empty. Add clothing items first.")
        return

    with st.spinner("Preparing your 3D boutique..."):

        items = prepare_clothing_data(clothing_items)

    if not items:

        st.warning("No valid clothing records could be loaded.")
        return

    st.success(
        f"Your boutique is ready — {len(items)} clothing items loaded."
    )

    data_json = json.dumps(items, ensure_ascii=True)
    data_json = data_json.replace("</", "<\\/")

    page = r"""
<!DOCTYPE html>
<html>

<head>

<meta charset="UTF-8">

<script type="importmap">
{
    "imports": {
        "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js"
    }
}
</script>

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #100e18;
    color: #f8f3ff;
}

.boutique {
    display: grid;
    grid-template-columns: 245px 1fr;
    min-height: 760px;
    background: #15121e;
    border: 1px solid #40334f;
    border-radius: 15px;
    overflow: hidden;
}

.sidebar {
    background: #201a2c;
    padding: 22px 16px;
    border-right: 1px solid #443650;
}

.brand {
    font-size: 20px;
    font-weight: bold;
    color: #e8c9ff;
}

.sub {
    font-size: 12px;
    color: #aa9bb9;
    margin: 8px 0 25px;
}

.section-title {
    color: #b9a3ce;
    font-size: 11px;
    letter-spacing: 2px;
    margin: 20px 0 10px;
}

select,
input {
    width: 100%;
    padding: 11px;
    color: white;
    background: #33283f;
    border: 1px solid #655176;
    border-radius: 8px;
    margin-bottom: 12px;
    outline: none;
}

input::placeholder {
    color: #b9a9c5;
}

.stats {
    background: #30243c;
    padding: 15px;
    border-radius: 10px;
    margin-top: 18px;
}

.stats strong {
    display: block;
    color: #e8c9ff;
    font-size: 23px;
    margin-bottom: 5px;
}

.stats span {
    font-size: 11px;
    color: #bbaac9;
}

.main {
    min-width: 0;
    padding: 15px;
    background: radial-gradient(
        circle at top,
        #30213d,
        #100e18 75%
    );
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin: 4px 4px 12px;
}

.topbar h2 {
    font-size: 18px;
    margin: 0;
}

button {
    border: 1px solid #9870b1;
    background: #4b315d;
    color: white;
    padding: 9px 13px;
    border-radius: 8px;
    cursor: pointer;
}

button:hover {
    background: #65427a;
}

button:disabled {
    opacity: 0.4;
    cursor: not-allowed;
}

.navigation {
    display: flex;
    gap: 8px;
    margin-top: 5px;
}

.navigation button {
    flex: 1;
}

#scene {
    height: 540px;
    width: 100%;
    border-radius: 13px;
    overflow: hidden;
    background: linear-gradient(#241a32,#100e18);
    border: 1px solid #574368;
}

#scene canvas {
    display: block;
}

.details {
    background: #211a2c;
    border: 1px solid #4a3a59;
    padding: 13px;
    border-radius: 10px;
    margin-top: 12px;
    display: flex;
    gap: 15px;
    align-items: center;
    min-height: 105px;
}

.details img {
    width: 70px;
    height: 85px;
    object-fit: contain;
    background: #f4f0f5;
    border-radius: 7px;
}

.details h3 {
    margin: 0 0 7px;
    font-size: 15px;
    color: #f0d9ff;
}

.details p {
    font-size: 12px;
    color: #c4b5d1;
    margin: 4px 0;
}

.instructions {
    font-size: 12px;
    color: #bbaac9;
    line-height: 1.8;
}

#resultCount {
    color: #cdb9dc;
    font-size: 11px;
    margin: 0 0 8px;
}

@media(max-width:650px) {

    .boutique {
        grid-template-columns: 1fr;
    }

    .sidebar {
        border-right: none;
        border-bottom: 1px solid #443650;
    }

    #scene {
        height: 440px;
    }
}

</style>

</head>

<body>

<div class="boutique">

    <aside class="sidebar">

        <div class="brand">WARDROBEWISE</div>

        <div class="sub">
            YOUR DIGITAL FASHION SPACE
        </div>

        <div class="section-title">
            CATEGORIES
        </div>

        <select id="category">
            <option value="All">All Categories</option>
        </select>

        <div class="section-title">
            SEARCH YOUR WARDROBE
        </div>

        <input
            type="text"
            id="searchInput"
            placeholder="Search clothing by name..."
        >

        <div id="resultCount">
            Showing all clothing items
        </div>

        <div class="section-title">
            SELECT CLOTHING
        </div>

        <select id="itemSelect">
            <option value="">Choose an item</option>
        </select>

        <div class="navigation">

            <button id="previousItem">
                ← Previous
            </button>

            <button id="nextItem">
                Next →
            </button>

        </div>

        <div class="stats">

            <strong id="totalCount">0</strong>

            <span>
                TOTAL CLOTHING ITEMS
            </span>

        </div>

        <div class="stats">

            <strong id="categoryCount">0</strong>

            <span>
                ITEMS IN THIS CATEGORY
            </span>

        </div>

        <div class="section-title">
            CONTROLS
        </div>

        <div class="instructions">

            • Drag to rotate<br>
            • Scroll to zoom<br>
            • Click clothing photo to inspect<br>
            • Search by clothing name<br>
            • Use Previous and Next to browse

        </div>

    </aside>

    <main class="main">

        <div class="topbar">

            <h2>3D Wardrobe Studio</h2>

            <button id="resetView">
                Reset View
            </button>

        </div>

        <div id="scene"></div>

        <div class="details">

            <img
                id="preview"
                alt="Selected clothing photo"
            >

            <div>

                <h3 id="itemName">
                    Select a clothing item
                </h3>

                <p id="itemCategory">
                    Explore your wardrobe collection.
                </p>

                <p id="itemColour"></p>

                <p id="itemSeason"></p>

            </div>

        </div>

    </main>

</div>


<script type="module">

import * as THREE from "three";

import { OrbitControls } from
"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js";


const items = __CLOTHING_DATA__;

const container = document.getElementById("scene");

const categorySelect = document.getElementById("category");

const itemSelect = document.getElementById("itemSelect");

const searchInput = document.getElementById("searchInput");

const previousButton = document.getElementById("previousItem");

const nextButton = document.getElementById("nextItem");


let filteredItems = [];

let currentIndex = 0;

let selectedObject = null;

let visiblePhotos = [];


// --------------------------------------------------
// THREE.JS SCENE
// --------------------------------------------------

const scene = new THREE.Scene();

scene.background = new THREE.Color(0x17121f);


const camera = new THREE.PerspectiveCamera(
    42,
    container.clientWidth / container.clientHeight,
    0.1,
    100
);

camera.position.set(9, 7, 12);


const renderer = new THREE.WebGLRenderer({
    antialias: true
});

renderer.setPixelRatio(
    Math.min(window.devicePixelRatio, 2)
);

renderer.setSize(
    container.clientWidth,
    container.clientHeight
);

renderer.shadowMap.enabled = true;

renderer.outputColorSpace = THREE.SRGBColorSpace;

container.appendChild(renderer.domElement);


const controls = new OrbitControls(
    camera,
    renderer.domElement
);

controls.enableDamping = true;

controls.dampingFactor = 0.05;

controls.target.set(0, 3, 0);

controls.minDistance = 6;

controls.maxDistance = 22;

controls.maxPolarAngle = Math.PI * 0.49;


// --------------------------------------------------
// LIGHTING
// --------------------------------------------------

scene.add(
    new THREE.AmbientLight(0xffffff, 1.7)
);


const keyLight = new THREE.DirectionalLight(
    0xffe4cc,
    3
);

keyLight.position.set(5, 10, 8);

keyLight.castShadow = true;

scene.add(keyLight);


const fillLight = new THREE.PointLight(
    0xb78bff,
    45,
    20
);

fillLight.position.set(-5, 5, 5);

scene.add(fillLight);


// --------------------------------------------------
// CABINET OBJECTS
// --------------------------------------------------

function box(w, h, d, x, y, z, color) {

    const mesh = new THREE.Mesh(
        new THREE.BoxGeometry(w, h, d),

        new THREE.MeshStandardMaterial({
            color: color,
            roughness: 0.48
        })
    );

    mesh.position.set(x, y, z);

    mesh.castShadow = true;

    mesh.receiveShadow = true;

    scene.add(mesh);

    return mesh;
}


const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(30, 30),

    new THREE.MeshStandardMaterial({
        color: 0x21192a
    })
);

floor.rotation.x = -Math.PI / 2;

floor.position.y = -0.12;

scene.add(floor);


const wood = 0x593b37;

const trim = 0xc49a6c;


// Main cabinet

box(9.2, 0.25, 3.2, 0, 0, 0, wood);

box(0.25, 6.5, 3.2, -4.5, 3.25, 0, wood);

box(0.25, 6.5, 3.2, 4.5, 3.25, 0, wood);

box(9.2, 0.25, 3.2, 0, 6.5, 0, wood);

box(9.2, 6.5, 0.18, 0, 3.25, -1.55, 0x34252b);


// Dividers

box(0.16, 6.1, 2.8, -1.5, 3.25, 0, trim);

box(0.16, 6.1, 2.8, 1.5, 3.25, 0, trim);

box(9.0, 0.16, 2.9, 0, 3.25, 0, trim);


// Cabinet lighting

for (const x of [-3, 0, 3]) {

    for (const y of [0.35, 3.45, 6.2]) {

        const light = new THREE.PointLight(
            0xffd6a5,
            8,
            4
        );

        light.position.set(x, y, 1.1);

        scene.add(light);
    }
}


// --------------------------------------------------
// BOUTIQUE SIGN
// --------------------------------------------------

box(5.5, 0.55, 0.25, 0, 7, 0, 0x392444);


const signCanvas = document.createElement("canvas");

signCanvas.width = 512;

signCanvas.height = 100;


const ctx = signCanvas.getContext("2d");

ctx.fillStyle = "#392444";

ctx.fillRect(0, 0, 512, 100);

ctx.fillStyle = "#f2d7ff";

ctx.font = "bold 38px Arial";

ctx.textAlign = "center";

ctx.fillText(
    "WARDROBEWISE",
    256,
    62
);


const signTexture = new THREE.CanvasTexture(signCanvas);

signTexture.colorSpace = THREE.SRGBColorSpace;


const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(5.3, 0.52),

    new THREE.MeshBasicMaterial({
        map: signTexture
    })
);

sign.position.set(0, 7, 0.16);

scene.add(sign);


// --------------------------------------------------
// CLOTHING DISPLAY
// --------------------------------------------------

const clothingGroup = new THREE.Group();

scene.add(clothingGroup);


const textureLoader = new THREE.TextureLoader();

const raycaster = new THREE.Raycaster();

const pointer = new THREE.Vector2();


function showDetails(item) {

    document.getElementById("itemName").textContent =
        item.name;

    document.getElementById("itemCategory").textContent =
        "Category: " + item.category;

    document.getElementById("itemColour").textContent =
        "Colour: " + item.colour;

    document.getElementById("itemSeason").textContent =
        "Season: " + item.season;

    document.getElementById("preview").src =
        item.image || "";
}


function clearClothing() {

    while (clothingGroup.children.length) {

        const object = clothingGroup.children[0];

        clothingGroup.remove(object);

        object.traverse(child => {

            if (child.geometry) {
                child.geometry.dispose();
            }

            if (child.material) {

                if (child.material.map) {
                    child.material.map.dispose();
                }

                child.material.dispose();
            }

        });
    }

    visiblePhotos = [];

    selectedObject = null;
}


function createCard(item, index) {

    const col = index % 3;

    const row = Math.floor(index / 3);

    const x = -3 + col * 3;

    const y = row === 0 ? 4.95 : 1.85;


    // Hanger rail

    const rail = new THREE.Mesh(
        new THREE.CylinderGeometry(
            0.035,
            0.035,
            2.3,
            12
        ),

        new THREE.MeshStandardMaterial({
            color: 0xc8a978
        })
    );

    rail.rotation.z = Math.PI / 2;

    rail.position.set(x, y + 0.95, 0.72);

    clothingGroup.add(rail);


    // Hanger

    const hanger = new THREE.Mesh(
        new THREE.TorusGeometry(
            0.13,
            0.025,
            8,
            16,
            Math.PI
        ),

        new THREE.MeshStandardMaterial({
            color: 0xd9c9ad
        })
    );

    hanger.position.set(x, y + 0.68, 0.85);

    clothingGroup.add(hanger);


    // Clothing photo

    const geometry = new THREE.PlaneGeometry(
        1.05,
        1.45
    );


    let material;

    if (item.image) {

        const texture = textureLoader.load(item.image);

        texture.colorSpace = THREE.SRGBColorSpace;

        material = new THREE.MeshBasicMaterial({
            map: texture,
            side: THREE.DoubleSide
        });

    } else {

        material = new THREE.MeshBasicMaterial({
            color: 0x9b75aa,
            side: THREE.DoubleSide
        });
    }


    const photo = new THREE.Mesh(
        geometry,
        material
    );

    photo.position.set(x, y - 0.15, 0.92);

    photo.userData.item = item;


    // Photo frame

    const frame = new THREE.LineSegments(
        new THREE.EdgesGeometry(geometry),

        new THREE.LineBasicMaterial({
            color: 0xe2c6ed
        })
    );

    frame.position.copy(photo.position);

    clothingGroup.add(photo);

    clothingGroup.add(frame);

    photo.userData.frame = frame;


    // Click selection

    photo.userData.select = () => {

        if (selectedObject) {

            selectedObject.userData.frame.material.color.set(
                0xe2c6ed
            );
        }

        selectedObject = photo;

        frame.material.color.set(0xffd37a);

        showDetails(item);

        itemSelect.value = String(item.id);
    };


    visiblePhotos.push(photo);

    return photo;
}


// --------------------------------------------------
// DYNAMIC ITEM DISPLAY
// --------------------------------------------------

function displayItem(item) {

    const index = filteredItems.findIndex(
        clothing => clothing.id === item.id
    );

    if (index < 0) return;

    currentIndex = index;

    const displayItems = [];

    for (let i = 0; i < Math.min(6, filteredItems.length); i++) {

        const position =
            (currentIndex + i) % filteredItems.length;

        displayItems.push(filteredItems[position]);
    }

    clearClothing();

    displayItems.forEach((clothing, i) => {
        createCard(clothing, i);
    });

    if (visiblePhotos.length) {
        visiblePhotos[0].userData.select();
    }

    updateNavigation();
}


// --------------------------------------------------
// CATEGORY AND SEARCH
// --------------------------------------------------

const categories = [
    ...new Set(items.map(item => item.category))
].sort();


categories.forEach(category => {

    const option = document.createElement("option");

    option.value = category;

    option.textContent = category;

    categorySelect.appendChild(option);
});


document.getElementById("totalCount").textContent =
    items.length;


function updateNavigation() {

    previousButton.disabled =
        filteredItems.length <= 1;

    nextButton.disabled =
        filteredItems.length <= 1;
}


function updateResults() {

    const category = categorySelect.value;

    const searchText = searchInput.value
        .trim()
        .toLowerCase();


    filteredItems = items.filter(item => {

        const categoryMatch =
            category === "All" ||
            item.category === category;

        const searchMatch =
            item.name.toLowerCase().includes(searchText);

        return categoryMatch && searchMatch;
    });


    document.getElementById("categoryCount").textContent =
        items.filter(item =>
            category === "All" ||
            item.category === category
        ).length;


    document.getElementById("resultCount").textContent =
        filteredItems.length + " matching items";


    itemSelect.innerHTML = "";


    if (!filteredItems.length) {

        const option = document.createElement("option");

        option.value = "";

        option.textContent = "No matching items";

        itemSelect.appendChild(option);

        clearClothing();

        document.getElementById("itemName").textContent =
            "No matching clothing found";

        document.getElementById("itemCategory").textContent =
            "Try another search or category.";

        document.getElementById("itemColour").textContent = "";

        document.getElementById("itemSeason").textContent = "";

        document.getElementById("preview").src = "";

        updateNavigation();

        return;
    }


    filteredItems.forEach(item => {

        const option = document.createElement("option");

        option.value = item.id;

        option.textContent = item.name;

        itemSelect.appendChild(option);
    });


    currentIndex = 0;

    displayItem(filteredItems[0]);
}


// --------------------------------------------------
// EVENT HANDLERS
// --------------------------------------------------

categorySelect.addEventListener(
    "change",
    updateResults
);


searchInput.addEventListener(
    "input",
    updateResults
);


itemSelect.addEventListener("change", () => {

    const item = filteredItems.find(
        clothing =>
            String(clothing.id) === itemSelect.value
    );

    if (item) {
        displayItem(item);
    }
});


previousButton.addEventListener("click", () => {

    if (!filteredItems.length) return;

    currentIndex =
        (currentIndex - 1 + filteredItems.length) %
        filteredItems.length;

    displayItem(filteredItems[currentIndex]);
});


nextButton.addEventListener("click", () => {

    if (!filteredItems.length) return;

    currentIndex =
        (currentIndex + 1) %
        filteredItems.length;

    displayItem(filteredItems[currentIndex]);
});


// Click actual clothing photo in 3D cabinet

renderer.domElement.addEventListener(
    "pointerdown",
    event => {

        const rect =
            renderer.domElement.getBoundingClientRect();

        pointer.x =
            ((event.clientX - rect.left) / rect.width) * 2 - 1;

        pointer.y =
            -((event.clientY - rect.top) / rect.height) * 2 + 1;

        raycaster.setFromCamera(pointer, camera);

        const hits = raycaster.intersectObjects(
            visiblePhotos
        );

        if (hits.length > 0) {

            hits[0].object.userData.select();
        }
    }
);


// Reset camera

document.getElementById("resetView").addEventListener(
    "click",
    () => {

        camera.position.set(9, 7, 12);

        controls.target.set(0, 3, 0);

        controls.update();
    }
);


// --------------------------------------------------
// INITIALIZE
// --------------------------------------------------

updateResults();


// --------------------------------------------------
// ANIMATION
// --------------------------------------------------

function animate() {

    requestAnimationFrame(animate);

    controls.update();

    renderer.render(scene, camera);
}

animate();


// --------------------------------------------------
// RESPONSIVE DISPLAY
// --------------------------------------------------

window.addEventListener("resize", () => {

    const width = container.clientWidth;

    const height = container.clientHeight;

    camera.aspect = width / height;

    camera.updateProjectionMatrix();

    renderer.setSize(width, height);
});

</script>

</body>
</html>
"""

    page = page.replace("__CLOTHING_DATA__", data_json)

    components.html(
        page,
        height=850,
        scrolling=False
    )
