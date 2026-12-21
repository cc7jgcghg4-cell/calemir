"""Altair chart builders. They take plain numbers and return a chart object."""

from __future__ import annotations

from datetime import date

import altair as alt
import pandas as pd

from calorie_counter.models import Nutrients

TR_MONTHS = ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara")


def _day_label(d: date) -> str:
    return f"{d.day} {TR_MONTHS[d.month - 1]}"


def _thousands(value: float) -> str:
    """Turkish style thousands separator: 1982 -> '1.982'."""
    return f"{value:,.0f}".replace(",", ".")


# First three slots of a colour-blind-safe categorical palette (validated as a
# set of three). Each macro always keeps the same colour.
MACRO_COLORS = {"Protein": "#257de0", "Karbonhidrat": "#f47230", "Yağ": "#00b894"}
BAR_COLOR = "#257de0"
TARGET_COLOR = "#888888"


def macro_donut(totals: Nutrients, shares: dict[str, float]) -> alt.Chart:
    df = pd.DataFrame({
        "Makro": list(MACRO_COLORS),
        "Gram": [totals.protein, totals.carbs, totals.fat],
        "Oran": [shares["protein"], shares["carbs"], shares["fat"]],
    })
    return (
        alt.Chart(df)
        .mark_arc(innerRadius=60, outerRadius=100, padAngle=0.02, cornerRadius=4)
        .encode(
            theta=alt.Theta("Oran:Q", stack=True),
            color=alt.Color(
                "Makro:N",
                scale=alt.Scale(domain=list(MACRO_COLORS), range=list(MACRO_COLORS.values())),
                sort=list(MACRO_COLORS),
                legend=alt.Legend(title=None, orient="bottom"),
            ),
            order=alt.Order("Makro:N", sort="descending"),
            tooltip=[
                alt.Tooltip("Makro:N"),
                alt.Tooltip("Gram:Q", format=".1f", title="Miktar (g)"),
                alt.Tooltip("Oran:Q", format=".0f", title="Kalori payı (%)"),
            ],
        )
        .properties(height=260)
    )


def calorie_history(daily_calories: dict[date, float], target: float | None) -> alt.Chart:
    df = pd.DataFrame({
        "Gün": [_day_label(d) for d in daily_calories],
        "Kalori": [round(v) for v in daily_calories.values()],
    })
    day_order = list(df["Gün"])
    bars = (
        alt.Chart(df)
        .mark_bar(color=BAR_COLOR, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Gün:N", title=None, sort=day_order,
                    scale=alt.Scale(paddingInner=0.45), axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Kalori:Q", title="kcal", axis=alt.Axis(format="d")),
            tooltip=[alt.Tooltip("Gün:N"), alt.Tooltip("Kalori:Q", title="Kalori (kcal)", format="d")],
        )
    )
    if target is None:
        return bars.properties(height=320)

    target_df = pd.DataFrame({"Hedef": [target]})
    rule = alt.Chart(target_df).mark_rule(color=TARGET_COLOR, strokeDash=[6, 4], strokeWidth=2).encode(
        y="Hedef:Q", tooltip=[alt.Tooltip("Hedef:Q", format="d", title="Günlük hedef (kcal)")]
    )
    label = alt.Chart(target_df).mark_text(align="left", dx=4, dy=-8, color=TARGET_COLOR).encode(
        y="Hedef:Q", x=alt.value(0), text=alt.value(f"Hedef {_thousands(target)} kcal")
    )
    return (bars + rule + label).properties(height=320)
