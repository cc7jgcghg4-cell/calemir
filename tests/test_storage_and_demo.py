from datetime import date, timedelta

from calorie_counter.config import FOODS_CSV
from calorie_counter.demo import build_demo_entries
from calorie_counter.food_database import FoodDatabase
from calorie_counter.models import UserProfile
from calorie_counter.storage import MealLog, ProfileStore

PROFILE = UserProfile("Kadın", 30, 60.0, 165.0, "Hareketsiz (masa başı)", "Kiloyu korumak")


def test_profile_round_trip(tmp_path):
    store = ProfileStore(tmp_path / "profile.json")
    assert store.load() is None
    store.save(PROFILE)
    assert store.load() == PROFILE


def test_corrupt_profile_returns_none(tmp_path):
    path = tmp_path / "profile.json"
    path.write_text("{bozuk json", encoding="utf-8")
    assert ProfileStore(path).load() is None
    path.write_text('{"sex": "Kadın", "age": 5}', encoding="utf-8")
    assert ProfileStore(path).load() is None


def test_demo_week_is_valid_and_repeatable(tmp_path):
    db = FoodDatabase.from_csv(FOODS_CSV)
    end = date(2026, 12, 21)
    entries = build_demo_entries(db, end)
    assert {e.day for e in entries} == {end - timedelta(days=i) for i in range(7)}
    assert entries[0].food_name == build_demo_entries(db, end)[0].food_name

    log = MealLog(tmp_path / "log.csv")
    log.add_many(entries)
    assert len(log.load()) == len(entries)
    log.clear()
    assert log.load() == []
