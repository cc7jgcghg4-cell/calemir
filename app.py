"""Streamlit user interface. Run with:  streamlit run app.py

This file only handles layout and user input; every calculation and file
operation is delegated to the `calorie_counter` package.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

from calorie_counter import __version__
from calorie_counter import calculator as calc
from calorie_counter.config import APP_TITLE, FOODS_CSV, MEAL_LOG_CSV, PROFILE_JSON
from calorie_counter.demo import build_demo_entries
from calorie_counter.food_database import FoodDatabase, FoodDatabaseError
from calorie_counter.models import ACTIVITY_LEVELS, GOALS, MEAL_TYPES, SEXES, MealEntry, UserProfile
from calorie_counter.storage import MealLog, ProfileStore
from ui.charts import calorie_history, macro_donut

ALL_CATEGORIES = "All"
DEMO_PROFILE = UserProfile(sex="Male", age=25, weight_kg=80, height_cm=180,
                           activity="Lightly active (sport 1-3 days/week)", goal="Lose weight")


@st.cache_resource
def load_food_database() -> FoodDatabase:
    """Read the CSV once per server start instead of on every click."""
    return FoodDatabase.from_csv(FOODS_CSV)


# --- Small helpers -------------------------------------------------------------

def flash(message: str) -> None:
    """Show a success message after the next rerun."""
    st.session_state["flash"] = message


def show_flash() -> None:
    if message := st.session_state.pop("flash", None):
        st.success(message, icon="✅")


def default_meal_for_now() -> str:
    hour = datetime.now().hour
    if hour < 11:
        return "Breakfast"
    if hour < 16:
        return "Lunch"
    if hour < 22:
        return "Dinner"
    return "Snack"


def kcal(value: float) -> str:
    return f"{value:,.0f} kcal"


# --- Sidebar: profile and demo data -------------------------------------------

def render_sidebar(db: FoodDatabase, log: MealLog, profiles: ProfileStore) -> UserProfile | None:
    profile = profiles.load()
    sb = st.sidebar
    sb.header("👤 Profile")

    with sb.form("profile_form"):
        p = profile or DEMO_PROFILE
        sex = st.radio("Sex", SEXES, index=SEXES.index(p.sex), horizontal=True)
        age = st.number_input("Age", min_value=15, max_value=100, value=p.age, step=1)
        weight = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=float(p.weight_kg), step=0.5, format="%.1f")
        height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=float(p.height_cm), step=1.0, format="%.0f")
        activity = st.selectbox("Activity level", list(ACTIVITY_LEVELS), index=list(ACTIVITY_LEVELS).index(p.activity))
        goal = st.selectbox("Goal", list(GOALS), index=list(GOALS).index(p.goal))
        if st.form_submit_button("Save profile", type="primary", width="stretch"):
            try:
                profiles.save(UserProfile(sex, int(age), weight, height, activity, goal))
            except ValueError as err:
                st.error(str(err))
            else:
                flash("Profile saved.")
                st.rerun()

    if profile:
        bmi = calc.bmi(profile)
        sb.markdown(
            f"| Measure | Value |\n|---|---:|\n"
            f"| Basal metabolic rate (BMR) | **{kcal(calc.bmr(profile))}** |\n"
            f"| Daily expenditure (TDEE) | **{kcal(calc.tdee(profile))}** |\n"
            f"| Daily target | **{kcal(calc.daily_target(profile))}** |\n"
            f"| Body mass index | **{bmi:.1f}** ({calc.bmi_category(bmi)}) |"
        )
        sb.caption("BMR: Mifflin-St Jeor · TDEE: BMR × activity factor · Target: TDEE + goal adjustment")
    else:
        sb.info("Save your profile to see your personal calorie target.")

    sb.divider()
    sb.subheader("🧪 Sample data")
    if sb.button("Load sample week", width="stretch",
                 help="Adds sample meals to the last 7 days (and a sample profile if none is saved)."):
        log.add_many(build_demo_entries(db, date.today()))
        if profile is None:
            profiles.save(DEMO_PROFILE)
        flash("Sample meals added to the last 7 days.")
        st.rerun()

    confirm = sb.checkbox("I confirm deleting all records")
    if sb.button("Delete all records", disabled=not confirm, width="stretch"):
        log.clear()
        flash("All meal records deleted.")
        st.rerun()

    sb.caption(f"Version {__version__}")
    return profile


# --- Tab 1: the selected day ----------------------------------------------------

def render_day(db: FoodDatabase, log: MealLog, profile: UserProfile | None, day: date) -> None:
    entries = log.entries_for(day)
    totals = calc.total(entries)

    render_summary(profile, entries)

    left, right = st.columns([3, 2], gap="large")
    with left:
        render_add_food(db, log, day)
    with right:
        st.subheader("Macro split")
        if entries:
            st.altair_chart(macro_donut(totals, calc.macro_calorie_shares(totals)), width="stretch")
            c1, c2, c3 = st.columns(3)
            c1.metric("Protein", f"{totals.protein:.0f} g")
            c2.metric("Carbs", f"{totals.carbs:.0f} g")
            c3.metric("Fat", f"{totals.fat:.0f} g")
        else:
            st.caption("No entries for this day yet.")

    st.divider()
    render_meal_list(log, entries)


def render_summary(profile: UserProfile | None, entries: list[MealEntry]) -> None:
    consumed = calc.total(entries).calories
    if profile is None:
        st.metric("Calories eaten", kcal(consumed))
        return

    progress = calc.daily_progress(profile, entries)
    c1, c2, c3 = st.columns(3)
    c1.metric("Daily target", kcal(progress.target))
    c2.metric("Eaten", kcal(progress.consumed))
    c3.metric("Remaining", kcal(progress.remaining))
    st.progress(min(progress.percent / 100, 1.0), text=f"{progress.percent:.0f}% of target")
    if progress.remaining < 0:
        st.warning(f"Daily target exceeded by {kcal(-progress.remaining)}.", icon="⚠️")


def render_add_food(db: FoodDatabase, log: MealLog, day: date) -> None:
    st.subheader("➕ Add food")
    c1, c2 = st.columns(2)
    category = c1.selectbox("Category", [ALL_CATEGORIES, *db.categories()])
    query = c2.text_input("Search", placeholder="e.g. lentil")

    matches = db.search(query, None if category == ALL_CATEGORIES else category)
    if not matches:
        st.info("No food matches your search.")
        return

    food = st.selectbox(
        "Food", matches,
        format_func=lambda f: f"{f.name}  ({f.per_100g.calories:.0f} kcal / 100 g)",
    )
    c1, c2 = st.columns(2)
    grams = c1.number_input("Amount (grams)", min_value=1.0, max_value=3000.0, value=100.0, step=10.0, format="%.0f")
    meal = c2.selectbox("Meal", MEAL_TYPES, index=MEAL_TYPES.index(default_meal_for_now()))

    n = food.nutrients_for(grams)
    st.caption(f"**{grams:g} g {food.name}:** {kcal(n.calories)} · "
               f"protein {n.protein:.1f} g · carbs {n.carbs:.1f} g · fat {n.fat:.1f} g")

    if st.button("Add to meal", type="primary"):
        log.add(MealEntry.create(day, meal, food, grams))
        flash(f"{food.name} ({grams:g} g) added to {meal}.")
        st.rerun()


def render_meal_list(log: MealLog, entries: list[MealEntry]) -> None:
    st.subheader("🍽️ Meals")
    if not entries:
        st.caption("No food added yet.")
        return

    by_meal = calc.totals_by_meal(entries)
    for meal in MEAL_TYPES:
        meal_entries = [e for e in entries if e.meal == meal]
        if not meal_entries:
            continue
        with st.expander(f"**{meal}** — {kcal(by_meal[meal].calories)}", expanded=True):
            for entry in meal_entries:
                c1, c2, c3, c4 = st.columns([5, 2, 2, 1])
                c1.write(entry.food_name)
                c2.write(f"{entry.grams:g} g")
                c3.write(kcal(entry.nutrients.calories))
                if c4.button("🗑️", key=f"del_{entry.entry_id}", help="Delete"):
                    log.delete(entry.entry_id)
                    flash(f"{entry.food_name} deleted.")
                    st.rerun()


# --- Tab 2: history ---------------------------------------------------------------

def render_history(log: MealLog, profile: UserProfile | None, end_day: date) -> None:
    all_entries = log.load()
    if not all_entries:
        st.info("No records yet. You can load a sample week from the sidebar.")
        return

    days = st.radio("Period", [7, 14, 30], format_func=lambda d: f"Last {d} days", horizontal=True)
    start_day = end_day - timedelta(days=days - 1)
    in_range = [e for e in all_entries if start_day <= e.day <= end_day]
    by_day = calc.totals_by_day(in_range)

    if not by_day:
        st.info("No records in this period.")
    else:
        target = calc.daily_target(profile) if profile else None
        average = sum(n.calories for n in by_day.values()) / len(by_day)
        c1, c2 = st.columns(2)
        c1.metric("Days logged", f"{len(by_day)} / {days}")
        c2.metric("Daily average", kcal(average),
                  delta=f"{average - target:+,.0f} kcal vs. target" if target else None,
                  delta_color="off")
        st.altair_chart(calorie_history({d: n.calories for d, n in by_day.items()}, target),
                        width="stretch")

        table = pd.DataFrame([
            {"Date": d.isoformat(), "Calories (kcal)": round(n.calories),
             "Protein (g)": round(n.protein, 1), "Carbs (g)": round(n.carbs, 1), "Fat (g)": round(n.fat, 1)}
            for d, n in by_day.items()
        ])
        with st.expander("Table view"):
            st.dataframe(table, hide_index=True, width="stretch")

    st.download_button("📥 Download all records (CSV)", data=log.path.read_bytes(),
                       file_name="meal_log.csv", mime="text/csv")


# --- Tab 3: food database ---------------------------------------------------------

def render_food_table(db: FoodDatabase) -> None:
    st.caption(f"{len(db)} foods · values per 100 grams · source: `data/foods.csv`")
    df = pd.DataFrame([
        {"Food": f.name, "Category": f.category, "Calories (kcal)": f.per_100g.calories,
         "Protein (g)": f.per_100g.protein, "Carbs (g)": f.per_100g.carbs, "Fat (g)": f.per_100g.fat}
        for f in db.all()
    ])
    st.dataframe(df, hide_index=True, width="stretch", height=500)


# --- Entry point -----------------------------------------------------------------

def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🥗", layout="wide")

    try:
        db = load_food_database()
    except FoodDatabaseError as err:
        st.error(f"Could not read the food database: {err}")
        st.stop()

    log = MealLog(MEAL_LOG_CSV)
    profile = render_sidebar(db, log, ProfileStore(PROFILE_JSON))

    st.title(f"🥗 {APP_TITLE}")
    show_flash()
    day = st.date_input("Day", value=date.today(), max_value=date.today(), format="YYYY-MM-DD")

    tab_day, tab_history, tab_foods = st.tabs(["📅 Daily", "📈 History", "📋 Food list"])
    with tab_day:
        render_day(db, log, profile, day)
    with tab_history:
        render_history(log, profile, day)
    with tab_foods:
        render_food_table(db)


if __name__ == "__main__":
    main()
