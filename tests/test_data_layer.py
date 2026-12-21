from datetime import date

import pytest

from calorie_counter.config import FOODS_CSV
from calorie_counter.food_database import FoodDatabase, FoodDatabaseError, normalize
from calorie_counter.models import Food, MealEntry, Nutrients
from calorie_counter.storage import MealLog


@pytest.fixture
def db() -> FoodDatabase:
    return FoodDatabase.from_csv(FOODS_CSV)


def test_demo_database_loads(db):
    assert len(db) >= 100
    assert "Tahıllar" in db.categories()


def test_portion_is_scaled_from_100g(db):
    egg = db.get("Yumurta (haşlanmış)")  # 155 kcal / 100 g
    assert egg.nutrients_for(50).calories == pytest.approx(77.5)


def test_portion_must_be_positive(db):
    with pytest.raises(ValueError):
        db.get("Elma").nutrients_for(0)


def test_search_handles_turkish_letters(db):
    assert normalize("İSKENDER") == "iskender"
    assert [f.name for f in db.search("İSKENDER")] == ["İskender"]
    assert any(f.name == "Simit" for f in db.search("sim"))


def test_search_by_category(db):
    results = db.search("", category="Meyveler")
    assert results and all(f.category == "Meyveler" for f in results)


def test_bad_csv_is_rejected(tmp_path):
    bad = tmp_path / "foods.csv"
    bad.write_text("name,category,calories,protein,carbs,fat\nElma,Meyve,abc,0,0,0\n", encoding="utf-8")
    with pytest.raises(FoodDatabaseError, match="Satır 2"):
        FoodDatabase.from_csv(bad)

    bad.write_text("name,calories\nElma,52\n", encoding="utf-8")
    with pytest.raises(FoodDatabaseError, match="Eksik sütun"):
        FoodDatabase.from_csv(bad)


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(FoodDatabaseError):
        FoodDatabase.from_csv(tmp_path / "yok.csv")


def test_meal_log_round_trip(tmp_path):
    log = MealLog(tmp_path / "log.csv")
    assert log.load() == []

    apple = Food("Elma", "Meyveler", Nutrients(52, 0.3, 14, 0.2))
    today, yesterday = date(2026, 12, 21), date(2026, 12, 20)
    e1 = MealEntry.create(today, "Kahvaltı", apple, 150)
    e2 = MealEntry.create(yesterday, "Akşam", apple, 100)
    log.add(e1)
    log.add(e2)

    loaded = log.entries_for(today)
    assert len(loaded) == 1
    assert loaded[0].food_name == "Elma"
    assert loaded[0].nutrients.calories == pytest.approx(78.0)

    assert log.delete(e1.entry_id) is True
    assert log.delete(e1.entry_id) is False
    assert [e.entry_id for e in log.load()] == [e2.entry_id]


def test_invalid_meal_type_is_rejected():
    apple = Food("Elma", "Meyveler", Nutrients(52, 0.3, 14, 0.2))
    with pytest.raises(ValueError):
        MealEntry.create(date.today(), "Gece yarısı", apple, 100)
