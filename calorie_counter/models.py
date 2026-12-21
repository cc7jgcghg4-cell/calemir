"""Data classes shared by every layer of the application."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date

# Meal types shown in the UI and stored in the log.
MEAL_TYPES: tuple[str, ...] = ("Kahvaltı", "Öğle", "Akşam", "Ara öğün")


@dataclass(frozen=True)
class Nutrients:
    """An amount of energy (kcal) and macronutrients (grams)."""

    calories: float = 0.0
    protein: float = 0.0
    carbs: float = 0.0
    fat: float = 0.0

    def __add__(self, other: Nutrients) -> Nutrients:
        return Nutrients(
            calories=self.calories + other.calories,
            protein=self.protein + other.protein,
            carbs=self.carbs + other.carbs,
            fat=self.fat + other.fat,
        )

    def scaled(self, factor: float) -> Nutrients:
        return Nutrients(
            calories=self.calories * factor,
            protein=self.protein * factor,
            carbs=self.carbs * factor,
            fat=self.fat * factor,
        )


@dataclass(frozen=True)
class Food:
    """A food from the database. `per_100g` holds values for 100 grams."""

    name: str
    category: str
    per_100g: Nutrients

    def nutrients_for(self, grams: float) -> Nutrients:
        """Nutrients in a portion of `grams` grams."""
        if grams <= 0:
            raise ValueError("Porsiyon miktarı 0'dan büyük olmalı.")
        return self.per_100g.scaled(grams / 100)


@dataclass(frozen=True)
class MealEntry:
    """One line of the meal log: a portion of a food eaten on a given day.

    The nutrient values are stored (not recomputed from the database), so
    old log entries stay correct even if the food database is edited later.
    """

    day: date
    meal: str
    food_name: str
    grams: float
    nutrients: Nutrients
    entry_id: str = field(default_factory=lambda: uuid.uuid4().hex)

    @classmethod
    def create(cls, day: date, meal: str, food: Food, grams: float) -> MealEntry:
        if meal not in MEAL_TYPES:
            raise ValueError(f"Geçersiz öğün: {meal!r}")
        return cls(
            day=day,
            meal=meal,
            food_name=food.name,
            grams=grams,
            nutrients=food.nutrients_for(grams),
        )
