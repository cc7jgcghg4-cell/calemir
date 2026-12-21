"""Altair chart builders. They take plain numbers and return a chart object."""

from __future__ import annotations

from datetime import date

import altair as alt
import pandas as pd

from calorie_counter.models import Nutrients

# Fixed English names: strftime("%b") would follow the computer's language.
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _day_label(d: date) -> str:
    return f"{MONTHS[d.month - 1]} {d.day}"


def _thousands(value: float) -> str:
    """Thousands separator: 1982 -> '1,982'."""
    return f"{value:,.0f}"


# First three slots of a colour-blind-safe categorical palette (validated as a
# set of three). Each macro always keeps the same colour.
MACRO_COLORS = {"Protein": "#257de0", "Carbs": "#f47230", "Fat": "#00b894"}
BAR_COLOR = "#257de0"
TARGET_COLOR = "#888888"


def macro_donut(totals: Nutrients, shares: dict[str, float]) -> alt.Chart:
    df = pd.DataFrame({
        "Macro": list(MACRO_COLORS),
        "Grams": [totals.protein, totals.carbs, totals.fat],
        "Share": [shares["protein"], shares["carbs"], shares["fat"]],
    })
    return (
        alt.Chart(df)
        .mark_arc(innerRadius=60, outerRadius=100, padAngle=0.02, cornerRadius=4)
        .encode(
            theta=alt.Theta("Share:Q", stack=True),
            color=alt.Color(
                "Macro:N",
                scale=alt.Scale(domain=list(MACRO_COLORS), range=list(MACRO_COLORS.values())),
                sort=list(MACRO_COLORS),
                legend=alt.Legend(title=None, orient="bottom"),
            ),
            order=alt.Order("Macro:N", sort="descending"),
            tooltip=[
                alt.Tooltip("Macro:N"),
                alt.Tooltip("Grams:Q", format=".1f", title="Amount (g)"),
                alt.Tooltip("Share:Q", format=".0f", title="Share of calories (%)"),
            ],
        )
        .properties(height=260)
    )


def calorie_history(daily_calories: dict[date, float], target: float | None) -> alt.Chart:
    df = pd.DataFrame({
        "Day": [_day_label(d) for d in daily_calories],
        "Calories": [round(v) for v in daily_calories.values()],
    })
    day_order = list(df["Day"])
    bars = (
        alt.Chart(df)
        .mark_bar(color=BAR_COLOR, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Day:N", title=None, sort=day_order,
                    scale=alt.Scale(paddingInner=0.45), axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Calories:Q", title="kcal", axis=alt.Axis(format="d")),
            tooltip=[alt.Tooltip("Day:N"), alt.Tooltip("Calories:Q", title="Calories (kcal)", format="d")],
        )
    )
    if target is None:
        return bars.properties(height=320)

    target_df = pd.DataFrame({"Target": [target]})
    rule = alt.Chart(target_df).mark_rule(color=TARGET_COLOR, strokeDash=[6, 4], strokeWidth=2).encode(
        y="Target:Q", tooltip=[alt.Tooltip("Target:Q", format="d", title="Daily target (kcal)")]
    )
    label = alt.Chart(target_df).mark_text(align="left", dx=4, dy=-8, color=TARGET_COLOR).encode(
        y="Target:Q", x=alt.value(0), text=alt.value(f"Target {_thousands(target)} kcal")
    )
    return (bars + rule + label).properties(height=320)
