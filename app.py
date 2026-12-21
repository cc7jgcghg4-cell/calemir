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

ALL_CATEGORIES = "Tümü"
DEMO_PROFILE = UserProfile(sex="Erkek", age=25, weight_kg=80, height_cm=180,
                           activity="Az hareketli (haftada 1-3 gün spor)", goal="Kilo vermek")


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
        return "Kahvaltı"
    if hour < 16:
        return "Öğle"
    if hour < 22:
        return "Akşam"
    return "Ara öğün"


def kcal(value: float) -> str:
    return f"{value:,.0f} kcal".replace(",", ".")


# --- Sidebar: profile and demo data -------------------------------------------

def render_sidebar(db: FoodDatabase, log: MealLog, profiles: ProfileStore) -> UserProfile | None:
    profile = profiles.load()
    sb = st.sidebar
    sb.header("👤 Profil")

    with sb.form("profile_form"):
        p = profile or DEMO_PROFILE
        sex = st.radio("Cinsiyet", SEXES, index=SEXES.index(p.sex), horizontal=True)
        age = st.number_input("Yaş", min_value=15, max_value=100, value=p.age, step=1)
        weight = st.number_input("Kilo (kg)", min_value=30.0, max_value=300.0, value=float(p.weight_kg), step=0.5, format="%.1f")
        height = st.number_input("Boy (cm)", min_value=100.0, max_value=250.0, value=float(p.height_cm), step=1.0, format="%.0f")
        activity = st.selectbox("Aktivite seviyesi", list(ACTIVITY_LEVELS), index=list(ACTIVITY_LEVELS).index(p.activity))
        goal = st.selectbox("Hedef", list(GOALS), index=list(GOALS).index(p.goal))
        if st.form_submit_button("Profili kaydet", type="primary", use_container_width=True):
            try:
                profiles.save(UserProfile(sex, int(age), weight, height, activity, goal))
            except ValueError as err:
                st.error(str(err))
            else:
                flash("Profil kaydedildi.")
                st.rerun()

    if profile:
        bmi = calc.bmi(profile)
        sb.markdown(
            f"| Ölçüm | Değer |\n|---|---:|\n"
            f"| Bazal metabolizma (BMR) | **{kcal(calc.bmr(profile))}** |\n"
            f"| Günlük harcama (TDEE) | **{kcal(calc.tdee(profile))}** |\n"
            f"| Günlük hedef | **{kcal(calc.daily_target(profile))}** |\n"
            f"| Vücut kitle indeksi | **{bmi:.1f}** ({calc.bmi_category(bmi)}) |"
        )
        sb.caption("BMR: Mifflin-St Jeor · TDEE: BMR × aktivite katsayısı · Hedef: TDEE + hedef ayarı")
    else:
        sb.info("Kişisel kalori hedefini görmek için profili kaydet.")

    sb.divider()
    sb.subheader("🧪 Örnek veri")
    if sb.button("Örnek haftayı yükle", use_container_width=True,
                 help="Son 7 güne örnek öğünler ekler (profil yoksa örnek profil de kaydeder)."):
        log.add_many(build_demo_entries(db, date.today()))
        if profile is None:
            profiles.save(DEMO_PROFILE)
        flash("Son 7 güne örnek öğünler eklendi.")
        st.rerun()

    confirm = sb.checkbox("Tüm kayıtları silmeyi onaylıyorum")
    if sb.button("Tüm kayıtları sil", disabled=not confirm, use_container_width=True):
        log.clear()
        flash("Tüm öğün kayıtları silindi.")
        st.rerun()

    sb.caption(f"Sürüm {__version__}")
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
        st.subheader("Makro dağılımı")
        if entries:
            st.altair_chart(macro_donut(totals, calc.macro_calorie_shares(totals)), use_container_width=True)
            c1, c2, c3 = st.columns(3)
            c1.metric("Protein", f"{totals.protein:.0f} g")
            c2.metric("Karbonhidrat", f"{totals.carbs:.0f} g")
            c3.metric("Yağ", f"{totals.fat:.0f} g")
        else:
            st.caption("Bu gün için henüz kayıt yok.")

    st.divider()
    render_meal_list(log, entries)


def render_summary(profile: UserProfile | None, entries: list[MealEntry]) -> None:
    consumed = calc.total(entries).calories
    if profile is None:
        st.metric("Alınan kalori", kcal(consumed))
        return

    progress = calc.daily_progress(profile, entries)
    c1, c2, c3 = st.columns(3)
    c1.metric("Günlük hedef", kcal(progress.target))
    c2.metric("Alınan", kcal(progress.consumed))
    c3.metric("Kalan", kcal(progress.remaining))
    st.progress(min(progress.percent / 100, 1.0), text=f"Hedefin %{progress.percent:.0f}'i")
    if progress.remaining < 0:
        st.warning(f"Günlük hedef {kcal(-progress.remaining)} aşıldı.", icon="⚠️")


def render_add_food(db: FoodDatabase, log: MealLog, day: date) -> None:
    st.subheader("➕ Besin ekle")
    c1, c2 = st.columns(2)
    category = c1.selectbox("Kategori", [ALL_CATEGORIES, *db.categories()])
    query = c2.text_input("Ara", placeholder="örn. mercimek")

    matches = db.search(query, None if category == ALL_CATEGORIES else category)
    if not matches:
        st.info("Aramaya uyan besin bulunamadı.")
        return

    food = st.selectbox(
        "Besin", matches,
        format_func=lambda f: f"{f.name}  ({f.per_100g.calories:.0f} kcal / 100 g)",
    )
    c1, c2 = st.columns(2)
    grams = c1.number_input("Miktar (gram)", min_value=1.0, max_value=3000.0, value=100.0, step=10.0, format="%.0f")
    meal = c2.selectbox("Öğün", MEAL_TYPES, index=MEAL_TYPES.index(default_meal_for_now()))

    n = food.nutrients_for(grams)
    st.caption(f"**{grams:g} g {food.name}:** {kcal(n.calories)} · "
               f"protein {n.protein:.1f} g · karbonhidrat {n.carbs:.1f} g · yağ {n.fat:.1f} g")

    if st.button("Öğüne ekle", type="primary"):
        log.add(MealEntry.create(day, meal, food, grams))
        flash(f"{food.name} ({grams:g} g) → {meal} öğününe eklendi.")
        st.rerun()


def render_meal_list(log: MealLog, entries: list[MealEntry]) -> None:
    st.subheader("🍽️ Öğünler")
    if not entries:
        st.caption("Henüz besin eklenmedi.")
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
                if c4.button("🗑️", key=f"del_{entry.entry_id}", help="Sil"):
                    log.delete(entry.entry_id)
                    flash(f"{entry.food_name} silindi.")
                    st.rerun()


# --- Tab 2: history ---------------------------------------------------------------

def render_history(log: MealLog, profile: UserProfile | None, end_day: date) -> None:
    all_entries = log.load()
    if not all_entries:
        st.info("Henüz kayıt yok. Kenar çubuğundan örnek haftayı yükleyebilirsin.")
        return

    days = st.radio("Dönem", [7, 14, 30], format_func=lambda d: f"Son {d} gün", horizontal=True)
    start_day = end_day - timedelta(days=days - 1)
    in_range = [e for e in all_entries if start_day <= e.day <= end_day]
    by_day = calc.totals_by_day(in_range)

    if not by_day:
        st.info("Bu dönemde kayıt yok.")
    else:
        target = calc.daily_target(profile) if profile else None
        average = sum(n.calories for n in by_day.values()) / len(by_day)
        c1, c2 = st.columns(2)
        c1.metric("Kayıtlı gün", f"{len(by_day)} / {days}")
        c2.metric("Günlük ortalama", kcal(average),
                  delta=f"{average - target:+,.0f} kcal hedefe göre" if target else None,
                  delta_color="off")
        st.altair_chart(calorie_history({d: n.calories for d, n in by_day.items()}, target),
                        use_container_width=True)

        table = pd.DataFrame([
            {"Tarih": d.strftime("%d.%m.%Y"), "Kalori (kcal)": round(n.calories),
             "Protein (g)": round(n.protein, 1), "Karbonhidrat (g)": round(n.carbs, 1), "Yağ (g)": round(n.fat, 1)}
            for d, n in by_day.items()
        ])
        with st.expander("Tablo görünümü"):
            st.dataframe(table, hide_index=True, use_container_width=True)

    st.download_button("📥 Tüm kayıtları indir (CSV)", data=log.path.read_bytes(),
                       file_name="meal_log.csv", mime="text/csv")


# --- Tab 3: food database ---------------------------------------------------------

def render_food_table(db: FoodDatabase) -> None:
    st.caption(f"{len(db)} besin · değerler 100 gram içindir · kaynak: `data/foods.csv`")
    df = pd.DataFrame([
        {"Besin": f.name, "Kategori": f.category, "Kalori (kcal)": f.per_100g.calories,
         "Protein (g)": f.per_100g.protein, "Karbonhidrat (g)": f.per_100g.carbs, "Yağ (g)": f.per_100g.fat}
        for f in db.all()
    ])
    st.dataframe(df, hide_index=True, use_container_width=True, height=500)


# --- Entry point -----------------------------------------------------------------

def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🥗", layout="wide")

    try:
        db = load_food_database()
    except FoodDatabaseError as err:
        st.error(f"Besin veritabanı okunamadı: {err}")
        st.stop()

    log = MealLog(MEAL_LOG_CSV)
    profile = render_sidebar(db, log, ProfileStore(PROFILE_JSON))

    st.title(f"🥗 {APP_TITLE}")
    show_flash()
    day = st.date_input("Gün", value=date.today(), max_value=date.today(), format="DD.MM.YYYY")

    tab_day, tab_history, tab_foods = st.tabs(["📅 Günlük", "📈 Geçmiş", "📋 Besin listesi"])
    with tab_day:
        render_day(db, log, profile, day)
    with tab_history:
        render_history(log, profile, day)
    with tab_foods:
        render_food_table(db)


if __name__ == "__main__":
    main()
