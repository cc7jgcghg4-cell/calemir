"""Saving and loading the meal log (a CSV file the user can also open in Excel)."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict
from datetime import date
from pathlib import Path

from .models import MealEntry, Nutrients, UserProfile

LOG_COLUMNS = ("entry_id", "date", "meal", "food_name", "grams", "calories", "protein", "carbs", "fat")

# Meal names used by version 0.1 (Turkish UI), so older log files still load.
LEGACY_MEAL_NAMES = {"Kahvaltı": "Breakfast", "Öğle": "Lunch", "Akşam": "Dinner", "Ara öğün": "Snack"}


class MealLog:
    """Meal log stored in a CSV file. The file is created on first write."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[MealEntry]:
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8", newline="") as f:
            return [_row_to_entry(row) for row in csv.DictReader(f)]

    def add(self, entry: MealEntry) -> None:
        is_new = not self.path.exists()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_COLUMNS)
            if is_new:
                writer.writeheader()
            writer.writerow(_entry_to_row(entry))

    def delete(self, entry_id: str) -> bool:
        """Remove one entry. Returns False if no entry has that id."""
        entries = self.load()
        kept = [e for e in entries if e.entry_id != entry_id]
        if len(kept) == len(entries):
            return False
        self._write_all(kept)
        return True

    def entries_for(self, day: date) -> list[MealEntry]:
        return [e for e in self.load() if e.day == day]

    def add_many(self, entries: list[MealEntry]) -> None:
        for entry in entries:
            self.add(entry)

    def clear(self) -> None:
        self.path.unlink(missing_ok=True)

    def _write_all(self, entries: list[MealEntry]) -> None:
        with self.path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_COLUMNS)
            writer.writeheader()
            writer.writerows(_entry_to_row(e) for e in entries)


class ProfileStore:
    """The user's profile, saved as a small JSON file."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> UserProfile | None:
        """The saved profile, or None if there is none or it is unreadable."""
        if not self.path.exists():
            return None
        try:
            return UserProfile(**json.loads(self.path.read_text(encoding="utf-8")))
        except (ValueError, TypeError):
            # Corrupt or outdated file: ask the user to fill in the form again.
            return None

    def save(self, profile: UserProfile) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(asdict(profile), ensure_ascii=False, indent=2), encoding="utf-8")


def _entry_to_row(entry: MealEntry) -> dict[str, str]:
    n = entry.nutrients
    return {
        "entry_id": entry.entry_id,
        "date": entry.day.isoformat(),
        "meal": entry.meal,
        "food_name": entry.food_name,
        "grams": f"{entry.grams:g}",
        "calories": f"{n.calories:.1f}",
        "protein": f"{n.protein:.1f}",
        "carbs": f"{n.carbs:.1f}",
        "fat": f"{n.fat:.1f}",
    }


def _row_to_entry(row: dict[str, str]) -> MealEntry:
    return MealEntry(
        entry_id=row["entry_id"],
        day=date.fromisoformat(row["date"]),
        meal=LEGACY_MEAL_NAMES.get(row["meal"], row["meal"]),
        food_name=row["food_name"],
        grams=float(row["grams"]),
        nutrients=Nutrients(
            calories=float(row["calories"]),
            protein=float(row["protein"]),
            carbs=float(row["carbs"]),
            fat=float(row["fat"]),
        ),
    )
