# 🌷 MoodBloom

MoodBloom is a student-built Streamlit website for daily mood check-ins,
activity discovery, creative breaks and introductory machine learning.

The application uses a gentle sage, pink and lavender design with
an interactive flower companion.

## Features

### Daily check-in

Record:

- Mood
- Energy
- Stress
- Social interaction
- Sleep duration
- Available free time
- Activity preference

Multiple check-ins can be stored per day.

### Flower companion

The flower changes according to the latest dated check-in.

Five different flower appearances are available:

- Lavender bell
- Blue forget-me-not
- White daisy
- Pink cosmos
- Golden sunflower

Care actions:

- Water
- Sunlight
- Plant food

Care counters are stored in the database.

The flower does not wilt or penalize users for missing check-ins.

### Activity discovery

Eight activity categories:

- Reading
- Drawing
- Music
- Movies
- Food
- Exercise
- Games
- Relaxation

The activity library includes search, available-time filters and
effort filters.

### Reading, music and movies

External legal discovery services include:

- Open Library
- Project Gutenberg
- WorldCat
- Google Books
- Libby
- Spotify
- YouTube Music
- Apple Music
- Bandcamp
- JustWatch
- IMDb
- Netflix
- Prime Video
- Kanopy

MoodBloom does not include copyrighted book, music or film files.

External sites may require subscriptions, library membership or
individual accounts. Availability varies by country.

Third-party search links may change over time.

### Drawing

- Browser-based drawing canvas
- Brush color
- Brush size
- Eraser
- Undo and redo
- Clear drawing
- Download drawing as PNG
- Mouse, stylus and touch support

Drawings are not stored in the application database.

### Recipe finder

Includes 30 simple recipe ideas.

Filters:

- Recipe name
- Maximum preparation time
- Cuisine inspiration
- Craving
- Avoided allergens
- Ingredients
- Match at least one ingredient
- Match every listed ingredient
- Clear filters

Recipe times are approximate and assume ordinary preparation
and any listed precooked ingredients are available.

Allergen tags are illustrative. Always verify labels, hidden
ingredients and cross-contact risks.

The recipe finder is not an allergy-safety or nutritional
assessment service.

### Exercise player

Six beginner-oriented illustrated movements:

1. Seated arm reach
2. Gentle arm raise
3. Seated knee lift
4. Side step
5. Elbow bend
6. Seated leg extension

Each movement includes:

- Starting pose
- Movement pose
- Written instructions
- Comfortable alternative
- Duration selector
- Start
- Pause
- Next
- Restart
- Progress indicator

Exercise suggestions are general and not personalized medical
or rehabilitation advice.

### Garden Arcade

Fourteen browser-based mini-games:

1. Memory Garden
2. Tic-Tac-Toe
3. Number Guess
4. Rock Paper Scissors
5. Reaction Garden
6. Catch the Flower
7. Word Scramble
8. Quick Maths
9. Color Match
10. Higher or Lower
11. Simon Garden
12. Sliding Tiles
13. Lights Out
14. Odd One Out

Games use local JavaScript and require no external gaming service.

Scores and in-progress games are temporary.

### Journal

- Write a new entry
- Optional writing prompts
- Search entries
- Edit entries
- Delete entries
- Export entries

### Calendar and analytics

- Monthly mood calendar
- Daily mood averages
- Energy, stress and social interaction charts
- Sleep chart
- Mood distribution
- Activity suggestion distribution
- Time-period filters
- Underlying daily data table

Charts are descriptive only.

### Prediction history

- Decision Tree suggestion
- Random Forest suggestion
- K-Means group suggestion
- Final recommendation
- Explanation
- Original check-in values
- Edit or delete check-ins
- Teaching dataset download
- Relative feature importance chart

Editing a check-in recalculates and replaces its existing prediction.

### Profile and settings

- Display name
- Flower companion name
- Care counters
- Saved entry statistics
- JSON export
- CSV export
- Database reset

---

## Technology

| Area | Technology |
|---|---|
| Website | Streamlit |
| Programming language | Python |
| Database | SQLite / PostgreSQL |
| Database abstraction | SQLAlchemy |
| Machine learning | scikit-learn |
| Data manipulation | pandas and NumPy |
| Analytics | Plotly |
| Interactive activities | HTML, CSS and JavaScript |

---

## Project structure

```text
MoodBloom/
├── app.py
├── database.py
├── model.py
├── dataset.csv
├── requirements.txt
├── README.md
├── .gitignore
├── flower_pet.html
├── game_arcade.html
└── .streamlit/
    └── config.toml
```

---

## Local installation

Python 3.11 or 3.12 is recommended.

Install Python from:

https://www.python.org/downloads/

Check your installed version:

```bash
python --version
```

On some macOS or Linux systems:

```bash
python3 --version
```

### 1. Open the project folder

```bash
cd MoodBloom
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
```

macOS or Linux:

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

macOS or Linux:

```bash
source .venv/bin/activate
```

If PowerShell prevents script activation, use Command Prompt
or run the virtual environment Python executable directly.

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Start the website

```bash
python -m streamlit run app.py
```

Open the displayed local address, usually:

```text
http://localhost:8501
```

### 6. Stop the application

Press `Ctrl+C` in the terminal.

---

## SQLite storage

SQLite is the default database.

No additional configuration is required.

The following database will be created when the app starts:

```text
moodbloom.db
```

The database is excluded from Git using `.gitignore`.

The database contains three tables:

- `profiles`
- `checkins`
- `journals`

Prediction information is stored with its corresponding check-in.

Flower care counters are stored in the shared profile.

Back up the database when the application is stopped, or use the
built-in JSON export.

SQLite storage is not encrypted by this project.

Use appropriate operating-system permissions and disk protection
for local files.

---

## PostgreSQL configuration

PostgreSQL is optional.

It is recommended when deploying to a hosted environment that
does not guarantee durable local files.

Create a PostgreSQL database with a suitable hosting provider
or use a database you administer.

The database user must be able to create and access the application
tables.

Create a file named:

```text
.streamlit/secrets.toml
```

Add:

```toml
DATABASE_URL = "postgresql+psycopg://USERNAME:PASSWORD@HOST:5432/DATABASE?sslmode=require"
```

Replace the placeholder values with your database connection details.

The following formats are also accepted:

```text
postgresql://USERNAME:PASSWORD@HOST:5432/DATABASE
postgres://USERNAME:PASSWORD@HOST:5432/DATABASE
```

The application converts these URLs to use the psycopg driver.

Alternatively, use the `DATABASE_URL` environment variable.

Windows PowerShell:

```powershell
$env:DATABASE_URL="postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require"
```

macOS or Linux:

```bash
export DATABASE_URL="postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require"
```

Important:

- Never commit database passwords.
- Never publish `.streamlit/secrets.toml`.
- URL-encode special characters within usernames and passwords.
- Use the TLS configuration required by your database provider.
- Prefer a verified TLS connection where supported.
- Use a dedicated database account with appropriate permissions.
- Create backups separately.

Changing the database URL selects a different database.
It does not automatically transfer SQLite records to PostgreSQL.

---

## Deploying to Streamlit Community Cloud

### 1. Create a GitHub repository

Create a repository named `MoodBloom`.

Add all ten project files, including:

```text
.streamlit/config.toml
```

Do not upload:

```text
moodbloom.db
.streamlit/secrets.toml
.env
```

### 2. Push the project

For an existing GitHub repository:

```bash
git init
git add .
git commit -m "Initial MoodBloom application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/MoodBloom.git
git push -u origin main
```

Use your actual repository address.

### 3. Create a Streamlit application

Visit:

https://share.streamlit.io/

Sign in with GitHub.

Choose the option to create or deploy an application.

Select:

- Repository: `YOUR_USERNAME/MoodBloom`
- Branch: `main`
- Main file: `app.py`

Select Python 3.11 or 3.12 if offered.

### 4. Configure hosted database storage

For a PostgreSQL deployment, open the application's secrets settings
and enter:

```toml
DATABASE_URL = "postgresql+psycopg://USERNAME:PASSWORD@HOST:5432/DATABASE?sslmode=require"
```

Do not place secrets in the public repository.

### 5. Deploy

Select Deploy and wait for dependency installation.

Review the application logs if installation or initialization fails.

### 6. Verify the deployment

Test the following before sharing the link:

- Save a fictional check-in.
- Refresh and confirm the entry remains.
- Give the flower water.
- Open each activity category.
- Save a sample journal entry.
- Test CSV and JSON downloads.
- Test calendar and analytics.
- Verify the database connection.
- Test keyboard navigation.
- Test small-screen layouts.
- Test reduced-motion preferences.
- Confirm that the shared-profile warning is visible.
- Remove sample records when finished.

---

## Machine-learning explanation

MoodBloom trains three local models.

### Decision Tree

The Decision Tree learns a series of numerical splits from the
teaching dataset.

For example, it may use available time or energy to separate
fictional examples into activity categories.

The actual rules depend on model training.

### Random Forest

The Random Forest combines predictions from multiple decision trees.

It can represent a wider range of patterns than a single tree.

Its feature importance chart describes how the fitted model uses
the included teaching data.

Feature importance does not establish real-world causality.

### K-Means

K-Means is an unsupervised clustering method.

The application standardizes the input variables before clustering.

The fictional examples are divided into five groups.

Each group is assigned its most common activity label.

A new check-in receives the activity associated with its nearest group.

The clusters are not psychological, diagnostic or clinical categories.

### Final recommendation

The application combines the three model results.

- A majority vote is preferred.
- The Random Forest breaks three-way ties.
- A user-selected activity preference overrides the model vote.

Short-time and low-effort reminders may also be shown.

The model never reads journal text.

Personal records are not automatically added to the teaching dataset.

---

## Teaching dataset

`dataset.csv` contains 96 fictional examples.

Fields:

| Field | Meaning |
|---|---|
| mood | 1–5 mood scale |
| energy | 1–10 energy scale |
| stress | 1–10 stress scale |
| social | 1–10 interaction scale |
| sleep | Hours of sleep |
| free_time | Available minutes |
| activity | Fictional suggested activity |

Activity labels:

- Reading
- Drawing
- Music
- Movies
- Food
- Exercise
- Games
- Relax

The samples were manually constructed for educational use.

They are not:

- Patient records
- Clinical research
- Population statistics
- Validated recommendations
- Evidence of treatment effectiveness

The dataset is deliberately small and simplified.

The application does not claim real-world predictive accuracy.

Some valid user inputs are outside the ranges represented in the
teaching examples. Suggestions for such inputs may be particularly
unreliable.

Changing the dataset requires restarting the application or
clearing its resource cache so the models retrain.

---

## Privacy

MoodBloom does not require an external AI service or AI API key.

Machine-learning inference is performed by the Python application.

On a local installation, the server normally runs on the user's
own computer.

On Community Cloud, computation and storage occur on hosted systems.

This project has a single shared profile.

There is no individual authentication or authorization system.

Anyone who can access the same application deployment can potentially:

- Read saved check-ins
- Read journal entries
- Change the profile
- Edit records
- Delete records
- Export the complete database content through the UI

Do not use a public demo for personal or sensitive information.

Use fictional sample data.

A persistent PostgreSQL database does not provide user isolation
by itself.

For real multi-user use, the application would need at least:

- Authentication
- Per-user database ownership
- Authorization checks on every read and write
- Appropriate data protection and encryption
- Backup and recovery controls
- Restriction of administrative operations
- A documented privacy and retention policy

The database reset feature affects all visitors using that database.

A reset does not remove separate backups or previously downloaded files.

Third-party links are opened separately.

External websites may receive search terms and ordinary browser
connection information.

---

## Accessibility

The project includes:

- High-contrast text
- Light backgrounds
- Responsive layouts
- Visible navigation selection
- Keyboard-focus indicators
- Labeled forms
- Text descriptions for illustrated exercises
- Native buttons and form controls
- Reduced-motion media queries
- Text labels alongside mood icons
- Tabular alternatives for analytics

Known limitations:

- The drawing canvas requires a pointing device.
- Color Match requires color discrimination.
- Some games rely on vision, reaction time or short-term memory.
- HTML activity frames may require scrolling on small devices.
- Calendar tables may scroll horizontally on narrow screens.
- Emoji appearance depends on the operating system and installed fonts.
- Browser and screen-reader compatibility should be tested before
  claiming formal accessibility conformance.

---

## Testing checklist

### Check-ins

- [ ] Save all five mood values.
- [ ] Save minimum and maximum slider values.
- [ ] Save more than one entry on a date.
- [ ] Save a backdated entry.
- [ ] Edit an existing check-in.
- [ ] Delete an existing check-in.
- [ ] Confirm predictions update after editing.
- [ ] Confirm the flower uses the newest dated entry.

### Flower

- [ ] Verify all five flower appearances.
- [ ] Test water.
- [ ] Test sunlight.
- [ ] Test plant food.
- [ ] Refresh and verify saved counters.

### Activities

- [ ] Search the activity library.
- [ ] Filter by available time.
- [ ] Filter by effort.
- [ ] Test external reading links.
- [ ] Test external music links.
- [ ] Test external movie links.
- [ ] Draw with mouse and touch.
- [ ] Test undo, redo and eraser.
- [ ] Save a PNG image.

### Food

- [ ] Verify that 30 recipes are available.
- [ ] Filter recipes by time.
- [ ] Filter by cuisine.
- [ ] Filter by craving.
- [ ] Exclude tagged allergens.
- [ ] Match at least one ingredient.
- [ ] Match all listed ingredients.
- [ ] Clear every filter.

### Exercise

- [ ] Test each exercise.
- [ ] Compare starting and movement poses.
- [ ] Start the timer.
- [ ] Pause and resume.
- [ ] Restart the timer.
- [ ] Move to the next exercise.
- [ ] Change the duration.

### Games

- [ ] Test all 14 games.
- [ ] Restart each game.
- [ ] Switch games during timed rounds.
- [ ] Check mobile-screen layouts.

### Records and privacy

- [ ] Create a journal entry.
- [ ] Edit a journal entry.
- [ ] Delete a journal entry.
- [ ] Search notes.
- [ ] View monthly calendar.
- [ ] Test analytics date filters.
- [ ] View prediction explanations.
- [ ] Export JSON.
- [ ] Export CSV.
- [ ] Reset fictional data.
- [ ] Confirm the shared-profile warning remains visible.

These are verification steps, not a claim that every test has
already been executed.

---

## Troubleshooting

### Streamlit command not found

Use:

```bash
python -m streamlit run app.py
```

### Missing Python package

Run:

```bash
python -m pip install -r requirements.txt
```

### Database initialization error

Check:

- Database URL syntax
- Credentials
- Database availability
- TLS settings
- Table creation permissions
- Local directory write permissions

### HTML file missing

Confirm that both files are present alongside `app.py`:

```text
flower_pet.html
game_arcade.html
```

### Dataset missing

Confirm `dataset.csv` is present alongside `model.py`.

### Data disappears on Community Cloud

SQLite files on hosted application filesystems are not guaranteed
to persist.

Use PostgreSQL for persistent hosted records.

### Browser activity resets

A Streamlit rerun or page change may recreate the embedded browser
component.

Download drawings before changing pages.

Game state and timers are not stored in the database.

### Navigation styling changes after an upgrade

Some custom styling uses Streamlit's rendered HTML structure.

A future Streamlit release may require CSS adjustments.

Test application behavior after dependency updates.

### Incorrect date near midnight

The default date follows the Python application server's local date.

A hosted application's timezone may differ from the visitor's timezone.

The check-in date can be selected manually.

---

## Student project disclaimer

MoodBloom is an educational activity discovery and self-reflection
project.

It does not diagnose, treat or prevent medical or mental-health
conditions.

It does not provide clinical care, risk assessment, crisis monitoring
or professional medical guidance.

Recommendations are optional recreational ideas based on a fictional
teaching dataset.

Anyone seeking health advice should contact an appropriate
qualified professional.

In an emergency, contact local emergency services.