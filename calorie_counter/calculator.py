"""Pure calculation functions: no file access, no UI. Easy to unit-test."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from .models import ACTIVITY_LEVELS, GOALS, MEAL_TYPES, MealEntry, Nutrients, UserProfile

# Energy per gram of each macronutrient (Atwater factors).
KCAL_PER_GRAM = {"protein": 4, "carbs": 4, "fat": 9}

# Commonly cited lower limits for an unsupervised diet. The target is never
# set below these, even if the goal adjustment would push it lower.
MIN_DAILY_CALORIES = {"Male": 1500, "Female": 1200}


# --- Intake totals ---------------------------------------------------------

def total(entries: Iterable[MealEntry]) -> Nutrients:
    result = Nutrients()
    for entry in entries:
        result += entry.nutrients
    return result


def totals_by_meal(entries: Iterable[MealEntry]) -> dict[str, Nutrients]:
    """Totals per meal type, in the fixed order of MEAL_TYPES (empty meals = 0)."""
    result = {meal: Nutrients() for meal in MEAL_TYPES}
    for entry in entries:
        result[entry.meal] += entry.nutrients
    return result


def totals_by_day(entries: Iterable[MealEntry]) -> dict[date, Nutrients]:
    """Totals per day, sorted by date (for the history chart)."""
    result: dict[date, Nutrients] = {}
    for entry in entries:
        result[entry.day] = result.get(entry.day, Nutrients()) + entry.nutrients
    return dict(sorted(result.items()))


def macro_calorie_shares(n: Nutrients) -> dict[str, float]:
    """Percentage of calories coming from protein, carbs and fat (sums to 100).

    Calculated from grams × Atwater factors rather than the stored calorie
    value, so the three shares are consistent with each other.
    """
    kcal = {name: getattr(n, name) * factor for name, factor in KCAL_PER_GRAM.items()}
    macro_total = sum(kcal.values())
    if macro_total == 0:
        return {name: 0.0 for name in kcal}
    return {name: 100 * value / macro_total for name, value in kcal.items()}


# --- Daily target ------------------------------------------------------------

def bmr(profile: UserProfile) -> float:
    """Basal metabolic rate with the Mifflin-St Jeor equation (kcal/day)."""
    base = 10 * profile.weight_kg + 6.25 * profile.height_cm - 5 * profile.age
    return base + 5 if profile.sex == "Male" else base - 161


def tdee(profile: UserProfile) -> float:
    """Total daily energy expenditure = BMR × activity multiplier."""
    return bmr(profile) * ACTIVITY_LEVELS[profile.activity]


def daily_target(profile: UserProfile) -> float:
    """Calorie target for the user's goal, never below the safe minimum."""
    target = tdee(profile) + GOALS[profile.goal]
    return max(target, MIN_DAILY_CALORIES[profile.sex])


def bmi(profile: UserProfile) -> float:
    height_m = profile.height_cm / 100
    return profile.weight_kg / height_m**2


def bmi_category(value: float) -> str:
    """WHO adult BMI categories."""
    if value < 18.5:
        return "Underweight"
    if value < 25:
        return "Normal"
    if value < 30:
        return "Overweight"
    return "Obese"


# --- Progress for one day -----------------------------------------------------

@dataclass(frozen=True)
class DailyProgress:
    target: float
    consumed: float

    @property
    def remaining(self) -> float:
        """Calories left for the day; negative means the target was exceeded."""
        return self.target - self.consumed

    @property
    def percent(self) -> float:
        return 100 * self.consumed / self.target if self.target else 0.0


def daily_progress(profile: UserProfile, entries: Iterable[MealEntry]) -> DailyProgress:
    return DailyProgress(target=daily_target(profile), consumed=total(entries).calories)
