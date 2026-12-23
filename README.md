# 👗 WARDROBEWISE
### AI-Powered Smart Digital Wardrobe Management System

**Organize Your Wardrobe. Discover Your Style. Dress Smarter.**

[🚀 Live Application](https://wardrobewise-vc4cqzj7d3sc6dnzyb2vou.streamlit.app/) | [💻 GitHub Repository](https://github.com/Nithyashree04/WARDROBEWISE)

---

## 📌 Project Overview

WARDROBEWISE is an AI-powered Smart Digital Wardrobe Management System designed to transform the way users organize their clothing collections and plan their outfits.

Managing a wardrobe and deciding what to wear every day can be challenging. WARDROBEWISE addresses this problem by providing a centralized digital platform where users can manage clothing items, generate outfit combinations, receive weather-based recommendations, analyse wardrobe statistics, and explore their collection through an interactive 3D experience.

The application combines Python programming, data processing, recommendation algorithms, weather integration, database management, and interactive visualization to create a smarter and more convenient wardrobe management experience.

## 🌐 Live Application

Experience WARDROBEWISE online:

**[Launch WARDROBEWISE](https://wardrobewise-vc4cqzj7d3sc6dnzyb2vou.streamlit.app/)**

**GitHub Repository:**  
https://github.com/Nithyashree04/WARDROBEWISE

---

## ✨ Key Features

### 1. 🏠 Home Dashboard
- Interactive dashboard displaying wardrobe statistics.
- Overview of total clothing items and saved outfits.
- Displays clothing categories and colour information.
- Provides a centralized view of wardrobe activity.

### 2. 👚 Add Clothing
- Add clothing items to the digital wardrobe.
- Upload individual clothing images.
- Store clothing information and attributes.
- Organize clothing into different categories.

### 3. 👗 Outfit Studio
- Generate outfit combinations using available wardrobe items.
- Explore different clothing combinations.
- View generated outfit previews.
- Receive intelligent outfit suggestions.

### 4. 💖 Saved Outfits
- Save generated outfit combinations.
- View previously saved outfits.
- Maintain a collection of preferred outfits.
- Access saved combinations whenever required.

### 5. 📅 Smart Outfit Calendar
- Plan outfits for different days.
- Organize future outfit combinations.
- Maintain a structured outfit schedule.

### 6. 🌦️ Weather Outfit Suggestions
- Retrieve weather information through weather services.
- Generate weather-appropriate outfit suggestions.
- Consider temperature and seasonal conditions.
- Help users select suitable clothing based on weather.

### 7. 📊 Wardrobe Analytics
- Analyse wardrobe information through interactive charts.
- Visualize clothing category distribution.
- Explore colour distribution.
- Display meaningful wardrobe statistics.

### 8. 🧠 Wardrobe Intelligence
- Generate intelligent clothing recommendations.
- Analyse available wardrobe items.
- Suggest suitable clothing combinations.
- Provide additional insights into wardrobe organization.

### 9. 🛍️ 3D Smart Wardrobe
- Interactive 3D wardrobe visualization.
- Boutique-style clothing browsing experience.
- Explore wardrobe items through an immersive interface.
- Enhance the visual experience of digital wardrobe management.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application |
| SQLite | Database management |
| Pandas | Data processing and manipulation |
| Plotly | Interactive data visualization |
| Pillow (PIL) | Image processing |
| Requests | API communication |
| Open-Meteo | Weather information |
| HTML | Web interface structure |
| CSS | Interface styling |
| JavaScript | Interactive functionality |
| Three.js | 3D wardrobe visualization |
| Git & GitHub | Version control and source-code hosting |
| Streamlit Community Cloud | Application deployment |

---

## 🏗️ Project Architecture

WARDROBEWISE follows a modular application structure. Different Python modules handle database operations, recommendations, image processing, weather information, analytics, and 3D visualization.

### Project Folder Structure

```text
WARDROBEWISE/
│
├── app.py
├── database.py
├── image_paths.py
├── recommendations.py
├── outfit_preview.py
├── wardrobe_intelligence.py
│
├── weather_recommendations.py
├── weather_service.py
│
├── three_d_boutique.py
├── three_d_wardrobe.py
├── wardrobe_3d_view.html
│
├── import_myntra_dataset.py
├── import_new_collection.py
│
├── assets/
│   ├── dataset_clothes/
│   └── new_collection/
│       ├── Accessories/
│       ├── Bottom_Wear/
│       ├── Dresses/
│       ├── Ethnic_Wear/
│       ├── Footwear/
│       └── Tops_Shirts/
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

Follow the steps below to run WARDROBEWISE on your local system.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Nithyashree04/WARDROBEWISE.git
```

### Step 2: Navigate to the Project Directory

```bash
cd WARDROBEWISE
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install the Required Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python -m streamlit run app.py
```

The application will start locally and open in your default web browser.

---

## 📦 Dependencies

The project uses the following Python libraries:

```text
streamlit
pandas
plotly
Pillow
requests
```

Install all dependencies using:

```bash
pip install -r requirements.txt
```

---

## 🗄️ Database Management

WARDROBEWISE uses SQLite as its database management system.

The database is responsible for storing and managing:

- Clothing item records.
- Clothing categories and attributes.
- Saved outfit combinations.
- Outfit planning information.

The database tables are initialized automatically when the application starts.

---

## 🧠 Intelligent Recommendation System

The recommendation system analyses clothing information available in the digital wardrobe and generates suitable outfit combinations.

It uses clothing attributes and recommendation logic to identify compatible wardrobe items.

Weather-related recommendations incorporate external weather information to provide suggestions based on temperature and seasonal conditions.

---

## 🎯 Project Objectives

The primary objectives of WARDROBEWISE are:

1. To develop an intelligent digital wardrobe management platform.
2. To simplify clothing organization and outfit planning.
3. To generate suitable outfit combinations using recommendation logic.
4. To integrate weather-based clothing suggestions.
5. To provide meaningful wardrobe analytics and visualizations.
6. To create an interactive and user-friendly interface.
7. To demonstrate practical applications of Python, data science, and web development.

---

## 🚀 Future Enhancements

The project can be further enhanced with:

- Advanced AI-based clothing image classification.
- Personalized outfit recommendations.
- Computer vision-based clothing recognition.
- Virtual try-on functionality.
- Advanced wardrobe usage analytics.
- Cloud database integration for persistent data storage.
- Multi-user authentication and personalized wardrobe profiles.

---

## 👩‍💻 Developed By

**Nithya Shree V B**  
BCA – Data Science  
Final Year Academic Project

---

## ❤️ Acknowledgement

This project provided an opportunity to explore and implement practical concepts in Python programming, data science, database management, recommendation systems, API integration, and interactive web application development.
