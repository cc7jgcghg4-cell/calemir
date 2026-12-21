# 🥗 Kalori Sayacı — Calorie Counter

A personal calorie and macronutrient tracker that runs in the browser and is written in Python with Streamlit.
You enter your body data once. The app calculates your **personal daily calorie target** and lets you log
what you eat, meal by meal. It then shows how much of the target is used and how your week went.

> The user interface is in **Turkish** (the target users are Turkish speakers, and the food database
> contains Turkish dishes). Turkish UI labels are given in this README with their English meaning.

![Daily view](docs/screenshots/gunluk.png)

---

## 1. Purpose and functionality

**Problem.** People who want to lose, keep or gain weight usually do not know (a) how many calories they
need per day and (b) how many calories they actually eat. General-purpose apps are often in English, need an
account and internet access, and do not know Turkish dishes such as *lahmacun*, *mercimek çorbası* or *simit*.

**Solution.** This app works offline and stores everything in plain files on your own computer. It provides:

| Feature | Description |
|---|---|
| **Personal daily target** | Basal metabolic rate (BMR, *Mifflin-St Jeor* equation) × activity factor (TDEE), adjusted for the goal: lose −500 kcal, keep ±0, gain +300 kcal. The target never goes below a safe minimum (1200 kcal for women, 1500 kcal for men). Body-mass index (BMI) with its WHO category is also shown. |
| **Food logging** | Search 109 foods (filter by category, Turkish-letter-aware search), enter grams, choose a meal (breakfast / lunch / dinner / snack). Calories and macros of the portion are shown before saving. |
| **Daily summary** | Target, eaten and remaining calories, a progress bar, a warning when the target is exceeded, a protein/carbohydrate/fat chart, and a list of entries per meal with delete buttons. |
| **History** | Bar chart of the last 7, 14 or 30 days against the target line, daily average, table view, and export of all records as CSV. |
| **Demo data** | One click adds a sample week of meals, so the app can be tried right away. |

---

## 2. Installation

**Requirements:** **Python 3.10 or newer** (tested on 3.10 and 3.13) on Windows, macOS or Linux. No
internet connection is needed after the dependencies are installed.

1. **Get the code.** Clone the repository, or download it as a ZIP and extract it:
   ```bash
   git clone https://github.com/cc7jgcghg4-cell/calemir.git
   cd calemir
   ```

2. **Create a virtual environment** (recommended, keeps the dependencies separate):

   | OS | Command |
   |---|---|
   | Windows | `python -m venv .venv` then `.venv\Scripts\activate` |
   | macOS / Linux | `python3 -m venv .venv` then `source .venv/bin/activate` |

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 3. Running the app

From the project folder, run this single command:

```bash
python main.py
```

The app opens in your browser at **http://localhost:8501**. If the browser does not open by itself, copy that
address into it. To stop the app, press `Ctrl + C` in the terminal.

`python main.py` is a small launcher for Streamlit. If you prefer, `streamlit run app.py` does exactly the
same thing.

**Running the tests** (optional):

```bash
python -m pytest
```

There are 32 automated tests. They cover the calculations, the data files and the user interface itself
(the UI is run without a browser).

---

## 4. Input and output

All files are in the **`data/`** folder. Paths are computed relative to the project
(`calorie_counter/config.py`), so the project works from any folder and has no hardcoded paths.

### Input

| File | What it is |
|---|---|
| `data/foods.csv` | The food database: **109 foods**, demo data shipped with the project. Values are **per 100 g**. |
| Form in the sidebar | Your profile: sex, age (15–100), weight (30–300 kg), height (100–250 cm), activity level, goal. |
| "Besin ekle" (*Add food*) panel | Food, amount in grams, meal. |

Format of `data/foods.csv` (UTF-8, comma-separated, header row required):

```csv
name,category,calories,protein,carbs,fat
Simit,Tahıllar,320,10.0,58.0,5.0
Mercimek çorbası,Yemekler,56,3.5,8.5,1.2
```

`calories` is in kcal. `protein`, `carbs` and `fat` are in grams, all per 100 g of food. **You can add your
own foods** by adding lines to this file and restarting the app. If a line is invalid (a missing column, a
value that is not a number, or a negative value), the app shows an error with the line number instead of crashing.

### Output

These files are created automatically the first time you save something. They are your personal data and
are not part of the repository (`.gitignore`).

| File | Content |
|---|---|
| `data/meal_log.csv` | Every logged food, one row each: `entry_id, date, meal, food_name, grams, calories, protein, carbs, fat`. It can be opened in Excel, and the **"Tüm kayıtları indir (CSV)"** (*download all records*) button in the *Geçmiş* tab downloads the same file. |
| `data/profile.json` | Your saved profile. |

The calories of each entry are stored at the moment of logging. Editing `foods.csv` later does not change
your past days.

To start from scratch, use **"Tüm kayıtları sil"** (*delete all records*) in the sidebar, or delete these two files.

---

## 5. Usage guide (with example inputs and expected results)

### Step 1: Set up your profile
In the sidebar (**Profil**) enter, for example:

| Field | Example input |
|---|---|
| Cinsiyet (*sex*) | Erkek (*male*) |
| Yaş (*age*) | 25 |
| Kilo (*weight*, kg) | 80 |
| Boy (*height*, cm) | 180 |
| Aktivite seviyesi (*activity*) | Az hareketli (*lightly active*, ×1.375) |
| Hedef (*goal*) | Kilo vermek (*lose weight*, −500 kcal) |

Click **"Profili kaydet"** (*save profile*). **Expected result** in the sidebar:

| Value | Result | How it is calculated |
|---|---|---|
| BMR | **1.805 kcal** | 10·80 + 6.25·180 − 5·25 + 5 |
| TDEE | **2.482 kcal** | 1805 × 1.375 |
| Daily target | **1.982 kcal** | 2482 − 500 |
| BMI | **24.7 (Normal)** | 80 / 1.80² |

(The app uses the Turkish number format: `1.805` means one thousand eight hundred and five.)

### Step 2: Log your meals
In the **Günlük** (*daily*) tab, under **"Besin ekle"** (*add food*), type part of a food name into **Ara**
(*search*), choose the food, enter the grams and the meal, and click **"Öğüne ekle"** (*add to meal*).
For example:

| Food | Grams | Meal | kcal |
|---|---|---|---|
| Yumurta (haşlanmış) — *boiled egg* | 100 | Kahvaltı (*breakfast*) | 155 |
| Simit | 100 | Kahvaltı | 320 |
| Mercimek çorbası — *lentil soup* | 300 | Öğle (*lunch*) | 168 |
| Tavuk göğsü (ızgara) — *grilled chicken breast* | 150 | Öğle | 247.5 |

**Expected result:** *Alınan* (eaten) **890 kcal**, *Kalan* (remaining) **1.091 kcal**, progress bar at
**45 %**. Macros: about 80 g protein, 85 g carbohydrate and 25 g fat. The entries are listed under *Öğünler*
(*meals*), grouped by meal. A 🗑️ button deletes an entry.

To log a past day, change the date in the **Gün** (*day*) field at the top.

### Step 3: Look at your history
Open the **Geçmiş** (*history*) tab and choose 7, 14 or 30 days. You see one bar per logged day, a dashed
line at your target, your daily average and its difference from the target. You can also open the table
view or download all records as CSV.

![History view](docs/screenshots/gecmis.png)

### Quick demo
Click **"Örnek haftayı yükle"** (*load sample week*) in the sidebar. Seven days of typical Turkish meals are
added, and if no profile is saved yet, the example profile above is saved too. All tabs are then filled.

### Troubleshooting

| Problem | Solution |
|---|---|
| `streamlit: command not found` | Use `python main.py`, or activate the virtual environment first. |
| `Port 8501 is already in use` | `python main.py --server.port 8502` |
| "Besin veritabanı okunamadı" (*food database could not be read*) | `data/foods.csv` is missing or has an invalid line; the message names the line. |

---

## 6. Technologies and why they were chosen

| Technology | Used for | Why |
|---|---|---|
| **Python 3.10+** | Whole application | Required by the assignment. |
| **Streamlit** | Web user interface | A full interactive UI in pure Python, started with one command; no HTML/JavaScript needed. |
| **Altair** | Charts | Declarative charts that Streamlit renders natively, with tooltips. It is installed with Streamlit anyway. |
| **pandas** | Tables for the UI | Streamlit's table and chart functions take pandas DataFrames. |
| **pytest** | Automated tests | The standard Python test tool; `tmp_path` keeps tests away from real data. |
| `csv`, `json`, `dataclasses`, `pathlib` (standard library) | Storage and models | Plain CSV/JSON files are portable, human-readable and need no database server. |

The chart colours come from a colour-blind-safe palette. Streamlit's usage statistics are turned off
(`.streamlit/config.toml`), so the app sends nothing to the internet.

---

## 7. Project structure and architecture

```
calemir/
├── main.py                  # Launcher: python main.py
├── app.py                   # Streamlit UI: layout and user input only
├── requirements.txt
├── calorie_counter/         # Core logic, independent from the UI
│   ├── config.py            # All file paths (relative, via pathlib)
│   ├── models.py            # Data classes: Food, Nutrients, MealEntry, UserProfile
│   ├── food_database.py     # Load and validate foods.csv, search
│   ├── storage.py           # MealLog (CSV) and ProfileStore (JSON)
│   ├── calculator.py        # BMR, TDEE, target, BMI, totals (pure functions)
│   └── demo.py              # Sample week generator
├── ui/
│   └── charts.py            # Altair chart builders
├── data/
│   └── foods.csv            # Demo food database (input)
├── tests/                   # 32 pytest tests
└── docs/
    ├── AI_COLLABORATION.md  # GenAI collaboration log
    └── screenshots/
```

**Layered design:** `app.py` → `calculator` / `storage` / `food_database` → `models`. The UI depends on the
core package, and the core never imports Streamlit. This means:
- every calculation can be tested without opening the app,
- the UI could be replaced (for example with a command-line version) without touching the logic,
- each module has one job and stays short.

---

## 8. GenAI collaboration

This project was developed with Claude (Claude Code) as an AI assistant, with me as the project owner who
chose the topic and made the decisions. The step-by-step log of what I asked for, what the AI proposed, and
what I accepted or changed, with the reasons, is in [`docs/AI_COLLABORATION.md`](docs/AI_COLLABORATION.md).
Chat exports and screenshots are in the same folder.

## Disclaimer

Calorie values are typical averages and the formulas are estimates. This app is a learning project, not
medical advice.
