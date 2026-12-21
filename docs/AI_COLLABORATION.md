# GenAI Collaboration Log

This project was built with **Claude (Claude Code)** as an AI coding assistant. I was the owner and manager of
the project: I chose the topic, made the design decisions, set the order of the work, reviewed every result,
and asked for corrections. This file records that process step by step.

**Evidence**
- Full conversation: [`docs/chat/chat_export.pdf`](chat/chat_export.pdf) (also as [Markdown](chat/chat_export.md)), generated from the original session transcript.
- Session link (also recorded in every commit message): https://claude.ai/code/session_01MUyNFCbnJJxZWxTKVff7uX
- Git history: one commit per step (`git log`), so each stage can be inspected separately.

## How I worked with the AI

1. **Step by step, not all at once.** I asked for the project in eight steps (plus a ninth: the English interface) and reviewed each one before
   allowing the next (architecture → skeleton → data layer → calculations → UI → tests → README → submission).
2. **I made the decisions.** When there were real alternatives (UI technology, data source, README language),
   the AI listed the options with their trade-offs, and I chose.
3. **Every step had to be verified,** by automated tests, by running the real app, or by screenshots, before
   it was committed.

## Step-by-step log

| Step | What I asked for / decided | What the AI proposed / did | Accepted? Why |
|------|----------------------------|----------------------------|---------------|
| 1. Architecture | Topic: a calorie counter. Work step by step. | Offered UI options (Streamlit / command line / Tkinter) and data source options (local CSV / Open Food Facts API). | **I chose Streamlit:** an interactive graphical UI started with one command, good for the demo. **I chose a local CSV:** works without internet on any computer (portability requirement). |
| 2. Skeleton | A modular project structure. | Layered folders, `config.py` with relative paths via `pathlib`, `requirements.txt`. | Accepted: meets the "no hardcoded paths" rule; UI and logic are separate, so the logic is testable. |
| 3. Data layer | A food database and a meal log. | 109-food `foods.csv` (per 100 g); `models.py`, `food_database.py` (CSV validation, Turkish-aware search), `storage.py` (meal log in CSV); 9 tests. | Accepted. (1) Each log entry stores its nutrient values, so editing the database later does not change past days. (2) Python's `lower()` handles Turkish İ/I wrongly, so a custom `normalize()` was needed. (3) A broken CSV line gives an error with its line number. Data check: calories were compared to 4·protein + 4·carbs + 9·fat; the only outlier was beer, which is expected because alcohol has 7 kcal/g. |
| 4. Calculations | Daily totals and a personal calorie target. | `calculator.py`: totals per meal/day, macro shares, BMR (Mifflin-St Jeor), TDEE, goal adjustment (−500 / 0 / +300), BMI; validated `UserProfile`; 15 tests (24 total). | Accepted. (1) Mifflin-St Jeor is considered more accurate than the older Harris-Benedict equation. (2) The target never goes below a safe minimum (1200 kcal women / 1500 kcal men). (3) Pure functions, tested with values I can check by hand (80 kg, 180 cm, 25-year-old man → BMR 1805). |
| 5. User interface | The Streamlit UI. | `app.py` (profile form, Daily / History / Food list tabs, add and delete, CSV download), `ui/charts.py` (Altair charts), `demo.py` (one-click sample week), `ProfileStore`, UI tests (30 total). | Accepted **after I reviewed screenshots and asked for fixes**: cut-off sidebar numbers became a table, English month names on the chart became Turkish, number formats were made consistent, "80.00" in inputs was fixed. Streamlit's usage statistics were turned off (offline use and privacy). Chart colours from a colour-blind-safe palette. |
| 6–7. Tests and README | Missing tests and a README with the sections my instructor requires. **I chose English** for the README because the assignment is in English. | UI tests for delete and profile form (32 total), `python main.py` launcher, README with installation, one run command, input/output, a usage guide with example inputs and expected results, technologies, architecture. | Accepted **after verification, which found four problems:** (1) the project was tested on a clean Python 3.10 environment to back the "3.10+" claim; (2) the README's expected values were checked in the running app, and "891 kcal" was wrong (correct: 890); (3) a Streamlit parameter (`use_container_width`) that has been removed was replaced with `width="stretch"`; (4) the minimum version in `requirements.txt` (1.50) actually failed, so versions were tried one by one and 1.51 was set as the minimum. |
| 8. Submission | Collaboration evidence, demo script, publishing. | This English log, a demo video script (`docs/DEMO_SCRIPT.md`), a ZIP archive and the GitHub repository. | Accepted. |
| 9. English interface | After seeing the finished app, **I decided to make the whole app English** (the AI had chosen a Turkish interface without asking me; I noticed this and changed it). | Translated the interface, the 109 food names and categories, meal names, messages and charts; English number and date formats; old Turkish meal logs are converted automatically; README, screenshots, demo script and presentation updated; 1 new test (33 total). | Accepted **after verification, which found one more problem:** the search used the Turkish rule for capital I (I → ı), so with English food names a search for "ICE" would not find "Ice cream". Search now matches I, İ and ı alike, with a test for both keyboards. The README example was re-checked in the English app (BMR 1,805, target 1,982, eaten 890). |

## AI suggestions I accepted, and why (for the defense)

| Decision | Reason |
|---|---|
| Plain CSV/JSON files instead of a database (SQLite etc.) | One user, small data; files are readable, portable and can be opened in Excel. |
| Core package never imports Streamlit | All logic can be unit-tested; the UI could be replaced without changing the logic. |
| Frozen dataclasses for the models | Values cannot be changed by accident after they are created; validation runs once in `__post_init__`. |
| `@st.cache_resource` for the food database | Streamlit re-runs the script on every click; the CSV is read only once. |
| Storing calculated nutrients in each log row | History stays correct even if `foods.csv` is edited later. |

## Mistakes caught by checking the AI's work

- Sidebar values were cut off ("1.80…"), and the chart showed English month names → found in screenshots, fixed.
- An expected value in the README was off by one (891 vs 890) → found by running the example in the app.
- A deprecated and now removed Streamlit parameter → found in the app's log output, replaced.
- A minimum dependency version that did not actually work → found by testing that exact version.
- A Turkish-only search rule that broke English searches ("ICE" did not find "Ice cream") → found while updating the tests.

The lesson: AI output looked correct but was not always correct. Running the app and the tests on every step
was what made the result reliable.
