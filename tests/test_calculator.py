from datetime import date

import pytest

from calorie_counter import calculator as calc
from calorie_counter.models import Food, MealEntry, Nutrients, UserProfile

APPLE = Food("Apple", "Fruits", Nutrients(52, 0.3, 14, 0.2))
EGG = Food("Egg", "Protein", Nutrients(155, 12.6, 1.1, 10.6))
DAY1, DAY2 = date(2026, 12, 20), date(2026, 12, 21)


def make_profile(**overrides) -> UserProfile:
    data = dict(sex="Male", age=25, weight_kg=80, height_cm=180,
                activity="Sedentary (desk job)", goal="Maintain weight")
    data.update(overrides)
    return UserProfile(**data)


@pytest.fixture
def entries() -> list[MealEntry]:
    return [
        MealEntry.create(DAY1, "Breakfast", EGG, 100),    # 155 kcal
        MealEntry.create(DAY2, "Breakfast", EGG, 50),     # 77.5 kcal
        MealEntry.create(DAY2, "Snack", APPLE, 200),  # 104 kcal
    ]


def test_total(entries):
    assert calc.total(entries).calories == pytest.approx(155 + 77.5 + 104)
    assert calc.total([]) == Nutrients()


def test_totals_by_meal_includes_empty_meals(entries):
    by_meal = calc.totals_by_meal(entries)
    assert list(by_meal) == ["Breakfast", "Lunch", "Dinner", "Snack"]
    assert by_meal["Breakfast"].calories == pytest.approx(232.5)
    assert by_meal["Lunch"].calories == 0


def test_totals_by_day_is_sorted(entries):
    by_day = calc.totals_by_day(reversed(entries))
    assert list(by_day) == [DAY1, DAY2]
    assert by_day[DAY2].calories == pytest.approx(181.5)


def test_macro_shares_sum_to_100():
    shares = calc.macro_calorie_shares(Nutrients(0, protein=25, carbs=25, fat=0))
    assert shares == {"protein": 50.0, "carbs": 50.0, "fat": 0.0}
    assert calc.macro_calorie_shares(Nutrients()) == {"protein": 0, "carbs": 0, "fat": 0}


def test_bmr_mifflin_st_jeor():
    # Man: 10*80 + 6.25*180 - 5*25 + 5 = 1805
    assert calc.bmr(make_profile()) == pytest.approx(1805)
    # Woman: 10*60 + 6.25*165 - 5*30 - 161 = 1320.25
    woman = make_profile(sex="Female", age=30, weight_kg=60, height_cm=165)
    assert calc.bmr(woman) == pytest.approx(1320.25)


def test_tdee_and_goal_adjustment():
    assert calc.tdee(make_profile()) == pytest.approx(1805 * 1.2)
    assert calc.daily_target(make_profile(goal="Lose weight")) == pytest.approx(1805 * 1.2 - 500)
    assert calc.daily_target(make_profile(goal="Gain weight")) == pytest.approx(1805 * 1.2 + 300)


def test_target_never_below_safe_minimum():
    small_woman = make_profile(sex="Female", age=70, weight_kg=45, height_cm=150, goal="Lose weight")
    assert calc.daily_target(small_woman) == 1200


def test_bmi():
    assert calc.bmi(make_profile()) == pytest.approx(24.69, abs=0.01)
    assert calc.bmi_category(17) == "Underweight"
    assert calc.bmi_category(24.9) == "Normal"
    assert calc.bmi_category(25) == "Overweight"
    assert calc.bmi_category(31) == "Obese"


def test_daily_progress(entries):
    progress = calc.daily_progress(make_profile(), [e for e in entries if e.day == DAY2])
    assert progress.consumed == pytest.approx(181.5)
    assert progress.remaining == pytest.approx(1805 * 1.2 - 181.5)
    assert 0 < progress.percent < 100


@pytest.mark.parametrize("field,value", [("age", 10), ("weight_kg", 500), ("height_cm", 50),
                                         ("sex", "?"), ("activity", "?"), ("goal", "?")])
def test_invalid_profile_is_rejected(field, value):
    with pytest.raises(ValueError):
        make_profile(**{field: value})
