import calendar
import html
import json
import os
import random
import textwrap

from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

from database import Database
from model import MoodModel, ACTIVITIES, MOODS


# ---------------------------------------------------------
# Application configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="MoodBloom",
    page_icon="🌷",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = Path(__file__).resolve().parent

TODAY = date.today()

MOOD_ICONS = {
    1: "😔",
    2: "🙁",
    3: "😐",
    4: "🙂",
    5: "😊",
}

ICONS = {
    "Reading": "📚",
    "Drawing": "🎨",
    "Music": "🎵",
    "Movies": "🎬",
    "Food": "🥗",
    "Exercise": "🌿",
    "Games": "🎮",
    "Relax": "☁️",
}

QUOTES = {
    1: "You do not have to make today perfect. A small step is enough.",
    2: "You are allowed to slow down and begin again gently.",
    3: "An ordinary day can still hold something beautiful.",
    4: "Notice the little things that made today feel lighter.",
    5: "Let yourself enjoy this moment without needing to improve it.",
}

IDEAS = {
    "Reading": [
        "Read five pages of a favorite book.",
        "Discover a short public-domain story.",
        "Read a poem and write down one line you like.",
    ],
    "Drawing": [
        "Sketch a flower using only three colors.",
        "Draw a tiny landscape in five minutes.",
        "Make a pattern of circles, leaves and stars.",
    ],
    "Music": [
        "Listen to a familiar song.",
        "Build a three-song playlist.",
        "Explore a gentle instrumental track.",
    ],
    "Movies": [
        "Choose a lighthearted film for later.",
        "Explore an animated short.",
        "Revisit a favorite comedy.",
    ],
    "Food": [
        "Prepare a colorful fruit bowl.",
        "Try a simple snack with ingredients you have.",
        "Make a warm drink and enjoy it slowly.",
    ],
    "Exercise": [
        "Try a comfortable seated march.",
        "Take a short walk at your own pace.",
        "Gently stretch your arms if comfortable.",
    ],
    "Games": [
        "Find matching cards in Memory Garden.",
        "Try a word puzzle.",
        "Play a round of Tic-Tac-Toe.",
    ],
    "Relax": [
        "Notice five things around you.",
        "Sit somewhere comfortable for a few minutes.",
        "Watch the clouds or listen to nearby sounds.",
    ],
}


# ---------------------------------------------------------
# Styling
# ---------------------------------------------------------

st.markdown(
    """
<style>
:root {
    --sage: #edf4ec;
    --deep: #233d32;
    --green: #386747;
    --purple: #724b87;
    --lavender: #eee4f6;
    --pink: #fce6ed;
    --line: #d8e7d9;
}

html, body, [class*="css"], .stApp {
    font-family: "Trebuchet MS", "Nunito", sans-serif;
}

.stApp {
    background: #edf4ec;
    color: #233d32;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1750px;
    padding: 2rem 3.5vw 3rem;
}

h1, h2, h3, h4 {
    color: #284d37 !important;
    letter-spacing: -.4px;
}

p, li, label {
    line-height: 1.6;
}

[data-testid="stCaptionContainer"] {
    color: #486453 !important;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #fff;
    border: 1px solid #d7e6d9 !important;
    border-radius: 22px !important;
    box-shadow: 0 4px 14px rgba(37, 70, 46, .035);
}

[data-testid="stForm"] {
    border: 1px solid #d8e5d9;
    padding: 20px;
    border-radius: 20px;
    background: #fff;
}

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button,
.stLinkButton > a {
    min-height: 44px;
    border-radius: 13px !important;
    border: 1px solid #a9c5ae;
    font-weight: 700;
    transition: background-color .15s ease;
}

.stButton > button[kind="secondary"],
.stDownloadButton > button,
.stLinkButton > a {
    background: #e5f1e7;
    color: #264a33 !important;
}

.stButton > button[kind="secondary"]:hover,
.stLinkButton > a:hover {
    background: #d5e9db;
    border-color: #699b76;
}

button[kind="primary"],
button[kind="primaryFormSubmit"] {
    background: #76518a !important;
    color: white !important;
    border-color: #76518a !important;
}

button:focus-visible,
a:focus-visible {
    outline: 3px solid #805798 !important;
    outline-offset: 3px;
}

input, textarea {
    color: #233d32 !important;
    -webkit-text-fill-color: #233d32;
}

input::placeholder, textarea::placeholder {
    color: #597064 !important;
    -webkit-text-fill-color: #597064 !important;
    opacity: 1 !important;
}

[data-baseweb="input"],
[data-baseweb="select"] > div,
[data-baseweb="textarea"] {
    background: #fff !important;
    border-radius: 12px !important;
    border-color: #a8c1ae !important;
}

[data-testid="stMetric"] {
    background: #fff;
    border: 1px solid #d7e5d9;
    border-radius: 18px;
    padding: 18px;
}

[data-testid="stAlert"] {
    border-radius: 16px;
}

.brand {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 12px;
}

.logo {
    background: #fce1ec;
    border-radius: 20px;
    display: grid;
    place-items: center;
    width: 68px;
    height: 68px;
    font-size: 38px;
    flex-shrink: 0;
}

.brand h1 {
    font-size: 34px;
    margin: 0;
    padding: 0;
    color: #315b40 !important;
}

.brand p {
    color: #4c6756;
    margin: 3px 0;
}

.soft-card {
    padding: 20px;
    border: 1px solid #d7e5d9;
    border-radius: 20px;
    min-height: 115px;
    margin-bottom: 14px;
    background: #fff;
    overflow-wrap: anywhere;
}

.soft-card h3 {
    margin: 0 0 8px !important;
    padding: 0;
    font-size: 19px;
}

.soft-card p {
    margin: 0;
    color: #344f40;
}

.quote {
    background: #fce8ef;
    border-radius: 18px;
    padding: 21px;
    color: #693e54;
    font-size: 18px;
    line-height: 1.6;
    margin: 15px 0;
}

.privacy {
    background: #fff5da;
    color: #674a16;
    border: 1px solid #e7d5a5;
    padding: 11px 16px;
    border-radius: 14px;
    font-size: 14px;
    margin: 12px 0;
}

.footer {
    color: #465f4f;
    text-align: center;
    padding: 28px 8px 8px;
    font-size: 14px;
}

.st-key-main_nav {
    background: #fff;
    border: 1px solid #d8e8dc;
    padding: 9px 13px;
    border-radius: 19px;
    margin-bottom: 10px;
}

.st-key-main_nav [role="radiogroup"] {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    align-items: center;
}

.st-key-main_nav [role="radiogroup"] label {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 10px 15px;
    border-radius: 13px;
    margin: 0;
    min-height: 44px;
    background: #fff;
}

.st-key-main_nav [role="radiogroup"] label:has(input:checked) {
    background: #eadcf3;
    box-shadow: inset 0 -3px #865c9f;
}

.st-key-main_nav [role="radiogroup"] label:has(input:checked) p {
    color: #513267 !important;
    font-weight: bold;
}

.st-key-main_nav label:focus-within {
    outline: 3px solid #755087;
}

.calendar-wrap {
    overflow-x: auto;
}

.mood-calendar {
    width: 100%;
    border-spacing: 7px;
    min-width: 480px;
    table-layout: fixed;
}

.mood-calendar th {
    padding: 8px;
    color: #355b41;
}

.mood-calendar td {
    padding: 10px 4px;
    border-radius: 14px;
    text-align: center;
    height: 92px;
    vertical-align: middle;
    color: #233d32;
}

.mood-calendar .day {
    font-size: 14px;
    font-weight: bold;
}

.mood-calendar .face {
    font-size: 23px;
}

.mood-calendar small {
    font-size: 11px;
}

@media (max-width: 720px) {
    [data-testid="stMainBlockContainer"] {
        padding: 1rem;
    }

    .brand h1 {
        font-size: 29px;
    }

    .logo {
        width: 57px;
        height: 57px;
    }

    .st-key-main_nav [role="radiogroup"] label {
        padding: 8px 10px;
    }

    .soft-card {
        padding: 15px;
    }

    [data-testid="stForm"] {
        padding: 13px;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation: none !important;
        transition: none !important;
        scroll-behavior: auto !important;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Cached services
# ---------------------------------------------------------

@st.cache_resource
def get_database():
    url = os.getenv("DATABASE_URL")

    if not url:
        try:
            url = st.secrets.get("DATABASE_URL")
        except Exception:
            url = None

    return Database(url)


@st.cache_resource
def get_model():
    return MoodModel()


@st.cache_data
def read_asset(filename):
    return (BASE_DIR / filename).read_text(encoding="utf-8")



# ---------------------------------------------------------
# MoodBloom database and machine-learning initialization
# ---------------------------------------------------------

import logging
import traceback

logger = logging.getLogger("MoodBloom")


def initialization_error(component, error):
    """Report startup failures without publishing credentials."""

    print("\n" + "=" * 65)
    print(f"MOODBLOOM ERROR: {component}")
    print("=" * 65)

    traceback.print_exc()

    print("=" * 65 + "\n")

    st.error(f"{component} could not be initialized.")

    st.warning(
        f"Error category: {type(error).__name__}. "
        "Check your VS Code terminal for the detailed error."
    )

    if isinstance(error, FileNotFoundError):
        st.info(
            "A required project file is missing. "
            "Check that dataset.csv, database.py and model.py "
            "are in the project folder."
        )

    elif isinstance(error, PermissionError):
        st.info(
            "The application does not have permission to access "
            "a required file or database."
        )

    elif isinstance(error, ValueError):
        st.info(
            "Check your dataset columns, numerical values "
            "and database configuration."
        )

    if st.button(
        "Retry initialization",
        key="initialization_retry",
        type="primary",
    ):
        get_database.clear()
        get_model.clear()
        st.rerun()

    st.stop()


# Initialize database
try:
    db = get_database()

    profile = db.get_profile()

    checkins = db.list_checkins()

    journals = db.list_journals()

    print("[OK] MoodBloom database initialized successfully.")

except Exception as error:
    initialization_error("Database", error)


# Check teaching dataset
dataset_path = BASE_DIR / "dataset.csv"

if not dataset_path.is_file():
    st.error("The teaching dataset was not found.")

    st.info(
        "Create a file named dataset.csv in the same "
        "folder as app.py and model.py."
    )

    st.stop()

if dataset_path.stat().st_size == 0:
    st.error("Your dataset.csv file is empty.")

    st.info(
        "Restore the original MoodBloom teaching dataset "
        "before starting the application."
    )

    st.stop()


# Initialize machine-learning models
try:
    model = get_model()

    print("[OK] Decision Tree initialized.")
    print("[OK] Random Forest initialized.")
    print("[OK] K-Means initialized.")
    print(f"[OK] Teaching examples: {len(model.dataset)}")

except Exception as error:
    initialization_error("Machine-learning models", error)


# ---------------------------------------------------------
# Initialization completed
# ---------------------------------------------------------


# ---------------------------------------------------------
# General helpers
# ---------------------------------------------------------

def escape(value):
    return html.escape(str(value))


def card(title, text, color="#FFFFFF"):
    st.markdown(
        f"""
        <div class="soft-card" style="background:{color}">
            <h3>{escape(title)}</h3>
            <p>{escape(text)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def flash(message):
    st.session_state["flash"] = message


def navigate(page, activity=None):
    st.session_state["navigation"] = page

    if activity:
        st.session_state["explore_category"] = activity
        st.session_state["library_search"] = ""


def mood_label(number):
    return f"{MOOD_ICONS[number]} {MOODS[number]}"


def as_date(value):
    return date.fromisoformat(str(value))


def latest_checkin():
    return checkins[0] if checkins else None


def safe_csv(rows):
    frame = pd.DataFrame(rows)

    for column in frame.select_dtypes(include=["object"]).columns:
        frame[column] = frame[column].map(
            lambda value: (
                "'" + value
                if isinstance(value, str)
                and value.lstrip().startswith(("=", "+", "-", "@"))
                else value
            )
        )

    return frame.to_csv(index=False).encode("utf-8-sig")


def plot_chart(figure):
    figure.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            color="#294538",
            family="Trebuchet MS",
            size=14,
        ),
        margin=dict(l=20, r=20, t=55, b=30),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="white",
            font_color="#233d32",
        ),
    )

    figure.update_xaxes(
        gridcolor="#e1ebe3",
        linecolor="#a5bfab",
    )

    figure.update_yaxes(
        gridcolor="#e1ebe3",
        linecolor="#a5bfab",
    )

    # Responsive chart presentation
    figure.update_layout(
        autosize=True,
        margin=dict(l=12, r=12, t=65, b=35),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.24,
            xanchor="center",
            x=0.5,
            font=dict(size=11),
        ),
        title_font_size=15,
    )

    figure.update_xaxes(
        automargin=True,
        tickfont=dict(size=11),
    )

    figure.update_yaxes(
        automargin=True,
        tickfont=dict(size=11),
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
        config={
            "displaylogo": False,
            "responsive": True,
        },
    )


# ---------------------------------------------------------
# Check-in form
# ---------------------------------------------------------

def checkin_form(existing=None):
    current = existing or {}

    suffix = (
        f"edit_{current['id']}"
        if existing
        else "new"
    )

    with st.form(f"checkin_{suffix}"):
        if not existing:
            st.subheader("How are you feeling today?")

            st.caption(
                "There are no right answers. Choose what feels closest."
            )

        day = st.date_input(
            "Check-in date",
            value=as_date(current.get("day", TODAY)),
            max_value=TODAY,
            key=f"day_{suffix}",
        )

        mood = st.radio(
            "Mood",
            options=[1, 2, 3, 4, 5],
            index=int(current.get("mood", 3)) - 1,
            format_func=mood_label,
            horizontal=True,
            key=f"mood_{suffix}",
        )

        left, right = st.columns(2)

        with left:
            energy = st.slider(
                "Energy",
                1,
                10,
                int(current.get("energy", 5)),
                help="1 = very little energy; 10 = very energetic.",
                key=f"energy_{suffix}",
            )

            stress = st.slider(
                "Stress",
                1,
                10,
                int(current.get("stress", 5)),
                help="1 = very little; 10 = very high.",
                key=f"stress_{suffix}",
            )

            social = st.slider(
                "Social interaction",
                1,
                10,
                int(current.get("social", 5)),
                help="1 = mostly alone; 10 = lots of interaction.",
                key=f"social_{suffix}",
            )

        with right:
            sleep = st.slider(
                "Sleep last night (hours)",
                0.0,
                24.0,
                float(current.get("sleep", 7.0)),
                0.5,
                key=f"sleep_{suffix}",
            )

            free_time = st.slider(
                "Available free time (minutes)",
                5,
                240,
                int(current.get("free_time", 30)),
                5,
                key=f"time_{suffix}",
            )

            choices = ["Surprise me"] + ACTIVITIES

            preference = st.selectbox(
                "What would you like to do?",
                choices,
                index=choices.index(
                    current.get("preference", "Surprise me")
                ),
                key=f"preference_{suffix}",
            )

        submitted = st.form_submit_button(
            "Update check-in" if existing else "Save my check-in",
            type="primary",
            use_container_width=True,
        )

        if submitted:
            values = {
                "day": day.isoformat(),
                "mood": mood,
                "energy": energy,
                "stress": stress,
                "social": social,
                "sleep": sleep,
                "free_time": free_time,
                "preference": preference,
            }

            result = model.predict(values, preference)

            try:
                db.save_checkin(
                    values,
                    result,
                    current.get("id"),
                )
            except ValueError as error:
                st.error(str(error))
                return

            flash(
                f"Check-in saved. Your activity idea: "
                f"{result['recommendation']}."
            )

            st.rerun()


# ---------------------------------------------------------
# Home
# ---------------------------------------------------------

def show_home():
    latest = latest_checkin()

    st.header(f"Welcome, {profile['name']}")

    st.caption(
        "A small pause for yourself, a little room to grow."
    )

    left, right = st.columns([1.45, 1], gap="large")

    with left:
        checkin_form()

        if latest:
            with st.container(border=True):
                activity = latest["recommendation"]

                st.subheader(
                    f"{ICONS[activity]} A little idea for you"
                )

                st.write(
                    f"**{activity}** · {latest['day']}"
                )

                st.write(IDEAS[activity][0])
                st.caption(latest["explanation"])

                st.button(
                    f"Explore {activity.lower()}",
                    type="primary",
                    on_click=navigate,
                    args=("Explore", activity),
                    key="home_explore",
                )
        else:
            st.info(
                "Save your first check-in to receive an activity idea."
            )

    with right:
        with st.container(border=True):
            st.subheader(f"Meet {profile['flower_name']}")

            mood = int(latest["mood"]) if latest else 3

            action = st.session_state.pop("flower_action", "")

            flower = (
                read_asset("flower_pet.html")
                .replace("__MOOD__", str(mood))
                .replace("__ACTION__", action)
            )

            components.html(
                flower,
                height=345,
                scrolling=False,
            )

            cols = st.columns(3)

            actions = [
                ("water", "💧 Water"),
                ("sunlight", "☀️ Sun"),
                ("food", "🌱 Food"),
            ]

            for column, (action_name, label) in zip(cols, actions):
                with column:
                    if st.button(
                        label,
                        key=f"care_{action_name}",
                        use_container_width=True,
                    ):
                        db.care_for_flower(action_name)

                        st.session_state["flower_action"] = action_name

                        st.rerun()

                    st.caption(
                        f"{profile[action_name]} times"
                    )

            st.caption(
                "Your flower changes with your latest check-in. "
                "It never needs perfect care."
            )

        st.markdown(
            f'<div class="quote">“{escape(QUOTES[mood])}”</div>',
            unsafe_allow_html=True,
        )

        st.subheader("Small moments of calm")

        for idea in [
            "Look away from your screen for a few moments.",
            "Enjoy a comfortable stretch if it feels right.",
            "Listen to the sounds around you.",
        ]:
            st.write(f"🌿 {idea}")


# ---------------------------------------------------------
# Activity library
# ---------------------------------------------------------

LIBRARY = [
    ("Reading", "A five-page pause", 10, "Low"),
    ("Reading", "Discover a short story", 20, "Low"),
    ("Reading", "Explore a new author", 30, "Medium"),
    ("Drawing", "Sketch a tiny flower", 10, "Low"),
    ("Drawing", "Create a color palette", 15, "Low"),
    ("Drawing", "Draw a small landscape", 30, "Medium"),
    ("Music", "One favorite song", 5, "Low"),
    ("Music", "Make a mood playlist", 20, "Medium"),
    ("Music", "Explore instrumental music", 15, "Low"),
    ("Movies", "Find a short film", 15, "Low"),
    ("Movies", "Plan a cozy movie night", 30, "Low"),
    ("Movies", "Enjoy a feature film", 120, "Low"),
    ("Food", "Make a five-minute snack", 5, "Low"),
    ("Food", "Prepare a colorful bowl", 15, "Medium"),
    ("Food", "Try a new recipe", 30, "Medium"),
    ("Exercise", "Comfortable seated movement", 5, "Low"),
    ("Exercise", "Beginner movement routine", 10, "Medium"),
    ("Exercise", "A gentle outdoor walk", 20, "Medium"),
    ("Games", "A quick memory puzzle", 5, "Low"),
    ("Games", "A few word puzzles", 10, "Low"),
    ("Games", "Play a two-player game", 15, "Medium"),
    ("Relax", "Notice your surroundings", 5, "Low"),
    ("Relax", "A quiet window break", 10, "Low"),
    ("Relax", "A screen-free pause", 15, "Low"),
]


MEDIA_SUGGESTIONS = {
    "Reading": [
        ("Cozy fiction", "cozy fiction"),
        ("Short stories", "short stories"),
        ("Nature poetry", "nature poetry"),
        ("Adventure classics", "adventure classics"),
        ("Creative nonfiction", "creative nonfiction"),
        ("Gentle humor", "humorous essays"),
    ],
    "Music": [
        ("Soft piano", "soft piano instrumental"),
        ("Acoustic morning", "acoustic morning"),
        ("Nature sounds", "forest rain sounds"),
        ("Gentle jazz", "gentle jazz"),
        ("Instrumental focus", "instrumental focus"),
        ("Upbeat pop", "upbeat pop playlist"),
    ],
    "Movies": [
        ("Lighthearted comedy", "feel good comedy"),
        ("Nature documentary", "nature documentary"),
        ("Animated shorts", "animated short film"),
        ("Family adventure", "family adventure"),
        ("Travel documentary", "travel documentary"),
        ("Musical films", "musical film"),
    ],
}


def show_media(category):
    st.subheader(f"{ICONS[category]} Discover {category.lower()}")

    st.caption(
        "Search legal third-party websites. "
        "MoodBloom does not host books, songs or films."
    )

    options = MEDIA_SUGGESTIONS[category]

    suggested = st.selectbox(
        "Choose an inspiration",
        ["Choose your own search"] + [
            title for title, _ in options
        ],
        key=f"media_suggest_{category}",
    )

    search = st.text_input(
        "Search by title, creator, topic or genre",
        placeholder="Enter something you would enjoy",
        key=f"media_search_{category}",
    )

    fallback = dict(options).get(suggested, "")

    term = search.strip() or fallback

    if not term:
        term = options[0][1]

    query = quote_plus(term)

    if category == "Reading":
        destinations = [
            (
                "Open Library",
                f"https://openlibrary.org/search?q={query}",
                "Discover books and borrowing options.",
            ),
            (
                "Project Gutenberg",
                f"https://www.gutenberg.org/ebooks/search/?query={query}",
                "Explore public-domain books; local copyright rules vary.",
            ),
            (
                "WorldCat",
                f"https://search.worldcat.org/search?q={query}",
                "Find books in participating libraries.",
            ),
            (
                "Google Books",
                f"https://books.google.com/books?q={query}",
                "Find legally available previews and book information.",
            ),
            (
                "Libby",
                "https://libbyapp.com/",
                "Borrow through a participating local library.",
            ),
        ]

    elif category == "Music":
        destinations = [
            (
                "Spotify",
                f"https://open.spotify.com/search/{quote_plus(term).replace('+', '%20')}",
                "Search music and playlists.",
            ),
            (
                "YouTube Music",
                f"https://music.youtube.com/search?q={query}",
                "Discover music through the official platform.",
            ),
            (
                "Apple Music",
                f"https://music.apple.com/us/search?term={query}",
                "Explore artists, songs and albums.",
            ),
            (
                "Bandcamp",
                f"https://bandcamp.com/search?q={query}",
                "Discover independent musicians.",
            ),
        ]

    else:
        destinations = [
            (
                "JustWatch",
                f"https://www.justwatch.com/us/search?q={query}",
                "Find available streaming platforms.",
            ),
            (
                "IMDb",
                f"https://www.imdb.com/find/?q={query}",
                "Discover film information and reviews.",
            ),
            (
                "Netflix",
                f"https://www.netflix.com/search?q={query}",
                "Search the official streaming service.",
            ),
            (
                "Prime Video",
                f"https://www.primevideo.com/search/ref=atv_nb_sr?phrase={query}",
                "Browse available films and shows.",
            ),
            (
                "Kanopy",
                "https://www.kanopy.com/",
                "Explore participating library streaming access.",
            ),
        ]

    st.write("Searching for:", term)

    cols = st.columns(2)

    for i, (name, url, description) in enumerate(destinations):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{name}**")
                st.write(description)

                st.link_button(
                    f"Open {name} ↗",
                    url,
                    use_container_width=True,
                )

    st.caption(
        "External sites have their own privacy policies, "
        "regional availability, accounts and subscription requirements. "
        "Opening a search sends your search words to that provider."
    )


# ---------------------------------------------------------
# Drawing canvas
# ---------------------------------------------------------

DRAWING_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing: border-box; }

body {
    font-family: "Trebuchet MS", sans-serif;
    margin: 0;
    color: #254335;
}

.panel {
    border: 1px solid #d3e3d7;
    border-radius: 20px;
    background: white;
    padding: 14px;
}

.toolbar {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
    margin-bottom: 12px;
}

button, input, select {
    font: inherit;
    max-width: 100%;
}

button, select {
    background: #e4f0e6;
    color: #264735;
    border: 1px solid #9db9a5;
    border-radius: 12px;
    padding: 10px 14px;
    min-height: 44px;
    cursor: pointer;
}

button:focus-visible, input:focus-visible, select:focus-visible {
    outline: 3px solid #76518a;
}

input[type=color] {
    width: 50px;
    height: 42px;
    border-radius: 8px;
}

canvas {
    display: block;
    width: 100%;
    height: auto;
    border: 2px solid #bad2c0;
    border-radius: 15px;
    background: white;
    touch-action: none;
    cursor: crosshair;
}

#save {
    background: #76518a;
    color: white;
}

p { font-size: 14px; }
</style>


<style>

/* MOODBLOOM_RESPONSIVE_DRAWING_V1 */

.panel,
.toolbar,
.toolbar > * {

    min-width: 0;

}

canvas {

    width: 100%;

    max-width: 100%;

    height: auto;

}

@media(max-width: 650px) {

    .panel {

        padding: 11px;

        border-radius: 17px;

    }

    .toolbar {

        display: grid;

        grid-template-columns:
            repeat(2, minmax(0, 1fr));

        gap: 9px;

    }

    .toolbar label {

        min-width: 0;

        font-size: 14px;

    }

    .toolbar button {

        width: 100%;

        min-height: 45px;

        font-size: 14px;

        padding: 9px;

    }

    .toolbar select {

        width: 100%;

        font-size: 16px;

    }

    input[type="range"] {

        width: 100%;

    }

    #save {

        grid-column: 1 / -1;

    }

    p {

        font-size: 13px;

        line-height: 1.5;

    }

}

@media(max-width: 330px) {

    .toolbar {

        grid-template-columns:
            minmax(0, 1fr);

    }

}

</style>


</head>

<body>
<div class="panel">
    <div class="toolbar">
        <label>
            Color
            <input type="color" id="color" value="#76518a">
        </label>

        <label>
            Brush
            <input type="range" id="size" min="1" max="60" value="8">
            <output id="sizeValue">8</output>
        </label>

        <label>
            Tool
            <select id="tool">
                <option value="draw">Brush</option>
                <option value="erase">Eraser</option>
            </select>
        </label>

        <button id="undo">Undo</button>
        <button id="redo">Redo</button>
        <button id="clear">Clear</button>
        <button id="save">Save PNG</button>
    </div>

    <canvas id="canvas"
            width="1200"
            height="650"
            aria-label="Freehand drawing area">
        Drawing requires a browser with canvas support.
    </canvas>

    <p>
        Draw with a mouse, stylus or finger.
        Save your picture before leaving this page.
    </p>

    <p id="notice" role="status"></p>
</div>

<script>
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const color = document.getElementById("color");
const size = document.getElementById("size");
const tool = document.getElementById("tool");

let drawing = false;
let activePointer = null;
let undoStack = [];
let redoStack = [];

function blank() {
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
}

function snapshot() {
    return ctx.getImageData(0, 0, canvas.width, canvas.height);
}

function remember() {
    undoStack.push(snapshot());

    if (undoStack.length > 12) undoStack.shift();

    redoStack = [];
}

function point(event) {
    const rect = canvas.getBoundingClientRect();

    return {
        x: (event.clientX - rect.left) * canvas.width / rect.width,
        y: (event.clientY - rect.top) * canvas.height / rect.height
    };
}

blank();

size.oninput = () => {
    document.getElementById("sizeValue").textContent = size.value;
};

canvas.addEventListener("pointerdown", event => {
    if (drawing) return;

    event.preventDefault();
    remember();

    activePointer = event.pointerId;
    canvas.setPointerCapture(event.pointerId);

    drawing = true;

    const p = point(event);

    ctx.strokeStyle = tool.value === "erase"
        ? "#ffffff"
        : color.value;

    ctx.fillStyle = ctx.strokeStyle;

    ctx.lineWidth = Number(size.value);
    ctx.lineJoin = "round";
    ctx.lineCap = "round";

    ctx.beginPath();
    ctx.arc(p.x, p.y, ctx.lineWidth / 2, 0, Math.PI * 2);
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(p.x, p.y);
});

canvas.addEventListener("pointermove", event => {
    if (!drawing || event.pointerId !== activePointer) return;

    event.preventDefault();

    const p = point(event);

    ctx.lineTo(p.x, p.y);
    ctx.stroke();
});

function stop(event) {
    if (event.pointerId !== activePointer) return;

    drawing = false;
    activePointer = null;
    ctx.closePath();
}

canvas.addEventListener("pointerup", stop);
canvas.addEventListener("pointercancel", stop);
canvas.addEventListener("lostpointercapture", stop);

document.getElementById("undo").onclick = () => {
    if (!undoStack.length) return;

    redoStack.push(snapshot());
    ctx.putImageData(undoStack.pop(), 0, 0);
};

document.getElementById("redo").onclick = () => {
    if (!redoStack.length) return;

    undoStack.push(snapshot());
    ctx.putImageData(redoStack.pop(), 0, 0);
};

document.getElementById("clear").onclick = () => {
    remember();
    blank();
};

document.getElementById("save").onclick = () => {
    canvas.toBlob(blob => {
        if (!blob) return;

        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");

        link.href = url;
        link.download = "MoodBloom-drawing.png";

        document.body.appendChild(link);
        link.click();
        link.remove();

        setTimeout(() => URL.revokeObjectURL(url), 1000);

        document.getElementById("notice").textContent =
            "PNG download requested.";
    }, "image/png");
};
</script>
</body>
</html>
"""


def show_drawing():
    st.subheader("🎨 Your little art studio")

    st.write(
        "There is no need to make something perfect. "
        "Try a shape, a color or a tiny doodle."
    )

    components.html(
        DRAWING_HTML,
        height=810,
        scrolling=True,
    )

    st.caption(
        "Drawings are kept in the browser canvas, "
        "not uploaded to the MoodBloom database."
    )


# ---------------------------------------------------------
# Food and recipes
# ---------------------------------------------------------

RECIPE_DATA = """
Banana oat bowl|5|Sweet|American|banana,oats,milk,cinnamon|Milk,Gluten|Combine oats with milk. Add sliced banana and a little cinnamon.
Berry yogurt cup|5|Sweet|Mediterranean|yogurt,berries,honey|Milk|Layer yogurt and washed berries. Add a drizzle of honey.
Avocado toast|10|Savory|American|bread,avocado,lemon,pepper|Gluten|Toast the bread. Mash avocado with lemon and spread on top.
Tomato basil toast|10|Savory|Italian|bread,tomato,basil,olive oil|Gluten|Toast bread and top with chopped tomatoes, basil and olive oil.
Cucumber yogurt bowl|10|Fresh|Indian|cucumber,yogurt,cumin,salt|Milk|Grate cucumber and mix with yogurt, cumin and a pinch of salt.
Chickpea salad|10|Fresh|Mediterranean|cooked chickpeas,cucumber,tomato,lemon,olive oil||Combine drained chickpeas and chopped vegetables. Dress with lemon and olive oil.
Lemon rice|15|Savory|Indian|cooked rice,lemon,turmeric,olive oil||Warm rice thoroughly with turmeric and oil. Finish with lemon juice.
Peanut banana toast|5|Sweet|American|bread,peanut butter,banana|Gluten,Peanuts|Spread peanut butter over toast and add banana slices.
Garlic pasta|20|Comforting|Italian|pasta,garlic,olive oil,parsley|Gluten|Cook pasta according to the package. Toss with gently warmed garlic, oil and parsley.
Bean tacos|15|Savory|Mexican|corn tortillas,cooked beans,tomato,avocado||Warm tortillas and beans. Fill with tomato and avocado.
Mango salsa|10|Fresh|Mexican|mango,tomato,lime,coriander||Dice the mango and tomatoes. Toss with lime juice and chopped coriander.
Vegetable fried rice|20|Savory|Chinese|cooked rice,carrot,peas,soy sauce,sesame oil|Soy,Gluten,Sesame|Cook the vegetables in oil. Add rice and soy sauce and heat thoroughly.
Miso tofu soup|15|Comforting|Japanese|miso,tofu,vegetable stock,green onion|Soy|Heat stock and tofu. Remove from the heat and stir in miso and chopped green onion.
Sesame noodles|20|Savory|Korean|noodles,sesame oil,soy sauce,cucumber|Gluten,Soy,Sesame|Cook noodles and drain. Toss with sesame oil, soy sauce and sliced cucumber.
Coconut rice bowl|20|Comforting|Thai|cooked rice,coconut milk,carrot,peas|Coconut|Simmer vegetables in coconut milk and stir in rice until heated through.
Hummus wrap|10|Fresh|Middle Eastern|flatbread,hummus,cucumber,lettuce|Gluten,Sesame|Spread hummus on flatbread. Add washed vegetables and roll.
Apple cinnamon oats|10|Sweet|American|apple,oats,milk,cinnamon|Gluten,Milk|Cook oats with milk and diced apple. Finish with cinnamon.
Caprese salad|10|Fresh|Italian|tomato,mozzarella,basil,olive oil|Milk|Slice tomato and mozzarella. Arrange with basil and olive oil.
Lentil soup|25|Comforting|Middle Eastern|cooked lentils,carrot,vegetable stock,cumin||Simmer carrots until tender. Add lentils, cumin and stock and heat through.
Spinach scramble|10|Savory|Mediterranean|eggs,spinach,olive oil|Egg|Sauté washed spinach. Add beaten eggs and cook until fully set.
Chocolate banana smoothie|5|Sweet|American|banana,milk,cocoa|Milk|Blend the ingredients until smooth and serve immediately.
Pineapple mint bowl|5|Fresh|Caribbean|pineapple,mint,lime||Combine prepared pineapple with mint and a squeeze of lime.
Potato yogurt bowl|15|Comforting|Indian|cooked potato,yogurt,cumin,coriander|Milk|Dice cooked potato and combine with yogurt, cumin and coriander.
Pesto tomato sandwich|10|Savory|Italian|bread,pesto,tomato,mozzarella|Gluten,Milk,Tree nuts|Spread pesto on bread and add sliced tomatoes and mozzarella.
Carrot ginger soup|30|Comforting|European|carrot,ginger,vegetable stock,olive oil||Simmer carrots and ginger in stock until soft. Cool slightly and blend safely.
Black bean bowl|15|Savory|Mexican|cooked beans,cooked rice,corn,lime||Heat beans, rice and corn thoroughly. Finish with fresh lime.
Greek fruit bowl|5|Sweet|Greek|yogurt,apple,grapes,walnuts|Milk,Tree nuts|Combine yogurt, washed fruit and chopped walnuts.
Cucumber rice salad|15|Fresh|Japanese|cooked rice,cucumber,rice vinegar,sesame seeds|Sesame|Mix safely cooled rice with diced cucumber, rice vinegar and sesame seeds.
Warm tomato beans|15|Comforting|European|cooked beans,tomato,garlic,olive oil||Gently cook garlic and tomato. Add drained beans and heat thoroughly.
Tofu lettuce cups|20|Savory|Chinese|tofu,lettuce,carrot,soy sauce|Soy,Gluten|Cook crumbled tofu and carrot with soy sauce. Spoon into washed lettuce leaves.
"""


def load_recipes():
    recipes = []

    for line in RECIPE_DATA.strip().splitlines():
        parts = line.split("|")

        if len(parts) != 7:
            raise ValueError("Invalid recipe row.")

        name, minutes, craving, cuisine, ingredients, allergens, steps = parts

        recipes.append({
            "name": name,
            "minutes": int(minutes),
            "craving": craving,
            "cuisine": cuisine,
            "ingredients": [
                item.strip().lower()
                for item in ingredients.split(",")
                if item.strip()
            ],
            "allergens": [
                item.strip()
                for item in allergens.split(",")
                if item.strip()
            ],
            "steps": steps,
        })

    return recipes


RECIPES = load_recipes()


ALLERGEN_OPTIONS = [
    "Milk",
    "Egg",
    "Gluten",
    "Peanuts",
    "Tree nuts",
    "Soy",
    "Sesame",
    "Fish",
    "Shellfish",
    "Coconut",
]


def clear_recipe_filters():
    defaults = {
        "recipe_time": 30,
        "recipe_craving": [],
        "recipe_cuisine": [],
        "recipe_allergens": [],
        "recipe_ingredients": "",
        "recipe_mode": "At least one",
        "recipe_name": "",
    }

    for key, value in defaults.items():
        st.session_state[key] = value


def show_food():
    st.subheader("🥗 Simple recipe finder")

    st.caption(
        f"{len(RECIPES)} simple ideas inspired by different cuisines."
    )

    st.warning(
        "Allergen tags are illustrative, not a safety guarantee. "
        "Check every ingredient label, substitutions and cross-contact "
        "risks yourself. Follow safe food preparation, storage and "
        "reheating guidance."
    )

    with st.container(border=True):
        top, bottom = st.columns(2)

        with top:
            max_time = st.slider(
                "Maximum preparation time (minutes)",
                5,
                30,
                30,
                5,
                key="recipe_time",
            )

            cravings = st.multiselect(
                "Craving",
                sorted({
                    recipe["craving"]
                    for recipe in RECIPES
                }),
                key="recipe_craving",
            )

            cuisines = st.multiselect(
                "Cuisine inspiration",
                sorted({
                    recipe["cuisine"]
                    for recipe in RECIPES
                }),
                key="recipe_cuisine",
            )

            recipe_name = st.text_input(
                "Recipe name",
                placeholder="For example: salad",
                key="recipe_name",
            )

        with bottom:
            avoid = st.multiselect(
                "Avoid listed allergens",
                ALLERGEN_OPTIONS,
                key="recipe_allergens",
            )

            ingredients = st.text_input(
                "Ingredients you have",
                placeholder="rice, tomato, cucumber",
                help="Separate ingredients with commas.",
                key="recipe_ingredients",
            )

            mode = st.radio(
                "Ingredient matching",
                ["At least one", "All listed ingredients"],
                horizontal=True,
                key="recipe_mode",
            )

            st.button(
                "Clear filters",
                on_click=clear_recipe_filters,
                use_container_width=True,
            )

    requested = [
        ingredient.strip().lower()
        for ingredient in ingredients.split(",")
        if ingredient.strip()
    ]

    results = []

    for recipe in RECIPES:
        if recipe["minutes"] > max_time:
            continue

        if cravings and recipe["craving"] not in cravings:
            continue

        if cuisines and recipe["cuisine"] not in cuisines:
            continue

        if set(avoid).intersection(recipe["allergens"]):
            continue

        if recipe_name.strip().lower() not in recipe["name"].lower():
            continue

        if requested:
            matches = [
                any(
                    term in ingredient
                    for ingredient in recipe["ingredients"]
                )
                for term in requested
            ]

            if mode == "At least one" and not any(matches):
                continue

            if mode == "All listed ingredients" and not all(matches):
                continue

        results.append(recipe)

    st.subheader(f"{len(results)} matching recipes")

    if not results:
        st.info(
            "No recipes matched these filters. "
            "Try a shorter ingredient list or clear the filters."
        )
        return

    cols = st.columns(3)

    for i, recipe in enumerate(results):
        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(f"### {recipe['name']}")

                st.caption(
                    f"{recipe['minutes']} min · "
                    f"{recipe['craving']} · "
                    f"{recipe['cuisine']}"
                )

                st.markdown("**Ingredients**")

                st.write(
                    ", ".join(recipe["ingredients"]).capitalize()
                )

                st.markdown("**How to make it**")
                st.write(recipe["steps"])

                allergens = (
                    ", ".join(recipe["allergens"])
                    or "No allergens tagged; verify ingredients"
                )

                st.caption(f"Listed allergens: {allergens}")


# ---------------------------------------------------------
# Illustrated exercise player
# ---------------------------------------------------------

EXERCISES = [
    {
        "name": "Seated arm reach",
        "instruction": (
            "Sit comfortably with your feet supported. "
            "Slowly reach both arms forward, then lower them."
        ),
        "alternative": (
            "Reach one arm at a time or keep your hands below shoulder level."
        ),
        "chair": True,
        "start": [
            [73, 112], [127, 112],
            [72, 148], [128, 148],
            [76, 165], [124, 165],
            [76, 213], [124, 213],
        ],
        "move": [
            [60, 91], [140, 91],
            [35, 76], [165, 76],
            [76, 165], [124, 165],
            [76, 213], [124, 213],
        ],
    },
    {
        "name": "Gentle arm raise",
        "instruction": (
            "Start with your arms relaxed. "
            "Raise them outward only as far as comfortable, then lower."
        ),
        "alternative": (
            "Stay seated and lift just one arm a small distance."
        ),
        "chair": False,
        "start": [
            [72, 112], [128, 112],
            [76, 148], [124, 148],
            [83, 171], [117, 171],
            [82, 215], [118, 215],
        ],
        "move": [
            [52, 69], [148, 69],
            [30, 38], [170, 38],
            [83, 171], [117, 171],
            [82, 215], [118, 215],
        ],
    },
    {
        "name": "Seated knee lift",
        "instruction": (
            "Sit upright on a stable chair. "
            "Lift one knee slightly, lower it and change sides."
        ),
        "alternative": (
            "Keep both feet on the floor and lift one heel instead."
        ),
        "chair": True,
        "start": [
            [73, 110], [127, 110],
            [75, 141], [125, 141],
            [76, 165], [124, 165],
            [76, 213], [124, 213],
        ],
        "move": [
            [73, 110], [127, 110],
            [75, 141], [125, 141],
            [65, 137], [124, 165],
            [64, 180], [124, 213],
        ],
    },
    {
        "name": "Side step",
        "instruction": (
            "Stand near a stable support. "
            "Step one foot gently to the side, return and change sides."
        ),
        "alternative": (
            "Sit on a chair and move one foot sideways along the floor."
        ),
        "chair": False,
        "start": [
            [72, 113], [128, 113],
            [77, 145], [123, 145],
            [85, 173], [115, 173],
            [84, 215], [116, 215],
        ],
        "move": [
            [65, 105], [135, 105],
            [51, 132], [149, 132],
            [85, 173], [137, 166],
            [84, 215], [164, 215],
        ],
    },
    {
        "name": "Elbow bend",
        "instruction": (
            "Keep your upper arms near your sides. "
            "Bend your elbows slowly and bring your hands upward."
        ),
        "alternative": (
            "Use a smaller motion and keep your elbows supported."
        ),
        "chair": False,
        "start": [
            [73, 112], [127, 112],
            [70, 149], [130, 149],
            [84, 172], [116, 172],
            [82, 215], [118, 215],
        ],
        "move": [
            [73, 112], [127, 112],
            [59, 76], [141, 76],
            [84, 172], [116, 172],
            [82, 215], [118, 215],
        ],
    },
    {
        "name": "Seated leg extension",
        "instruction": (
            "Sit with your feet supported. "
            "Slowly straighten one knee a little and lower the foot."
        ),
        "alternative": (
            "Slide the heel a short distance along the floor."
        ),
        "chair": True,
        "start": [
            [73, 112], [127, 112],
            [75, 140], [125, 140],
            [76, 165], [124, 165],
            [76, 213], [124, 213],
        ],
        "move": [
            [73, 112], [127, 112],
            [75, 140], [125, 140],
            [76, 165], [132, 158],
            [76, 213], [173, 145],
        ],
    },
]


EXERCISE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    color: #254335;
    font-family: "Trebuchet MS", sans-serif;
}

.player {
    border-radius: 22px;
    border: 1px solid #d7e5d9;
    padding: 20px;
    background: white;
}

h2 {
    color: #315b40;
    margin: 12px 0;
}

p { line-height: 1.6; }

.poses {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
}

.pose {
    text-align: center;
    padding: 12px;
    border-radius: 20px;
    background: #edf5ed;
}

.pose:nth-child(2) {
    background: #f3eaf7;
}

.pose svg {
    width: 100%;
    max-width: 240px;
    height: 245px;
}

.controls {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    align-items: center;
    margin-top: 12px;
}

button, select {
    font: inherit;
    min-height: 44px;
    border: 1px solid #a6bfac;
    border-radius: 12px;
    background: #e6f1e8;
    padding: 12px 16px;
    color: #254335;
    cursor: pointer;
    max-width: 100%;
}

button:focus-visible, select:focus-visible {
    outline: 3px solid #76518a;
}

#start {
    background: #76518a;
    color: white;
}

#timer {
    font-size: 40px;
    font-weight: bold;
    color: #68427f;
    margin: 12px 0;
}

#alternative {
    padding: 13px;
    background: #fce8ef;
    border-radius: 13px;
    color: #683e54;
}

progress {
    width: 100%;
    height: 15px;
    accent-color: #76518a;
}

@media(max-width: 440px) {
    .player { padding: 12px; }
    .pose { padding: 6px; }
    .pose svg { height: 190px; }
}

@media(prefers-reduced-motion: reduce) {
    * { transition: none !important; animation: none !important; }
}
</style>


<style>

/* MOODBLOOM_RESPONSIVE_EXERCISE_V1 */

.player,
.pose,
.controls,
.controls > * {

    min-width: 0;

}

@media(max-width: 650px) {

    .player {

        padding: 14px;

        border-radius: 18px;

    }

    h2 {

        font-size: 21px;

    }

    p {

        font-size: 14px;

        line-height: 1.6;

    }

    .controls {

        display: grid;

        grid-template-columns:
            repeat(2, minmax(0, 1fr));

        gap: 9px;

    }

    .controls label {

        font-size: 14px;

    }

    .controls label:has(select) {

        grid-column: 1 / -1;

    }

    select {

        width: 100%;

        font-size: 16px;

        margin-top: 5px;

    }

    button {

        width: 100%;

        min-height: 46px;

        padding: 10px;

    }

    .poses {

        grid-template-columns:
            repeat(2, minmax(0, 1fr));

        gap: 8px;

    }

    .pose {

        padding: 8px 4px;

        border-radius: 15px;

    }

    .pose strong {

        font-size: 13px;

    }

    .pose svg {

        width: 100%;

        height: auto;

        max-height: 220px;

    }

    #timer {

        font-size: 35px;

        text-align: center;

    }

    #alternative {

        font-size: 13px;

        padding: 12px;

    }

}

@media(max-width: 350px) {

    .poses {

        grid-template-columns:
            minmax(0, 1fr);

    }

    .pose svg {

        max-width: 180px;

    }

}

</style>


</head>

<body>
<div class="player">
    <div class="controls">
        <label>
            Exercise
            <select id="exercise"></select>
        </label>

        <label>
            Duration
            <select id="duration">
                <option value="15">15 seconds</option>
                <option value="30" selected>30 seconds</option>
                <option value="45">45 seconds</option>
                <option value="60">60 seconds</option>
            </select>
        </label>
    </div>

    <h2 id="title"></h2>
    <p id="instruction"></p>

    <div class="poses">
        <div class="pose">
            <strong>1. Start</strong>
            <div id="startPose"></div>
        </div>

        <div class="pose">
            <strong>2. Movement</strong>
            <div id="movePose"></div>
        </div>
    </div>

    <p id="alternative"></p>

    <div id="timer" role="timer">00:30</div>

    <progress id="progress" max="30" value="0"
              aria-label="Exercise time completed"></progress>

    <div class="controls">
        <button id="start">Start</button>
        <button id="pause">Pause</button>
        <button id="next">Next</button>
        <button id="restart">Restart</button>
    </div>

    <p id="message" role="status" aria-live="polite"></p>
</div>

<script>
const routine = __ROUTINE__;
const exercise = document.getElementById("exercise");
const duration = document.getElementById("duration");
const timer = document.getElementById("timer");
const progress = document.getElementById("progress");

let current = 0;
let remaining = 30000;
let interval = null;
let endTime = 0;

function pose(points, chair, label) {
    const [
        leftElbow, rightElbow,
        leftHand, rightHand,
        leftKnee, rightKnee,
        leftFoot, rightFoot
    ] = points;

    function line(a, b, color, width) {
        return `<line x1="${a[0]}" y1="${a[1]}"
            x2="${b[0]}" y2="${b[1]}"
            stroke="${color}" stroke-width="${width}"
            stroke-linecap="round"/>`;
    }

    function limb(a, b, c, color, width) {
        return line(a, b, color, width) +
               line(b, c, color, width);
    }

    const skin = "#a86546";
    const pants = "#517b65";

    let svg = `<svg viewBox="0 0 200 240"
        role="img" aria-label="${label}">`;

    svg += '<ellipse cx="100" cy="225" rx="80" ry="7" fill="#bdd4c3"/>';

    if (chair) {
        svg += '<path d="M53 90 L53 153 L148 153 M62 153 L62 220 M140 153 L140 220" stroke="#935f47" stroke-width="8" fill="none" stroke-linecap="round"/>';
    }

    svg += limb([88,135], leftKnee, leftFoot, pants, 13);
    svg += limb([112,135], rightKnee, rightFoot, pants, 13);

    svg += line(leftFoot, [leftFoot[0]-10,leftFoot[1]], "#354d42", 9);
    svg += line(rightFoot, [rightFoot[0]+10,rightFoot[1]], "#354d42", 9);

    svg += limb([79,76], leftElbow, leftHand, skin, 10);
    svg += limb([121,76], rightElbow, rightHand, skin, 10);

    svg += '<path d="M78 70 Q100 62 122 70 L121 135 L79 135 Z" fill="#a982bf" stroke="#76518a" stroke-width="2"/>';

    svg += '<rect x="93" y="53" width="14" height="18" rx="5" fill="#a86546"/>';

    svg += '<circle cx="100" cy="41" r="22" fill="#c98d69"/>';

    svg += '<path d="M79 40 Q77 15 100 17 Q123 15 122 40 Q110 27 94 30 Q87 36 79 40" fill="#503d33"/>';

    svg += '<circle cx="93" cy="41" r="2.3" fill="#30271f"/>';
    svg += '<circle cx="107" cy="41" r="2.3" fill="#30271f"/>';

    svg += '<path d="M94 51 Q100 56 106 51" stroke="#643e30" stroke-width="2.5" fill="none" stroke-linecap="round"/>';

    svg += "</svg>";

    return svg;
}

function showTime() {
    const seconds = Math.ceil(remaining / 1000);

    timer.textContent =
        String(Math.floor(seconds / 60)).padStart(2, "0") +
        ":" + String(seconds % 60).padStart(2, "0");

    progress.max = Number(duration.value);
    progress.value =
        Number(duration.value) - remaining / 1000;
}

function pause() {
    if (interval !== null) {
        remaining = Math.max(0, endTime - performance.now());
        clearInterval(interval);
        interval = null;
        showTime();
    }
}

function reset() {
    pause();
    remaining = Number(duration.value) * 1000;
    showTime();

    document.getElementById("message").textContent =
        "Start when you feel ready.";
}

function render() {
    reset();

    const item = routine[current];

    exercise.value = current;

    document.getElementById("title").textContent =
        `${current + 1}. ${item.name}`;

    document.getElementById("instruction").textContent =
        item.instruction;

    document.getElementById("alternative").textContent =
        "Comfortable alternative: " + item.alternative;

    document.getElementById("startPose").innerHTML =
        pose(item.start, item.chair, item.name + " start position");

    document.getElementById("movePose").innerHTML =
        pose(item.move, item.chair, item.name + " movement position");
}

routine.forEach((item, i) => {
    const option = document.createElement("option");

    option.value = i;
    option.textContent = item.name;

    exercise.appendChild(option);
});

exercise.onchange = () => {
    current = Number(exercise.value);
    render();
};

duration.onchange = reset;

document.getElementById("start").onclick = () => {
    if (interval !== null) return;

    if (remaining <= 0) reset();

    endTime = performance.now() + remaining;

    document.getElementById("message").textContent =
        "Move slowly at a comfortable pace.";

    interval = setInterval(() => {
        remaining = Math.max(0, endTime - performance.now());
        showTime();

        if (remaining <= 0) {
            clearInterval(interval);
            interval = null;

            document.getElementById("message").textContent =
                "Time complete. Rest or choose the next exercise.";
        }
    }, 150);
};

document.getElementById("pause").onclick = () => {
    pause();

    document.getElementById("message").textContent =
        "Paused. Take your time.";
};

document.getElementById("next").onclick = () => {
    current = (current + 1) % routine.length;
    render();
};

document.getElementById("restart").onclick = reset;

render();
</script>
</body>
</html>
"""


def show_exercise():
    st.subheader("🌿 Gentle movement")

    st.info(
        "These are general beginner movement ideas, not a personalized "
        "exercise plan. Use a stable chair or support when needed. "
        "Skip movements that are uncomfortable. Stop if you experience "
        "pain, dizziness or unusual shortness of breath."
    )

    exercise_page = EXERCISE_HTML.replace(
        "__ROUTINE__",
        json.dumps(EXERCISES),
    )

    components.html(
        exercise_page,
        height=900,
        scrolling=True,
    )


# ---------------------------------------------------------
# Relaxation activities
# ---------------------------------------------------------

RELAX_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
body {
    margin: 0;
    text-align: center;
    font-family: "Trebuchet MS", sans-serif;
    color: #294538;
}

.box {
    padding: 20px;
    background: #f0e8f6;
    border-radius: 22px;
}

.circle {
    width: 125px;
    height: 125px;
    border-radius: 50%;
    background: #c8a9dc;
    margin: 35px auto;
    display: grid;
    place-items: center;
    color: #3f2850;
    font-weight: bold;
    border: 8px solid #decaeb;
}

.playing {
    animation: breathe 8s ease-in-out infinite;
}

@keyframes breathe {
    0%,100% { transform: scale(.85); }
    50% { transform: scale(1.25); }
}

button {
    padding: 12px 20px;
    font: inherit;
    border-radius: 12px;
    border: 1px solid #76518a;
    color: white;
    background: #76518a;
    cursor: pointer;
}

@media(prefers-reduced-motion: reduce) {
    .playing { animation: none; }
}
</style>
<meta name="viewport" content="width=device-width, initial-scale=1.0">


<style>

/* MOODBLOOM_RESPONSIVE_RELAX_V1 */

* {

    box-sizing: border-box;

}

body {

    width: 100%;

    margin: 0;

}

.box {

    width: 100%;

    max-width: 100%;

}

button {

    max-width: 100%;

    min-height: 46px;

}

@media(max-width: 500px) {

    .box {

        padding: 14px;

        border-radius: 18px;

    }

    .circle {

        width: 115px;

        height: 115px;

        margin: 30px auto;

    }

    p {

        font-size: 14px;

        line-height: 1.6;

    }

    button {

        width: 100%;

        font-size: 15px;

    }

}

</style>


</head>

<body>
<div class="box">
    <h3>A quiet moment</h3>

    <div id="circle" class="circle">Ready</div>

    <button id="toggle">Start a minute</button>

    <p id="message" role="status">
        Breathe naturally. The circle is an optional visual guide.
    </p>
</div>

<script>
const circle = document.getElementById("circle");
const toggle = document.getElementById("toggle");
const message = document.getElementById("message");

let interval = null;
let endTime = 0;

function stop(done) {
    clearInterval(interval);
    interval = null;

    circle.classList.remove("playing");
    circle.textContent = done ? "Finished" : "Ready";
    toggle.textContent = "Start a minute";

    message.textContent = done
        ? "Your quiet minute is complete."
        : "Take your time. You can stop whenever you want.";
}

toggle.onclick = () => {
    if (interval !== null) {
        stop(false);
        return;
    }

    endTime = Date.now() + 60000;

    circle.classList.add("playing");
    circle.textContent = "60 seconds";
    toggle.textContent = "Stop";

    message.textContent = "Sit comfortably and breathe at your own pace.";

    interval = setInterval(() => {
        const seconds = Math.max(0, Math.ceil((endTime - Date.now()) / 1000));

        circle.textContent = seconds + " seconds";

        if (seconds <= 0) stop(true);
    }, 250);
};
</script>
</body>
</html>
"""


def show_relax():
    st.subheader("☁️ A little space to pause")

    left, right = st.columns(2)

    with left:
        components.html(
            RELAX_HTML,
            height=395,
            scrolling=True,
        )

    with right:
        card(
            "Notice your surroundings",
            "Find five things you can see, four things you can feel, "
            "and three sounds you can hear. Skip any part you prefer.",
            "#FFFFFF",
        )

        card(
            "A screen-free moment",
            "Rest your eyes for a little while and look at something "
            "in the distance.",
            "#FCE8EF",
        )

        card(
            "A small appreciation",
            "Think of one ordinary thing you enjoyed today. "
            "It can be as simple as a warm drink.",
            "#E0F0E3",
        )


def show_library():
    st.header("Explore activities")

    st.caption(
        "Find an idea that fits your available time and energy."
    )

    with st.container(border=True):
        cols = st.columns([2, 1, 1])

        with cols[0]:
            search = st.text_input(
                "Search the activity library",
                placeholder="Try puzzle, snack, music or stretch",
                key="library_search",
            )

        with cols[1]:
            time = st.selectbox(
                "Available time",
                [5, 10, 15, 30, 60, 120, 240],
                index=6,
                format_func=lambda n: f"Up to {n} min",
                key="library_time",
            )

        with cols[2]:
            effort = st.selectbox(
                "Effort",
                ["Any", "Low", "Medium"],
                key="library_effort",
            )

        category = st.selectbox(
            "Choose an activity",
            ["All activities"] + ACTIVITIES,
            format_func=lambda value: (
                f"{ICONS[value]} {value}"
                if value in ICONS
                else value
            ),
            key="explore_category",
        )

    filtered = []

    for item in LIBRARY:
        group, title, minutes, level = item

        searchable = (
            f"{group} {title} {' '.join(IDEAS[group])}"
        ).lower()

        if search.strip().lower() not in searchable:
            continue

        if minutes > time:
            continue

        if effort != "Any" and effort != level:
            continue

        if category != "All activities" and category != group:
            continue

        filtered.append(item)

    if category == "All activities":
        st.subheader(f"{len(filtered)} activity ideas")

        if not filtered:
            st.info(
                "No matching activities. Try different search words "
                "or a longer time filter."
            )

        cols = st.columns(3)

        for i, (group, title, minutes, level) in enumerate(filtered):
            with cols[i % 3]:
                with st.container(border=True):
                    st.markdown(f"### {ICONS[group]} {title}")
                    st.caption(
                        f"{group} · {minutes} min · {level} effort"
                    )

                    st.button(
                        f"Open {group.lower()}",
                        key=f"library_{group}_{i}",
                        on_click=navigate,
                        args=("Explore", group),
                        use_container_width=True,
                    )

        return

    if filtered:
        with st.expander(
            f"Matching {category.lower()} ideas ({len(filtered)})"
        ):
            for _, title, minutes, level in filtered:
                st.write(f"• {title} — {minutes} min, {level} effort")
    else:
        st.caption(
            "No library ideas matched these filters. "
            "The full activity tool is still available below."
        )

    st.divider()

    if category in MEDIA_SUGGESTIONS:
        show_media(category)

    elif category == "Drawing":
        show_drawing()

    elif category == "Food":
        show_food()

    elif category == "Exercise":
        show_exercise()

    elif category == "Games":
        st.subheader("🎮 A playful little break")

        components.html(
            read_asset("game_arcade.html"),
            height=800,
            scrolling=True,
        )

    elif category == "Relax":
        show_relax()


# ---------------------------------------------------------
# Journal
# ---------------------------------------------------------

PROMPTS = [
    "What is one small thing you noticed today?",
    "What would make tomorrow a little easier?",
    "What is something you would like to remember?",
    "What are you looking forward to?",
    "Describe a place where you enjoy spending time.",
    "What would you say to a friend having a similar day?",
]


def show_journal():
    st.header("Your journal")

    st.warning(
        "This version has no individual sign-in. "
        "On a public deployment, entries are shared with other visitors. "
        "Use fictional sample notes rather than private information."
    )

    if "journal_prompt" not in st.session_state:
        st.session_state["journal_prompt"] = PROMPTS[0]

    with st.container(border=True):
        st.markdown("**A little writing inspiration**")

        st.write(st.session_state["journal_prompt"])

        if st.button("Another prompt"):
            choices = [
                item for item in PROMPTS
                if item != st.session_state["journal_prompt"]
            ]

            st.session_state["journal_prompt"] = random.choice(choices)

            st.rerun()

    with st.form("new_journal", clear_on_submit=True):
        st.subheader("Write a reflection")

        day = st.date_input(
            "Journal date",
            TODAY,
            max_value=TODAY,
        )

        title = st.text_input(
            "Title",
            max_chars=150,
            placeholder="A little reflection",
        )

        note = st.text_area(
            "Your note",
            height=210,
            max_chars=10000,
            placeholder="Write something you would like to remember…",
        )

        if st.form_submit_button(
            "Save reflection",
            type="primary",
        ):
            if not note.strip():
                st.error("Please write a note before saving.")
            else:
                db.save_journal(day, title, note)
                flash("Your reflection has been saved.")
                st.rerun()

    st.subheader("Saved reflections")

    query = st.text_input(
        "Search saved notes",
        placeholder="Search titles or note text",
        key="journal_query",
    ).strip().lower()

    matches = [
        entry for entry in journals
        if query in (
            entry["title"] + " " + entry["note"]
        ).lower()
    ]

    if not matches:
        st.info("No matching reflections yet.")

    for entry in matches:
        record_id = entry["id"]

        with st.expander(
            f"{entry['day']} · {entry['title']}"
        ):
            st.text(entry["note"])

            with st.form(f"journal_edit_{record_id}"):
                edited_day = st.date_input(
                    "Date",
                    as_date(entry["day"]),
                    max_value=TODAY,
                    key=f"journal_day_{record_id}",
                )

                edited_title = st.text_input(
                    "Edit title",
                    entry["title"],
                    max_chars=150,
                    key=f"journal_title_{record_id}",
                )

                edited_note = st.text_area(
                    "Edit note",
                    entry["note"],
                    height=170,
                    max_chars=10000,
                    key=f"journal_note_{record_id}",
                )

                if st.form_submit_button("Update note"):
                    if not edited_note.strip():
                        st.error("A note cannot be empty.")
                    else:
                        try:
                            db.save_journal(
                                edited_day,
                                edited_title,
                                edited_note,
                                record_id,
                            )
                        except ValueError as error:
                            st.error(str(error))
                        else:
                            flash("Reflection updated.")
                            st.rerun()

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"journal_confirm_{record_id}",
            )

            if st.button(
                "Delete note",
                disabled=not confirm,
                key=f"journal_delete_{record_id}",
            ):
                db.delete_journal(record_id)
                flash("Reflection deleted.")
                st.rerun()


# ---------------------------------------------------------
# Mood calendar
# ---------------------------------------------------------

def show_calendar():
    st.header("Mood calendar")

    st.caption(
        "Each day shows its most recently saved check-in. "
        "The count indicates multiple entries."
    )

    if not checkins:
        st.info("Save a check-in to start your calendar.")

    dates = [
        as_date(entry["day"])
        for entry in checkins
    ]

    earliest = min(dates + [TODAY])

    left, right = st.columns(2)

    with left:
        year = st.selectbox(
            "Year",
            list(range(TODAY.year, earliest.year - 1, -1)),
        )

    with right:
        month = st.selectbox(
            "Month",
            list(range(1, 13)),
            index=TODAY.month - 1,
            format_func=lambda n: calendar.month_name[n],
        )

    grouped = {}

    for entry in checkins:
        grouped.setdefault(
            entry["day"], []
        ).append(entry)

    colors = {
        1: "#e9d9f4",
        2: "#d7e9f8",
        3: "#f5edcd",
        4: "#f9d9e7",
        5: "#d5edd7",
    }

    result = """
    <div class="calendar-wrap">
    <table class="mood-calendar">
    <thead>
    <tr>
    """

    for weekday in [
        "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"
    ]:
        result += f"<th scope='col'>{weekday}</th>"

    result += "</tr></thead><tbody>"

    weeks = calendar.Calendar(firstweekday=0).monthdayscalendar(
        year, month
    )

    for week in weeks:
        result += "<tr>"

        for number in week:
            if number == 0:
                result += "<td></td>"
                continue

            key = date(year, month, number).isoformat()
            entries = grouped.get(key, [])

            if not entries:
                result += (
                    '<td style="background:#f5f8f4">'
                    f'<div class="day">{number}</div>'
                    '<small>No entry</small></td>'
                )

                continue

            mood = int(entries[0]["mood"])

            result += (
                f'<td style="background:{colors[mood]}">'
                f'<div class="day">{number}</div>'
                f'<div class="face">{detailed_icon(entries[0])}</div>'
                f'<small>{detailed_emotion(entries[0])} · {len(entries)}</small>'
                '</td>'
            )

        result += "</tr>"

    result += "</tbody></table></div>"

    with st.container(border=True):
        st.markdown(
            result,
            unsafe_allow_html=True,
        )

    st.write(
        " · ".join(
            mood_label(value)
            for value in MOODS
        )
    )

    matching = [
        entry for entry in checkins
        if entry["day"].startswith(f"{year}-{month:02d}")
    ]

    st.subheader("Check-ins this month")

    if not matching:
        st.info("There are no check-ins for this month.")
        return

    for entry in matching:
        st.write(
            f"**{entry['day']}** · "
            f"{mood_label(entry['mood'])} · "
            f"{entry['recommendation']}"
        )


# ---------------------------------------------------------
# Analytics
# ---------------------------------------------------------

def show_analytics():
    st.header("Your patterns")

    st.caption(
        "A descriptive look at your saved check-ins. "
        "These charts do not measure health or establish cause and effect."
    )

    if not checkins:
        st.info(
            "Save a check-in to begin exploring your patterns."
        )
        return

    frame = pd.DataFrame(checkins)

    frame["day"] = pd.to_datetime(frame["day"])

    period = st.selectbox(
        "Time period",
        ["Last 7 days", "Last 30 days", "Last 90 days", "All time"],
        index=3,
    )

    days = {
        "Last 7 days": 7,
        "Last 30 days": 30,
        "Last 90 days": 90,
    }

    if period in days:
        cutoff = pd.Timestamp(
            TODAY - timedelta(days=days[period] - 1)
        )

        frame = frame[frame["day"] >= cutoff]

    if frame.empty:
        st.info("No check-ins in this time period.")
        return

    frame = frame.sort_values(["day", "id"])

    cols = st.columns(4)

    cols[0].metric("Check-ins", len(frame))

    cols[1].metric(
        "Average mood",
        f"{frame['mood'].mean():.1f} / 5",
    )

    cols[2].metric(
        "Average energy",
        f"{frame['energy'].mean():.1f} / 10",
    )

    cols[3].metric(
        "Average sleep",
        f"{frame['sleep'].mean():.1f} h",
    )

    daily = (
        frame.groupby("day", as_index=False)[
            ["mood", "energy", "stress", "social", "sleep"]
        ]
        .mean()
    )

    with st.container(border=True):
        mood_chart = px.line(
            daily,
            x="day",
            y="mood",
            markers=True,
            title="Daily average mood",
            labels={
                "day": "Date",
                "mood": "Mood",
            },
        )

        mood_chart.update_traces(
            line_color="#865a9e",
            marker_size=9,
        )

        mood_chart.update_yaxes(
            range=[0.8, 5.2],
            tickvals=[1, 2, 3, 4, 5],
            ticktext=list(MOODS.values()),
        )

        plot_chart(mood_chart)

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            other = daily.melt(
                id_vars=["day"],
                value_vars=["energy", "stress", "social"],
                var_name="Measure",
                value_name="Score",
            )

            other["Measure"] = other["Measure"].map({
                "energy": "Energy",
                "stress": "Stress",
                "social": "Social interaction",
            })

            fig = px.line(
                other,
                x="day",
                y="Score",
                color="Measure",
                markers=True,
                title="Energy, stress and social interaction",
                color_discrete_sequence=[
                    "#397851",
                    "#ad486c",
                    "#76518a",
                ],
                labels={"day": "Date"},
            )

            fig.update_yaxes(range=[0, 10.5])

            plot_chart(fig)

    with right:
        with st.container(border=True):
            sleep_chart = px.bar(
                daily,
                x="day",
                y="sleep",
                title="Average sleep by day",
                labels={
                    "day": "Date",
                    "sleep": "Hours",
                },
                color_discrete_sequence=["#568768"],
            )

            plot_chart(sleep_chart)

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            counts = (
                frame["mood"]
                .value_counts()
                .reindex([1, 2, 3, 4, 5], fill_value=0)
                .rename_axis("mood")
                .reset_index(name="Count")
            )

            counts["Mood"] = counts["mood"].map(MOODS)

            fig = px.bar(
                counts,
                x="Mood",
                y="Count",
                title="Mood distribution",
                text="Count",
                color_discrete_sequence=["#9a70ae"],
            )

            plot_chart(fig)

    with right:
        with st.container(border=True):
            activity_counts = (
                frame["recommendation"]
                .value_counts()
                .rename_axis("Activity")
                .reset_index(name="Count")
            )

            fig = px.bar(
                activity_counts,
                x="Count",
                y="Activity",
                orientation="h",
                title="Suggested activities",
                text="Count",
                color_discrete_sequence=["#568768"],
            )

            plot_chart(fig)

    with st.expander("View the underlying daily values"):
        st.dataframe(
            daily.round(2),
            use_container_width=True,
            hide_index=True,
        )

    st.caption(
        "Daily charts average all check-ins saved on a date. "
        "Summary figures count each saved check-in separately."
    )


# ---------------------------------------------------------
# Predictions and model explanations
# ---------------------------------------------------------

def show_predictions():
    st.header("Prediction history")

    st.caption(
        "Review how activity suggestions were generated "
        "and manage saved check-ins."
    )

    with st.expander("How the local teaching models work"):
        card(
            "Decision Tree",
            "Learns a sequence of simple questions, such as whether "
            "free time is above a certain value, and follows the answers "
            "toward an activity.",
            "#E6F2E8",
        )

        card(
            "Random Forest",
            "Combines many small decision trees trained on different "
            "samples of the teaching data.",
            "#F0E6F7",
        )

        card(
            "K-Means",
            "Groups similar fictional check-ins using scaled numerical "
            "values. The most common activity within the closest group "
            "becomes its suggestion.",
            "#FCE8EF",
        )

        st.write(
            "The three suggestions are combined by a simple vote. "
            "The Random Forest breaks ties. A selected activity "
            "preference overrides the vote."
        )

        st.write(
            "The models train on the included fictional dataset, "
            "not on personal journal entries or saved check-ins."
        )

        st.warning(
            "This is a student machine-learning demonstration. "
            "The small synthetic dataset is not representative of "
            "real people. No clinical validity or real-world "
            "prediction accuracy is claimed."
        )

        importance = model.feature_importance()

        fig = px.bar(
            importance,
            x="Importance",
            y="Feature",
            orientation="h",
            title="Random Forest feature importance in the teaching data",
            labels={
                "Importance": "Relative importance (%)",
                "Feature": "Input feature",
            },
            color_discrete_sequence=["#76518a"],
        )

        plot_chart(fig)

        st.caption(
            "Feature importance describes this fitted teaching model, "
            "not causes of mood or wellbeing."
        )

        st.write(
            f"Teaching dataset: {len(model.dataset)} fictional rows."
        )

        st.download_button(
            "Download teaching dataset",
            data=(BASE_DIR / "dataset.csv").read_bytes(),
            file_name="MoodBloom-teaching-dataset.csv",
            mime="text/csv",
        )

    if not checkins:
        st.info("Save a check-in to create prediction history.")
        return

    filter_activity = st.selectbox(
        "Filter suggestions",
        ["All"] + ACTIVITIES,
        key="history_filter",
    )

    matches = [
        entry for entry in checkins
        if filter_activity == "All"
        or entry["recommendation"] == filter_activity
    ]

    if not matches:
        st.info("No saved check-ins match this activity.")
        return

    for entry in matches:
        record_id = entry["id"]

        heading = (
            f"{entry['day']} · "
            f"{mood_label(entry['mood'])} · "
            f"{entry['recommendation']} · "
            f"#{record_id}"
        )

        with st.expander(heading):
            cols = st.columns(3)

            cols[0].metric(
                "Decision Tree",
                entry["tree_result"],
            )

            cols[1].metric(
                "Random Forest",
                entry["forest_result"],
            )

            cols[2].metric(
                "K-Means group idea",
                entry["cluster_result"],
            )

            st.write(
                f"**Final suggestion:** {entry['recommendation']}"
            )

            st.write(entry["explanation"])

            st.caption(
                f"Model: {entry['model_version']} · "
                f"Group {entry['cluster_id'] + 1} · "
                f"Originally saved: {entry['created_at']}"
            )

            st.write(
                f"Energy: {entry['energy']}/10 · "
                f"Stress: {entry['stress']}/10 · "
                f"Social interaction: {entry['social']}/10"
            )

            st.write(
                f"Sleep: {entry['sleep']} h · "
                f"Free time: {entry['free_time']} min · "
                f"Preference: {entry['preference']}"
            )

            st.divider()

            edit = st.checkbox(
                "Edit this check-in",
                key=f"edit_toggle_{record_id}",
            )

            if edit:
                st.caption(
                    "Updating the check-in recalculates its suggestion "
                    "and replaces the previous prediction."
                )

                checkin_form(entry)

            confirm = st.checkbox(
                "Confirm deletion of this check-in",
                key=f"checkin_confirm_{record_id}",
            )

            if st.button(
                "Delete check-in",
                key=f"delete_checkin_{record_id}",
                disabled=not confirm,
            ):
                db.delete_checkin(record_id)

                flash("Check-in deleted.")
                st.rerun()


# ---------------------------------------------------------
# Profile
# ---------------------------------------------------------

def show_profile():
    st.header("Your profile")

    left, right = st.columns([1, 1])

    with left:
        with st.form("profile_form"):
            st.subheader("Make it yours")

            name = st.text_input(
                "Display name",
                value=profile["name"],
                max_chars=80,
            )

            flower_name = st.text_input(
                "Flower companion name",
                value=profile["flower_name"],
                max_chars=80,
            )

            st.caption(
                "Use a nickname rather than personal information "
                "on a public demo."
            )

            if st.form_submit_button(
                "Save profile",
                type="primary",
            ):
                db.update_profile(
                    name,
                    flower_name,
                )

                flash("Profile updated.")
                st.rerun()

    with right:
        with st.container(border=True):
            st.subheader(profile["flower_name"])

            latest = latest_checkin()
            mood = latest["mood"] if latest else 3

            life = read_bloom_life()

            bloom_dashboard(
                profileOnly=True,
                name=str(profile["name"]),
                flowerName=str(profile["flower_name"]),
                emotion=detailed_emotion(latest),
                mood=mood,
                growth=bloom_growth(life),
                condition=bloom_condition(life),
                history=[],
                days=0,
                sleep=None,
                energy=None,
                today=TODAY.isoformat(),
                quote=QUOTES[mood],
                activity="Relax",
                key="profile_pastel_flower",
                default=None,
            )

            st.write(
                f"💧 Watered {profile['water']} times"
            )

            st.write(
                f"☀️ Sunlight given {profile['sunlight']} times"
            )

            st.write(
                f"🌱 Plant food given {profile['food']} times"
            )

    cols = st.columns(3)

    cols[0].metric(
        "Saved check-ins",
        len(checkins),
    )

    cols[1].metric(
        "Reflections",
        len(journals),
    )

    cols[2].metric(
        "Days recorded",
        len({
            entry["day"]
            for entry in checkins
        }),
    )


# ---------------------------------------------------------
# Settings, privacy and export
# ---------------------------------------------------------

def show_settings():
    st.header("Settings and privacy")

    with st.container(border=True):
        st.subheader("About MoodBloom")

        st.write(
            "MoodBloom is a student project for mood logging, "
            "activity discovery and learning about machine learning."
        )

        st.write(
            "It does not diagnose, treat, monitor or provide "
            "mental-health care. Its suggestions are recreational ideas, "
            "not clinical or medical advice."
        )

        st.write(
            "If you need health support, contact an appropriate "
            "qualified professional. In an emergency, contact your "
            "local emergency services."
        )

    with st.container(border=True):
        st.subheader("Data storage")

        backend = (
            "SQLite database on the application server"
            if db.is_sqlite
            else "Configured PostgreSQL database"
        )

        st.write(f"Current storage: **{backend}**")

        st.write(
            "Saved information includes your profile, check-ins, "
            "activity suggestions, flower care counts and journal notes."
        )

        st.write(
            "No external AI service is used. The teaching models "
            "run on the application server."
        )

        st.warning(
            "There is no sign-in or account isolation in this version. "
            "Anyone with access to the same deployment can read, "
            "edit, export or delete its shared profile and records. "
            "Do not enter sensitive information on a public demo."
        )

        if db.is_sqlite:
            st.info(
                "On hosted services, SQLite files may be lost when "
                "the application is restarted, redeployed or recreated. "
                "Use PostgreSQL for durable hosted storage."
            )

    with st.container(border=True):
        st.subheader("Export your information")

        export = db.export_all()

        st.download_button(
            "Download all data as JSON",
            data=json.dumps(
                export,
                ensure_ascii=False,
                indent=2,
            ).encode("utf-8"),
            file_name="MoodBloom-export.json",
            mime="application/json",
            use_container_width=True,
        )

        cols = st.columns(2)

        with cols[0]:
            st.download_button(
                "Download check-ins as CSV",
                data=safe_csv(checkins),
                file_name="MoodBloom-checkins.csv",
                mime="text/csv",
                disabled=not checkins,
                use_container_width=True,
            )

        with cols[1]:
            st.download_button(
                "Download journal as CSV",
                data=safe_csv(journals),
                file_name="MoodBloom-journal.csv",
                mime="text/csv",
                disabled=not journals,
                use_container_width=True,
            )

        st.caption(
            "Exports may contain personal information. "
            "Keep downloaded files somewhere appropriate."
        )

    with st.container(border=True):
        st.subheader("Accessibility")

        st.write(
            "Animations follow your device's reduced-motion preference. "
            "Use your browser zoom controls for larger text."
        )

        st.write(
            "Charts include underlying data where appropriate. "
            "The freehand canvas requires a pointing device, "
            "and some arcade games rely on sight, color or timing."
        )

    with st.container(border=True):
        st.subheader("Reset saved data")

        st.error(
            "This permanently deletes all shared check-ins, predictions "
            "and journal entries, and resets the profile and flower."
        )

        confirmation = st.text_input(
            "Type DELETE to confirm",
            key="reset_confirmation",
        )

        agreed = st.checkbox(
            "I understand that this affects every visitor "
            "using this shared database."
        )

        if st.button(
            "Delete all saved data",
            disabled=confirmation != "DELETE" or not agreed,
            type="primary",
        ):
            db.clear_all()

            with db.engine.begin() as connection:
                connection.execute(bloom_life.delete())

            st.session_state.clear()

            flash("All saved data has been reset.")

            st.rerun()


# ---------------------------------------------------------
# Header and application routing
# ---------------------------------------------------------

st.markdown(
    """
    <div class="brand">
        <div class="logo" aria-hidden="true">🌷</div>
        <div>
            <h1>MoodBloom</h1>
            <p>Check in gently. Discover something lovely.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="privacy">
        <strong>Student project · Shared profile</strong> —
        This app has no sign-in. On a public demo, use sample data
        and avoid private journal entries. Suggestions are activity
        ideas, not clinical advice.
    </div>
    """,
    unsafe_allow_html=True,
)

PAGES = [
    "Home",
    "Explore",
    "Journal",
    "Calendar",
    "Analytics",
    "Predictions",
    "Profile",
    "Settings",
]



# =====================================================
# MOODBLOOM_INTERACTIVE_UPGRADE
# =====================================================

import time as bloom_time
import math as bloom_math

from sqlalchemy import (
    Table as BloomTable,
    Column as BloomColumn,
    Integer as BloomInteger,
    Float as BloomFloat,
    MetaData as BloomMetadata,
    select as bloom_select,
    insert as bloom_insert,
    update as bloom_update,
)

from database import profiles as bloom_profiles


st.markdown(
"""
<style>
.stApp {
    background: #e7ebdd !important;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1200px !important;
    background: white;
    border-radius: 32px;
    padding: 24px 28px 30px !important;
    width: calc(100% - 46px);
    margin: 25px auto 45px !important;
    box-shadow: 0 16px 50px #3b4c2712;
}

.brand {
    margin: 0 0 8px;
    gap: 10px;
}

.brand h1 {
    color: #24272b !important;
    font-size: 25px !important;
    letter-spacing: -.7px;
}

.brand p {
    font-size: 12px;
}

.logo {
    background: linear-gradient(130deg,#e4f484,#f8d1e9);
    width: 46px;
    height: 46px;
    font-size: 26px;
    border-radius: 16px;
}

.privacy {
    font-size: 12px !important;
    padding: 9px 12px !important;
    margin: 5px 0 8px !important;
    border-radius: 13px !important;
    background: #fff6df !important;
}

.st-key-main_nav {
    padding: 5px 7px !important;
    border: 1px solid #eceee8 !important;
    background: #fafbf8 !important;
    border-radius: 20px !important;
    box-shadow: none !important;
}

.st-key-main_nav [role="radiogroup"] {
    gap: 4px !important;
    justify-content: space-evenly;
}

.st-key-main_nav [role="radiogroup"] label {
    background: transparent !important;
    padding: 6px 12px !important;
    border-radius: 20px !important;
    min-height: 39px !important;
}

.st-key-main_nav [role="radiogroup"] label p {
    font-size: 13px !important;
}

.st-key-main_nav [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(
        100deg, #e2ef84, #f6d6eb
    ) !important;
    box-shadow: none !important;
}

.st-key-main_nav [role="radiogroup"]
label:has(input:checked) p {
    color: #24272b !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 25px !important;
    color: #24272b !important;
}

h3 {
    font-size: 19px !important;
    color: #293329 !important;
}

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stForm"] {
    border-radius: 23px !important;
    box-shadow: none !important;
    border-color: #e5e8e1 !important;
}

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button,
.stLinkButton > a {
    min-height: 42px !important;
    border-radius: 19px !important;
    transition: all .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
}

button[kind="primary"],
button[kind="primaryFormSubmit"] {
    background: #435d34 !important;
    color: #fff !important;
    border-color: #435d34 !important;
}

[data-testid="stMetric"] {
    border-radius: 22px !important;
    background: #f3f6ed !important;
    box-shadow: none !important;
}

[data-testid="stMetricValue"] {
    font-size: 26px !important;
}

[data-testid="stCaptionContainer"] {
    color: #555e52 !important;
}

.footer {
    font-size: 12px !important;
    padding: 15px 0 0 !important;
}

@media(max-width: 740px) {
    [data-testid="stMainBlockContainer"] {
        width: calc(100% - 14px);
        margin: 7px auto !important;
        padding: 15px 12px 20px !important;
        border-radius: 22px;
    }

    .brand h1 {
        font-size: 23px !important;
    }

    .st-key-main_nav [role="radiogroup"] label {
        padding: 5px 8px !important;
    }
}

@media(prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation: none !important;
        transition: none !important;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# Load the local interactive browser component.
bloom_dashboard = components.declare_component(
    "moodbloom_dashboard",
    path=str(BASE_DIR / "bloom_widget"),
)


# New table for the flower's lifecycle.
# Existing profile, journal and check-in tables are preserved.
bloom_meta = BloomMetadata()

bloom_life = BloomTable(
    "bloom_pet_lifecycle",
    bloom_meta,
    BloomColumn("id", BloomInteger, primary_key=True),
    BloomColumn("growth", BloomInteger, nullable=False),
    BloomColumn("last_care", BloomFloat, nullable=False),
)


@st.cache_resource
def initialize_bloom_lifecycle(_engine):
    bloom_meta.create_all(_engine)
    return True


initialize_bloom_lifecycle(db.engine)


def bloom_condition(row):
    if not row:
        return "healthy"

    elapsed = max(
        0,
        bloom_time.time() - float(row["last_care"]),
    )

    days = elapsed / 86400

    if days >= 7:
        return "dormant"

    if days >= 3:
        return "wilted"

    return "healthy"


def read_bloom_life():
    with db.engine.connect() as connection:
        result = connection.execute(
            bloom_select(bloom_life).where(
                bloom_life.c.id == 1
            )
        ).mappings().first()

    if result:
        return dict(result)

    return None


def bloom_growth(row):
    if bloom_condition(row) == "dormant":
        return 0

    if row:
        return max(0, min(100, int(row["growth"])))

    # Start with a young flowering plant so a new visitor
    # can immediately see a mood-responsive companion.
    return 65


def bloom_care(action):
    if action not in ("water", "sunlight", "food"):
        raise ValueError("Invalid care action.")

    points = {
        "water": 8,
        "sunlight": 6,
        "food": 10,
    }

    now = bloom_time.time()

    with db.engine.begin() as connection:
        column = bloom_profiles.c[action]

        # Atomic counter update.
        result = connection.execute(
            bloom_update(bloom_profiles)
            .where(bloom_profiles.c.id == 1)
            .values({action: column + 1})
        )

        if result.rowcount == 0:
            raise ValueError("Profile not found.")

        row = connection.execute(
            bloom_select(bloom_life).where(
                bloom_life.c.id == 1
            )
        ).mappings().first()

        old_condition = bloom_condition(row)
        old_growth = bloom_growth(row)

        new_growth = min(
            100,
            old_growth + points[action],
        )

        values = {
            "growth": new_growth,
            "last_care": now,
        }

        if row:
            connection.execute(
                bloom_update(bloom_life)
                .where(bloom_life.c.id == 1)
                .values(**values)
            )
        else:
            connection.execute(
                bloom_insert(bloom_life)
                .values(id=1, **values)
            )

    return {
        "fullBloom": old_growth < 100 and new_growth == 100,
        "revived": old_condition == "dormant",
    }


def validate_bloom_checkin(event_data):
    limits = {
        "mood": (1, 5),
        "energy": (1, 10),
        "stress": (1, 10),
        "social": (1, 10),
        "sleep": (0, 24),
        "free_time": (5, 240),
    }

    values = {}

    for field, (minimum, maximum) in limits.items():
        number = float(event_data[field])

        if not bloom_math.isfinite(number):
            raise ValueError("Invalid numerical value.")

        if not minimum <= number <= maximum:
            raise ValueError("An input is outside its allowed range.")

        if field != "sleep" and not number.is_integer():
            raise ValueError("A whole number is required.")

        values[field] = (
            number if field == "sleep" else int(number)
        )

    preference = event_data["preference"]

    if preference not in ["Surprise me"] + ACTIVITIES:
        raise ValueError("Invalid activity preference.")

    selected_date = date.fromisoformat(
        str(event_data["day"])
    )

    if selected_date > TODAY:
        raise ValueError("Future dates are not allowed.")

    emotion = event_data.get("emotion", "Okay")

    if emotion not in DETAILED_MOODS:
        raise ValueError("Unknown emotion.")

    values["emotion"] = emotion

    values["preference"] = preference
    values["day"] = selected_date.isoformat()

    return values




# =====================================================
# PASTEL_GARDEN_EDITION
# =====================================================

DETAILED_MOODS = {
    "Happy": (5, "😄"),
    "Loved": (5, "🥰"),
    "Excited": (5, "🤩"),
    "Peaceful": (4, "😌"),
    "Tired": (3, "😴"),
    "Okay": (3, "😐"),
    "Sad": (2, "😢"),
    "Lonely": (2, "🥺"),
    "Anxious": (2, "😰"),
    "Angry": (2, "😡"),
    "Stressed": (2, "😣"),
    "Overwhelmed": (1, "😵‍💫"),
}

DEFAULT_EMOTIONS = {
    1: "Overwhelmed",
    2: "Sad",
    3: "Okay",
    4: "Peaceful",
    5: "Happy",
}


def detailed_emotion(record):
    if not record:
        return "Okay"

    saved = record.get("emotion")

    if saved in DETAILED_MOODS:
        return saved

    return DEFAULT_EMOTIONS.get(
        int(record["mood"]),
        "Okay",
    )


def detailed_icon(record):
    return DETAILED_MOODS[
        detailed_emotion(record)
    ][1]


st.markdown(
"""
<style>

.stApp {
    background:
        radial-gradient(
            ellipse at 12% 15%,
            #f9deec 0%,
            transparent 40%
        ),
        radial-gradient(
            ellipse at 88% 80%,
            #d4eff6 0%,
            transparent 45%
        ),
        linear-gradient(
            140deg,
            #e5dff6,
            #eee8f9 45%,
            #e7f0ef
        ) !important;
}

[data-testid="stMainBlockContainer"] {
    width: calc(100% - 32px) !important;
    max-width: 1080px !important;
    margin: 28px auto 34px !important;
    padding: 19px 23px 22px !important;
    border-radius: 29px !important;
    background: rgba(255, 252, 253, .89) !important;
    border: 1px solid rgba(255,255,255,.95);
    box-shadow:
        0 14px 42px rgba(88,65,117,.10),
        inset 0 1px 0 white !important;
}

.stApp,
.stApp p,
.stApp label {
    font-family:
        "Trebuchet MS",
        "Segoe UI",
        sans-serif;
}

.brand {
    margin: 0 !important;
    padding: 0 3px !important;
    gap: 9px !important;
}

.brand h1 {
    font-family:
        Georgia,
        "Times New Roman",
        serif !important;

    font-size: 27px !important;
    font-weight: 500 !important;
    color: #65477d !important;
    letter-spacing: -.9px !important;
}

.brand p {
    color: #705d79 !important;
    font-size: 12px !important;
    margin: 0 !important;
}

.logo {
    width: 43px !important;
    height: 43px !important;
    font-size: 25px !important;
    border-radius: 50% !important;
    background: linear-gradient(
        135deg,
        #f9dceb,
        #e5dbfa
    ) !important;

    box-shadow:
        inset 0 2px 4px white,
        0 3px 9px #876ea51c;
}

h1,h2,h3,h4 {
    color: #382d46 !important;
}

h2 {
    font-size: 23px !important;
    letter-spacing: -.5px;
}

h3 {
    font-size: 17px !important;
}

.st-key-main_nav {
    background: transparent !important;
    border: none !important;
    padding: 4px 0 !important;
    margin: 0 !important;
}

.st-key-main_nav [role="radiogroup"] {
    display: flex !important;
    flex-wrap: wrap !important;
    justify-content: space-between !important;
    gap: 4px !important;
}

.st-key-main_nav [role="radiogroup"] label {
    border-radius: 14px !important;
    padding: 6px 12px !important;
    min-height: 40px !important;
    background: transparent !important;
    transition: background .18s ease;
}

.st-key-main_nav [role="radiogroup"] label p {
    color: #554263 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

.st-key-main_nav [role="radiogroup"]
label:has(input:checked) {
    background: linear-gradient(
        120deg,
        #eadcff,
        #fce0ee
    ) !important;

    box-shadow: inset 0 -2px #9371bc !important;
}

.st-key-main_nav [role="radiogroup"]
label:hover {
    background: #f1e8fb !important;
}

.st-key-main_nav label:focus-within {
    outline: 3px solid #805ca5 !important;
}

.privacy {
    color: #6d4c30 !important;
    font-size: 12px !important;
    background: #fff5e5 !important;
    border: 1px solid #f0dfc4 !important;
    margin: 2px 0 0 !important;
    padding: 7px 11px !important;
    border-radius: 12px !important;
}

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stForm"] {
    border: 1px solid #eee4f1 !important;
    border-radius: 21px !important;
    background: #ffffffc9 !important;
    box-shadow: 0 4px 12px #80629008 !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        #f2eafb,
        #fcebf2
    ) !important;
    border: 1px solid #ffffff !important;
    border-radius: 19px !important;
    padding: 14px !important;
}

[data-testid="stMetricValue"] {
    color: #563c70 !important;
    font-size: 24px !important;
}

.stButton > button,
.stDownloadButton > button,
.stLinkButton > a,
.stFormSubmitButton > button {
    border-radius: 15px !important;
    border: 1px solid #e0d0ef !important;
    min-height: 42px !important;
    font-size: 14px !important;
}

.stButton > button[kind="secondary"],
.stDownloadButton > button,
.stLinkButton > a {
    background: #f0e7fb !important;
    color: #4f376a !important;
}

button[kind="primary"],
button[kind="primaryFormSubmit"] {
    background: #79549a !important;
    color: white !important;
    border-color: #79549a !important;
}

button[kind="primary"]:hover {
    background: #69448b !important;
}

[data-baseweb="input"],
[data-baseweb="select"] > div,
[data-baseweb="textarea"] {
    background: #fffdfd !important;
    border-color: #dbcae7 !important;
}

[data-testid="stCaptionContainer"] {
    color: #63556d !important;
}

[data-testid="stAlert"] {
    border-radius: 16px !important;
}

.soft-card {
    border-radius: 20px !important;
    border: 1px solid #ece2f1 !important;
    padding: 17px !important;
    min-height: 95px !important;
}

.mood-calendar {
    min-width: 470px !important;
    border-spacing: 5px !important;
}

.mood-calendar td {
    border-radius: 15px !important;
    padding: 6px 3px !important;
    height: 79px !important;
}

.mood-calendar .face {
    font-size: 26px !important;
    filter: drop-shadow(0 3px 2px #76519820);
}

.footer {
    font-size: 12px !important;
    color: #675674 !important;
    padding: 10px 0 0 !important;
}

@media(max-width: 720px) {
    [data-testid="stMainBlockContainer"] {
        width: calc(100% - 12px) !important;
        margin: 6px auto !important;
        padding: 13px 11px 19px !important;
        border-radius: 21px !important;
    }

    .brand h1 {
        font-size: 24px !important;
    }

    .st-key-main_nav [role="radiogroup"] {
        justify-content: center !important;
    }

    .st-key-main_nav [role="radiogroup"] label {
        padding: 6px 9px !important;
    }
}

@media(prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation: none !important;
        transition: none !important;
        scroll-behavior: auto !important;
    }
}

</style>
""",
    unsafe_allow_html=True,
)



def show_interactive_home():
    latest = latest_checkin()

    mood = int(latest["mood"]) if latest else 3

    life = read_bloom_life()

    history_map = {}

    for record in checkins:
        history_map.setdefault(
            record["day"],
            int(record["mood"]),
        )

    emotion_map = {}

    for record in checkins:
        emotion_map.setdefault(
            record["day"],
            detailed_emotion(record),
        )

    history = []

    for offset in range(6, -1, -1):
        day = TODAY - timedelta(days=offset)

        history.append({
            "day": day.strftime("%a"),
            "mood": history_map.get(day.isoformat(), 0),
            "emotion": emotion_map.get(day.isoformat()),
        })

    acknowledgement = st.session_state.get(
        "_bloom_ack"
    )

    event_data = bloom_dashboard(
        name=str(profile["name"])[:80],
        flowerName=str(profile["flower_name"])[:80],
        mood=mood,
        emotion=detailed_emotion(latest),
        growth=bloom_growth(life),
        condition=bloom_condition(life),
        activity=(
            latest["recommendation"]
            if latest
            else "Drawing"
        ),
        history=history,
        quote=QUOTES[mood],
        today=TODAY.isoformat(),
        sleep=latest["sleep"] if latest else None,
        energy=latest["energy"] if latest else None,
        days=len(history_map),
        ack=acknowledgement,
        key="interactive_home",
        default=None,
    )

    if not isinstance(event_data, dict):
        return

    token = event_data.get("token")

    if not isinstance(token, str) or len(token) > 100:
        return

    if token == st.session_state.get("_bloom_event"):
        return

    st.session_state["_bloom_event"] = token

    action = event_data.get("action")

    ack = {
        "token": token,
        "action": action,
    }

    try:
        if action == "checkin":
            values = validate_bloom_checkin(event_data)

            prediction = model.predict(
                values,
                values["preference"],
            )

            db.save_checkin(values, prediction)

            ack["activity"] = prediction["recommendation"]

        elif action == "care":
            care = event_data["care"]

            result = bloom_care(care)

            ack["care"] = care
            ack.update(result)

        elif action == "explore":
            activity = event_data.get("activity")

            if activity not in ACTIVITIES:
                raise ValueError("Invalid activity.")

            st.session_state["_bloom_next_activity"] = activity

        else:
            raise ValueError("Unknown action.")

    except (ValueError, TypeError, KeyError):
        ack["error"] = (
            "Please check your selections and try again."
        )

    except Exception:
        import traceback

        traceback.print_exc()

        ack["error"] = (
            "We couldn't save that action. Please try again."
        )

    st.session_state["_bloom_ack"] = ack

    st.rerun()


# Apply navigation before Streamlit creates the navigation widget.
if "_bloom_next_activity" in st.session_state:
    selected_activity = st.session_state.pop(
        "_bloom_next_activity"
    )

    st.session_state["navigation"] = "Explore"

    st.session_state["explore_category"] = selected_activity

    st.session_state["library_search"] = ""



if "navigation" not in st.session_state:
    st.session_state["navigation"] = "Home"

with st.container(key="main_nav"):
    page = st.radio(
        "Main navigation",
        PAGES,
        horizontal=True,
        key="navigation",
        format_func=lambda page: {
            "Home": "⌂ Home",
            "Explore": "✦ Explore",
            "Journal": "✎ Journal",
            "Calendar": "♡ Calendar",
            "Analytics": "◔ Insights",
            "Predictions": "✧ History",
            "Profile": "❀ Profile",
            "Settings": "⚙ Settings",
        }.get(page, page),
        label_visibility="collapsed",
    )

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

routes = {
    "Home": show_interactive_home,
    "Explore": show_library,
    "Journal": show_journal,
    "Calendar": show_calendar,
    "Analytics": show_analytics,
    "Predictions": show_predictions,
    "Profile": show_profile,
    "Settings": show_settings,
}


# =====================================================
# MOODBLOOM_RESPONSIVE_EDITION_V1
# =====================================================
st.markdown(
    r"""


<style>

/* MOODBLOOM_RESPONSIVE_EDITION_V1 */

/* =====================================================
   COLOUR PALETTE
===================================================== */

:root {

    --mb-purple: #79549a;
    --mb-purple-dark: #563c70;
    --mb-lavender: #eee4f8;
    --mb-pink: #fce4ef;
    --mb-mint: #e0f1e9;
    --mb-blue: #e3f1fc;
    --mb-text: #382d46;
    --mb-muted: #685773;
    --mb-border: #eadff0;
    --mb-white: #fffdfd;

}


/* =====================================================
   MAIN WEBSITE
===================================================== */

.stApp {

    min-width: 0;

    color: #382d46;

    background:

        radial-gradient(
            ellipse at 10% 12%,
            #f9dce9,
            transparent 43%
        ),

        radial-gradient(
            ellipse at 90% 85%,
            #d9eef7,
            transparent 45%
        ),

        linear-gradient(
            135deg,
            #e9e1f7,
            #f1eafa,
            #e3f0eb
        ) !important;

}


.stApp,
.stApp p,
.stApp label {

    font-family:
        "Trebuchet MS",
        "Segoe UI",
        sans-serif;

}


[data-testid="stMainBlockContainer"] {

    box-sizing: border-box !important;

    width: calc(100% - 40px) !important;

    max-width: 1280px !important;

    min-width: 0 !important;

    margin: 64px auto 30px !important;

    padding: 24px 28px 28px !important;

    border-radius: 30px !important;

    background: rgba(255, 253, 254, .94) !important;

    border: 1px solid rgba(255, 255, 255, .95);

    box-shadow:
        0 14px 45px rgba(92, 62, 115, .10);

}


[data-testid="stColumn"],
[data-testid="stVerticalBlock"],
[data-testid="stElementContainer"],
[data-testid="stHorizontalBlock"] {

    min-width: 0 !important;

}


.stApp iframe {

    max-width: 100% !important;

}


.stApp img {

    max-width: 100%;

    height: auto;

}


.stApp p,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4 {

    overflow-wrap: anywhere;

}


/* =====================================================
   HEADINGS
===================================================== */

h1, h2, h3, h4 {

    color: #483454 !important;

    line-height: 1.35 !important;

}


h2 {

    font-size: clamp(22px, 2.2vw, 29px) !important;

}


h3 {

    font-size: clamp(17px, 1.7vw, 21px) !important;

}


[data-testid="stCaptionContainer"] {

    color: #665674 !important;

}


/* =====================================================
   LOGO AND BRAND
===================================================== */

.brand {

    display: flex !important;

    align-items: center !important;

    width: 100% !important;

    gap: 13px !important;

    margin: 0 0 10px !important;

    padding: 0 !important;

}


.brand > div:last-child {

    min-width: 0;

}


.brand h1 {

    font-family: Georgia, serif !important;

    font-size: clamp(26px, 3vw, 35px) !important;

    font-weight: 600 !important;

    color: #67477f !important;

    margin: 0 !important;

    padding: 0 !important;

    line-height: 1.2 !important;

}


.brand p {

    color: #705d79 !important;

    font-size: clamp(12px, 1.3vw, 15px) !important;

    line-height: 1.5 !important;

    margin: 4px 0 0 !important;

}


.logo {

    display: grid !important;

    place-items: center !important;

    width: 58px !important;

    height: 58px !important;

    font-size: 33px !important;

    flex-shrink: 0 !important;

    border-radius: 19px !important;

    background: linear-gradient(
        135deg,
        #f9d5e7,
        #e5dbfa,
        #dff2ea
    ) !important;

    box-shadow:
        inset 0 3px 5px #ffffffaa,
        0 4px 12px #79549a20;

}


/* =====================================================
   PRIVACY NOTICE
===================================================== */

.privacy {

    box-sizing: border-box !important;

    width: 100% !important;

    background: #fff5e5 !important;

    color: #704c24 !important;

    border: 1px solid #efdfc5 !important;

    padding: 11px 15px !important;

    margin: 4px 0 8px !important;

    border-radius: 15px !important;

    font-size: 13px !important;

    line-height: 1.6 !important;

    overflow-wrap: anywhere;

}


/* =====================================================
   NAVIGATION
===================================================== */

.st-key-main_nav {

    width: 100% !important;

    box-sizing: border-box !important;

    border-radius: 20px !important;

    background: #faf6fd !important;

    border: 1px solid #eee3f4 !important;

    padding: 8px !important;

    margin: 0 0 8px !important;

}


.st-key-main_nav [role="radiogroup"] {

    display: grid !important;

    grid-template-columns:
        repeat(8, minmax(0, 1fr)) !important;

    gap: 6px !important;

    width: 100% !important;

    align-items: stretch !important;

}


.st-key-main_nav [role="radiogroup"] label {

    display: flex !important;

    align-items: center !important;

    justify-content: center !important;

    text-align: center !important;

    box-sizing: border-box !important;

    min-width: 0 !important;

    width: 100% !important;

    min-height: 46px !important;

    padding: 9px 5px !important;

    margin: 0 !important;

    border-radius: 14px !important;

    background: transparent !important;

    transition:
        background .2s ease,
        box-shadow .2s ease;

}


.st-key-main_nav [role="radiogroup"] label p {

    color: #563e68 !important;

    font-size: 13px !important;

    font-weight: 600 !important;

    text-align: center !important;

    white-space: normal !important;

    overflow-wrap: normal !important;

    line-height: 1.4 !important;

}


.st-key-main_nav [role="radiogroup"]
label:has(input:checked) {

    background: linear-gradient(
        120deg,
        #e7d8fb,
        #fce0ee
    ) !important;

    box-shadow:
        inset 0 -3px #956cb9 !important;

}


.st-key-main_nav [role="radiogroup"] label:hover {

    background: #f0e6fa !important;

}


.st-key-main_nav label:focus-within {

    outline: 3px solid #805ca5 !important;

    outline-offset: 2px;

}


/* =====================================================
   CARDS
===================================================== */

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stForm"] {

    box-sizing: border-box !important;

    border: 1px solid #ebdfef !important;

    border-radius: 22px !important;

    background: #ffffffed !important;

    box-shadow:
        0 5px 14px #8062900a;

}


[data-testid="stForm"] {

    width: 100% !important;

    padding: 20px !important;

}


.soft-card {

    box-sizing: border-box !important;

    width: 100% !important;

    padding: 19px !important;

    border: 1px solid #eadff0 !important;

    border-radius: 21px !important;

    min-height: 105px !important;

    overflow-wrap: anywhere;

}


.soft-card h3 {

    color: #563c70 !important;

}


.soft-card p {

    color: #584966 !important;

}


.quote {

    border-radius: 20px !important;

    padding: 20px !important;

    font-size: 16px !important;

    line-height: 1.7 !important;

    color: #68495c !important;

    background: linear-gradient(
        115deg,
        #fff0df,
        #fce3ed
    ) !important;

}


/* =====================================================
   BUTTONS
===================================================== */

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button,
.stLinkButton > a {

    box-sizing: border-box !important;

    max-width: 100% !important;

    min-height: 46px !important;

    border-radius: 15px !important;

    white-space: normal !important;

    border: 1px solid #dfceec !important;

    transition:
        background .2s ease,
        box-shadow .2s ease;

}


.stButton > button[kind="secondary"],
.stDownloadButton > button,
.stLinkButton > a {

    background: #f0e7fb !important;

    color: #51376a !important;

}


.stButton > button[kind="secondary"]:hover,
.stLinkButton > a:hover {

    background: #e7d8f7 !important;

}


button[kind="primary"],
button[kind="primaryFormSubmit"] {

    background: #79549a !important;

    color: white !important;

    border-color: #79549a !important;

}


button[kind="primary"]:hover,
button[kind="primaryFormSubmit"]:hover {

    background: #684289 !important;

}


button:disabled {

    opacity: .6;

}


/* =====================================================
   FORM INPUTS
===================================================== */

[data-baseweb="input"],
[data-baseweb="select"] > div,
[data-baseweb="textarea"] {

    box-sizing: border-box !important;

    max-width: 100% !important;

    min-width: 0 !important;

    border-radius: 13px !important;

    background: #fffdfd !important;

    border-color: #dac9e7 !important;

}


input,
textarea {

    color: #453651 !important;

    -webkit-text-fill-color: #453651;

}


[data-testid="stRadio"] [role="radiogroup"] {

    flex-wrap: wrap !important;

}


/* =====================================================
   STATISTICS
===================================================== */

[data-testid="stMetric"] {

    width: 100% !important;

    min-width: 0 !important;

    box-sizing: border-box !important;

    border-radius: 20px !important;

    padding: 17px !important;

    border: 1px solid #ebdef2 !important;

    background: linear-gradient(
        135deg,
        #f0e7fb,
        #fcebf3
    ) !important;

}


[data-testid="stMetricValue"] {

    font-size: clamp(20px, 2.4vw, 28px) !important;

    color: #563c70 !important;

}


[data-testid="stMetricValue"] > div {

    white-space: normal !important;

    overflow-wrap: anywhere !important;

}


[data-testid="stMetricLabel"] p {

    white-space: normal !important;

}


/* =====================================================
   CHARTS AND TABLES
===================================================== */

[data-testid="stPlotlyChart"] {

    max-width: 100% !important;

    min-width: 0 !important;

}


[data-testid="stDataFrame"] {

    max-width: 100% !important;

}


[data-testid="stAlert"] {

    border-radius: 16px !important;

}


/* =====================================================
   RESPONSIVE CALENDAR
===================================================== */

.calendar-wrap {

    width: 100% !important;

    max-width: 100% !important;

    overflow-x: auto !important;

}


.mood-calendar {

    width: 100% !important;

    max-width: 100% !important;

    min-width: 0 !important;

    table-layout: fixed !important;

    border-spacing: 6px !important;

}


.mood-calendar th {

    text-align: center !important;

    padding: 7px 2px !important;

    color: #604576 !important;

}


.mood-calendar td {

    box-sizing: border-box !important;

    text-align: center !important;

    height: 86px !important;

    padding: 7px 3px !important;

    border-radius: 15px !important;

    overflow-wrap: anywhere !important;

}


.mood-calendar .day {

    font-weight: bold;

    font-size: 14px !important;

}


.mood-calendar .face {

    font-size: 27px !important;

}


.mood-calendar small {

    display: block;

    margin-top: 4px;

    font-size: 11px !important;

    line-height: 1.25 !important;

}


/* =====================================================
   FOOTER
===================================================== */

.footer {

    text-align: center !important;

    font-size: 13px !important;

    line-height: 1.6 !important;

    color: #695575 !important;

    padding: 20px 8px 8px !important;

}


/* =====================================================
   LAPTOP AND TABLET
===================================================== */

@media screen and (max-width: 1150px) {

    [data-testid="stMainBlockContainer"] {

        width: calc(100% - 28px) !important;

        padding: 20px !important;

        border-radius: 25px !important;

    }

    .st-key-main_nav [role="radiogroup"] {

        grid-template-columns:
            repeat(4, minmax(0, 1fr)) !important;

    }

    .brand h1 {

        font-size: 30px !important;

    }

    .logo {

        width: 53px !important;

        height: 53px !important;

        font-size: 30px !important;

    }

}


/* =====================================================
   TABLETS
===================================================== */

@media screen and (max-width: 850px) {

    [data-testid="stMainBlockContainer"] {

        width: calc(100% - 20px) !important;

        margin: 58px auto 20px !important;

        padding: 17px !important;

        border-radius: 22px !important;

    }

    .brand {

        gap: 10px !important;

    }

    .privacy {

        font-size: 12px !important;

        padding: 10px 12px !important;

    }

    .soft-card {

        padding: 16px !important;

    }

    .mood-calendar {

        border-spacing: 4px !important;

    }

    .mood-calendar td {

        height: 74px !important;

    }

    [data-testid="stMetric"] {

        padding: 14px !important;

    }

}


/* =====================================================
   MOBILE PHONES
===================================================== */

@media screen and (max-width: 650px) {

    [data-testid="stMainBlockContainer"] {

        width: calc(100% - 12px) !important;

        margin: 55px auto 12px !important;

        padding: 14px 12px 20px !important;

        border-radius: 20px !important;

    }

    .brand {

        gap: 10px !important;

        margin-bottom: 7px !important;

    }

    .brand h1 {

        font-size: 25px !important;

    }

    .brand p {

        font-size: 12px !important;

    }

    .logo {

        width: 46px !important;

        height: 46px !important;

        font-size: 26px !important;

        border-radius: 15px !important;

    }

    .privacy {

        font-size: 12px !important;

        padding: 10px 12px !important;

        border-radius: 13px !important;

        line-height: 1.55 !important;

    }

    .st-key-main_nav {

        padding: 7px !important;

        border-radius: 17px !important;

    }

    .st-key-main_nav [role="radiogroup"] {

        grid-template-columns:
            repeat(2, minmax(0, 1fr)) !important;

        gap: 5px !important;

    }

    .st-key-main_nav [role="radiogroup"] label {

        padding: 8px 4px !important;

        border-radius: 12px !important;

        min-height: 45px !important;

    }

    .st-key-main_nav [role="radiogroup"] label p {

        font-size: 13px !important;

    }

    h2 {

        font-size: 22px !important;

    }

    h3 {

        font-size: 18px !important;

    }

    h4 {

        font-size: 16px !important;

    }

    [data-testid="stHorizontalBlock"] {

        flex-wrap: wrap !important;

        gap: 12px !important;

    }

    [data-testid="stHorizontalBlock"]
    > [data-testid="stColumn"] {

        width: 100% !important;

        max-width: 100% !important;

        min-width: 0 !important;

        flex: 1 1 100% !important;

    }

    [data-testid="stForm"] {

        padding: 14px !important;

        border-radius: 18px !important;

    }

    input,
    select,
    textarea {

        font-size: 16px !important;

    }

    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button,
    .stLinkButton > a {

        width: 100% !important;

        min-height: 47px !important;

        border-radius: 14px !important;

    }

    [data-testid="stMetric"] {

        padding: 14px !important;

        border-radius: 17px !important;

    }

    [data-testid="stMetricValue"] {

        font-size: 23px !important;

    }

    .soft-card {

        min-height: auto !important;

        padding: 15px !important;

        border-radius: 17px !important;

        margin-bottom: 10px !important;

    }

    .quote {

        padding: 16px !important;

        font-size: 15px !important;

        border-radius: 16px !important;

    }

    .mood-calendar {

        border-spacing: 3px !important;

    }

    .mood-calendar th {

        font-size: 11px !important;

        padding: 5px 0 !important;

    }

    .mood-calendar td {

        height: 62px !important;

        padding: 4px 1px !important;

        border-radius: 9px !important;

    }

    .mood-calendar .day {

        font-size: 12px !important;

    }

    .mood-calendar .face {

        font-size: 21px !important;

    }

    .mood-calendar small {

        font-size: 9px !important;

        line-height: 1.15 !important;

    }

    .footer {

        font-size: 12px !important;

        padding: 15px 5px 5px !important;

    }

}


/* =====================================================
   SMALL MOBILE PHONES
===================================================== */

@media screen and (max-width: 380px) {

    [data-testid="stMainBlockContainer"] {

        width: calc(100% - 8px) !important;

        padding: 11px 8px 16px !important;

        border-radius: 17px !important;

    }

    .brand h1 {

        font-size: 23px !important;

    }

    .brand p {

        font-size: 11px !important;

    }

    .logo {

        width: 41px !important;

        height: 41px !important;

        font-size: 23px !important;

    }

    .st-key-main_nav [role="radiogroup"] label p {

        font-size: 12px !important;

    }

    .mood-calendar {

        border-spacing: 2px !important;

    }

    .mood-calendar td {

        height: 57px !important;

        padding: 3px 1px !important;

    }

    .mood-calendar th {

        font-size: 10px !important;

    }

    .mood-calendar .face {

        font-size: 18px !important;

    }

}


/* =====================================================
   TOUCHSCREENS
===================================================== */

@media (hover: none) and (pointer: coarse) {

    button,
    a,
    select {

        touch-action: manipulation;

    }

    button:active {

        opacity: .85;

    }

}


/* =====================================================
   ACCESSIBILITY
===================================================== */

@media (prefers-reduced-motion: reduce) {

    *,
    *::before,
    *::after {

        animation: none !important;

        transition: none !important;

        scroll-behavior: auto !important;

    }

}

</style>


""",
    unsafe_allow_html=True,
)


routes[page]()

st.markdown(
    """
    <div class="footer">
        🌷 MoodBloom · A student project for everyday reflection
        and activity discovery.<br>
        Recreational suggestions only. No diagnosis or treatment.
    </div>
    """,
    unsafe_allow_html=True,
)