"""Sample week of meals, so the app can be tried (and demoed) without typing data."""

from __future__ import annotations

import random
from datetime import date, timedelta

from .food_database import FoodDatabase
from .models import MealEntry

# (meal, food name, grams) options per meal; one or two are picked per meal.
_MENU = {
    "Kahvaltı": [("Yumurta (haşlanmış)", 100), ("Beyaz peynir", 40), ("Domates", 80),
                 ("Salatalık", 80), ("Simit", 100), ("Yulaf ezmesi", 50), ("Menemen", 200)],
    "Öğle": [("Mercimek çorbası", 300), ("Tavuk göğsü (ızgara)", 150), ("Bulgur pilavı", 150),
             ("Lahmacun", 180), ("Çoban salata", 150), ("Döner (tavuk)", 200)],
    "Akşam": [("Köfte (ızgara)", 150), ("Pirinç pilavı", 150), ("Kuru fasulye yemeği (etli)", 250),
              ("Somon (fırın)", 150), ("Yoğurt (tam yağlı)", 150), ("Taze fasulye (zeytinyağlı)", 200)],
    "Ara öğün": [("Elma", 150), ("Muz", 120), ("Ceviz", 30), ("Badem", 25), ("Baklava", 80)],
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
