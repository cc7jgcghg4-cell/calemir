"""Sample week of meals, so the app can be tried (and demoed) without typing data."""

from __future__ import annotations

import random
from datetime import date, timedelta

from .food_database import FoodDatabase
from .models import MealEntry

# (meal, food name, grams) options per meal; one or two are picked per meal.
_MENU = {
    "Breakfast": [("Egg (boiled)", 100), ("White cheese (feta-style)", 40), ("Tomato", 80), ("Cucumber", 80),
                  ("Simit (sesame bread ring)", 100), ("Oats", 50), ("Menemen (eggs with tomato and pepper)", 200)],
    "Lunch": [("Lentil soup", 300), ("Chicken breast (grilled)", 150), ("Bulgur pilaf", 150),
              ("Lahmacun (Turkish flatbread pizza)", 180), ("Shepherd's salad", 150), ("Chicken doner", 200)],
    "Dinner": [("Kofte meatballs (grilled)", 150), ("Rice pilaf", 150), ("White bean stew with meat", 250),
               ("Salmon (baked)", 150), ("Yogurt (whole milk)", 150), ("Green beans in olive oil", 200)],
    "Snack": [("Apple", 150), ("Banana", 120), ("Walnuts", 30), ("Almonds", 25), ("Baklava", 80)],
}


def build_demo_entries(db: FoodDatabase, end_day: date, days: int = 7, seed: int = 42) -> list[MealEntry]:
    """Meals for the `days` days ending on `end_day`. Same seed -> same week."""
    rng = random.Random(seed)
    entries = []
    for offset in range(days - 1, -1, -1):
        day = end_day - timedelta(days=offset)
        for meal, options in _MENU.items():
            for name, grams in rng.sample(options, k=rng.randint(1, 2)):
                entries.append(MealEntry.create(day, meal, db.get(name), grams))
    return entries
