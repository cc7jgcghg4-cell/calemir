"""Loading, validating and searching the food database CSV."""

from __future__ import annotations

import csv
from pathlib import Path

from .models import Food, Nutrients

REQUIRED_COLUMNS = ("name", "category", "calories", "protein", "carbs", "fat")


class FoodDatabaseError(Exception):
    """Raised when the food CSV is missing or malformed."""


def normalize(text: str) -> str:
    """Lower-case text for searching, so 'ICE', 'ice' and Turkish 'İCE' / 'ıce' all match.

    Python's str.lower() turns the Turkish 'İ' into 'i' + a combining dot, which
    would never match a plain 'i'. Both Turkish i letters (İ and ı) are therefore
    mapped to 'i' first, so search works whether the keyboard is English or Turkish.
    """
    return text.replace("İ", "i").replace("ı", "i").lower().strip()


class FoodDatabase:
    def __init__(self, foods: list[Food]) -> None:
        self._foods = {food.name: food for food in foods}

    @classmethod
    def from_csv(cls, path: Path) -> FoodDatabase:
        if not path.exists():
            raise FoodDatabaseError(f"Food file not found: {path}")

        with path.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            missing = set(REQUIRED_COLUMNS) - set(reader.fieldnames or [])
            if missing:
                raise FoodDatabaseError(f"Missing column(s): {', '.join(sorted(missing))}")
            # Row numbers start at 2 because line 1 is the header.
            foods = [_parse_row(row, line) for line, row in enumerate(reader, start=2)]

        if not foods:
            raise FoodDatabaseError("The food file is empty.")
        return cls(foods)

    def __len__(self) -> int:
        return len(self._foods)

    def all(self) -> list[Food]:
        return sorted(self._foods.values(), key=lambda f: normalize(f.name))

    def get(self, name: str) -> Food:
        try:
            return self._foods[name]
        except KeyError:
            raise KeyError(f"Food not found: {name!r}") from None

    def categories(self) -> list[str]:
        return sorted({food.category for food in self._foods.values()})

    def search(self, query: str = "", category: str | None = None) -> list[Food]:
        """Foods whose name contains `query`; optionally only one category."""
        q = normalize(query)
        return [
            food
            for food in self.all()
            if q in normalize(food.name) and (category is None or food.category == category)
        ]


def _parse_row(row: dict[str, str], line: int) -> Food:
    name = (row["name"] or "").strip()
    if not name:
        raise FoodDatabaseError(f"Line {line}: the food name is empty.")
    try:
        values = {key: float(row[key]) for key in ("calories", "protein", "carbs", "fat")}
    except (TypeError, ValueError):
        raise FoodDatabaseError(f"Line {line} ({name}): value is not a number.") from None
    if any(v < 0 for v in values.values()):
        raise FoodDatabaseError(f"Line {line} ({name}): values cannot be negative.")
    return Food(name=name, category=(row["category"] or "Other").strip(), per_100g=Nutrients(**values))
