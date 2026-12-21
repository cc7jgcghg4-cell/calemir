"""Calorie counter core package.

Layers (each in its own module, the UI depends on them, never the reverse):
    config         -> file paths and constants
    models         -> data classes (Food, MealEntry, UserProfile)
    food_database  -> reading and searching the food CSV
    storage        -> saving and loading the meal log
    calculator     -> calorie/macro totals, BMR and daily target
"""

__version__ = "0.2.0"
