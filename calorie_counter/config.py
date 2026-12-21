"""Central configuration: every file path the application uses lives here.

Paths are built relative to this file with pathlib, so the project runs
from any folder on Windows, macOS or Linux (no hardcoded C:\\Users\\... paths).
"""

from pathlib import Path

# Project root = the folder that contains the `calorie_counter` package.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

# Input: the food database shipped with the project (demo data).
FOODS_CSV = DATA_DIR / "foods.csv"

# Output: the user's meal log, created automatically on first use.
MEAL_LOG_CSV = DATA_DIR / "meal_log.csv"

# Output: the user's saved profile (body data and goal).
PROFILE_JSON = DATA_DIR / "profile.json"

APP_TITLE = "Calorie Counter"
