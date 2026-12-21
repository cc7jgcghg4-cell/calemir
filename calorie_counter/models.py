"""Data classes shared by every layer of the application."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date

# Meal types shown in the UI and stored in the log.
MEAL_TYPES: tuple[str, ...] = ("Breakfast", "Lunch", "Dinner", "Snack")

# Physical activity multipliers applied to BMR (standard Harris-Benedict/Mifflin factors).
ACTIVITY_LEVELS: dict[str, float] = {
    "Sedentary (desk job)": 1.2,
    "Lightly active (sport 1-3 days/week)": 1.375,
    "Moderately active (sport 3-5 days/week)": 1.55,
    "Very active (sport 6-7 days/week)": 1.725,
    "Extra active (physical job / training twice a day)": 1.9,
}

# Daily calorie adjustment for each goal (kcal). -500 kcal/day ≈ -0.5 kg/week.
GOALS: dict[str, int] = {
    "Lose weight": -500,
    "Maintain weight": 0,
    "Gain weight": 300,
}

SEXES: tuple[str, ...] = ("Male", "Female")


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
            raise ValueError("Portion size must be greater than 0.")
        return self.per_100g.scaled(grams / 100)


@dataclass(frozen=True)
class UserProfile:
    """Body data needed to compute the daily calorie target."""

    sex: str
    age: int
    weight_kg: float
    height_cm: float
    activity: str
    goal: str

    def __post_init__(self) -> None:
        if self.sex not in SEXES:
            raise ValueError(f"Invalid sex: {self.sex!r}")
        if not 15 <= self.age <= 100:
            raise ValueError("Age must be between 15 and 100.")
        if not 30 <= self.weight_kg <= 300:
            raise ValueError("Weight must be between 30 and 300 kg.")
        if not 100 <= self.height_cm <= 250:
            raise ValueError("Height must be between 100 and 250 cm.")
        if self.activity not in ACTIVITY_LEVELS:
            raise ValueError(f"Invalid activity level: {self.activity!r}")
        if self.goal not in GOALS:
            raise ValueError(f"Invalid goal: {self.goal!r}")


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
            raise ValueError(f"Invalid meal: {meal!r}")
        return cls(
            day=day,
            meal=meal,
            food_name=food.name,
            grams=grams,
            nutrients=food.nutrients_for(grams),
        )
