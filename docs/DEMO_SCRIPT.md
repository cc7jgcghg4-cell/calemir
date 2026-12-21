# Demo video script (about 3 minutes)

Option A of the assignment: show the project structure, the installation, the run command and the results.
Before recording, delete `data/meal_log.csv` and `data/profile.json` (if present) so the app starts empty.

| Time | Show on screen | Say |
|---|---|---|
| 0:00–0:20 | README on GitHub | "This is Calorie Counter, an app written in Python. It calculates a personal daily calorie target and tracks meals. It works offline and stores data in plain files." |
| 0:20–0:50 | Project folder in the editor: `app.py`, `calorie_counter/`, `data/foods.csv`, `tests/` | "The core logic is in the `calorie_counter` package: models, food database, storage and calculations. `app.py` is only the user interface, and the core never imports Streamlit, so every calculation is tested separately." |
| 0:50–1:15 | Terminal: `python -m venv .venv`, activate, `pip install -r requirements.txt` | "Installation needs Python 3.10 or newer and one pip command." |
| 1:15–1:25 | Terminal: `python main.py`, the browser opens | "The app starts with a single command." |
| 1:25–1:55 | Sidebar: enter 25, 80 kg, 180 cm, lightly active, lose weight → save | "With Mifflin-St Jeor, the BMR is 1,805 kcal. Times the activity factor 1.375 gives 2,482 kcal, and minus 500 for weight loss the daily target is 1,982 kcal." |
| 1:55–2:25 | Daily tab: search "lentil", Lentil soup 300 g, Lunch → Add to meal; then Simit 100 g; delete one entry | "I search for a food, enter the grams, and the calories are shown before saving. The progress bar and macro chart update immediately." |
| 2:25–2:45 | Click "Load sample week", open the History tab | "With sample data, the history tab shows each day against the dashed target line, the daily average, and a CSV export." |
| 2:45–3:00 | Terminal: `python -m pytest` → 33 passed; show `data/meal_log.csv` | "33 automated tests pass. The output is `data/meal_log.csv`, which can be opened in Excel." |
