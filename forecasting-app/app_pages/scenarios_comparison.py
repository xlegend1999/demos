"""Scenarios Comparison: every product line's scenarios at once, in a 2x2 grid.

Based on scenarios.py, which shows one product line at a time. Both pages read
the same saved scenarios, so one saved or deleted there changes here too.
"""

import pandas as pd
from utils import charts, model, ui

import streamlit as st

PANEL_HEIGHT = 190
VIEWS = {
    "Season profit": "Box: the middle half of simulated seasons. Whiskers: the middle 90%.",
    "Weekly units": "Median units sold per week.",
    "Numbers": "Median outcomes of the simulated seasons.",
}

levers = ui.current_levers()


def compared_scenarios(product: str) -> list[tuple[str, model.Levers]]:
    """Saved scenarios, plus the sidebar levers if they differ from all of them."""
    scenarios = list(ui.saved_scenarios(product))
    if product == levers.product and levers not in [saved for _, saved in scenarios]:
        scenarios.append(("Current", levers))
    return scenarios


compared = {product: compared_scenarios(product) for product in model.PRODUCTS}

# A scenario name keeps one color in all four panels, whatever its position.
palette = charts.theme("chartCategoricalColors")
names = list(dict.fromkeys(name for rows in compared.values() for name, _ in rows))
colors = {name: palette[i % len(palette)] for i, name in enumerate(names)}


def profit_chart(product: str) -> None:
    scenarios = [
        (name, model.simulate(saved).outcomes["profit"].to_numpy())
        for name, saved in compared[product]
    ]
    options = charts.scenario_boxplot(scenarios)
    series = options["series"][0]
    series["data"] = [
        {"value": box, "itemStyle": {"borderColor": colors[name]}}
        for box, (name, _) in zip(series["data"], scenarios, strict=True)
    ]
    st.echarts_chart(
        options,
        height=PANEL_HEIGHT,
        key=f"compare_profit_{product}",
        alt=f"Spread of simulated season profit for each {product.lower()} scenario",
    )


def units_chart(product: str) -> None:
    weekly = pd.DataFrame(
        {
            name: model.simulate(saved).weekly["sales_p50"].to_numpy()
            for name, saved in compared[product]
        },
        index=pd.Index(model.forecast_weeks(), name="week"),
    ).round()
    options = charts.scenario_lines(weekly)
    for series in options["series"]:
        series["color"] = colors[series["name"]]
    st.echarts_chart(
        options,
        height=PANEL_HEIGHT,
        key=f"compare_units_{product}",
        alt=f"Median weekly units sold for each {product.lower()} scenario",
    )


def numbers_table(product: str, plan_profit: float) -> None:
    rows = []
    for name, saved in compared[product]:
        summary = model.simulate(saved).summary
        rows.append(
            {
                "Scenario": name,
                "Units": round(summary.units),
                "Revenue": summary.revenue / 1e6,
                "Profit": summary.profit / 1e6,
                "vs. plan": ui.pct_change(summary.profit, plan_profit),
                "Stockout risk": summary.stockout_risk * 100,
            }
        )
    st.dataframe(
        pd.DataFrame(rows),
        column_config={
            "Units": st.column_config.NumberColumn(format="localized"),
            "Revenue": st.column_config.NumberColumn(format="$%.2fM"),
            "Profit": st.column_config.NumberColumn(format="$%.2fM"),
            "vs. plan": st.column_config.NumberColumn(
                format="%+.1f%%", help="Median profit compared with the plan"
            ),
            "Stockout risk": st.column_config.NumberColumn(format="%.0f%%"),
        },
        hide_index=True,
        height=PANEL_HEIGHT,
        key=f"compare_numbers_{product}",
    )


def panel(product: str, view: str) -> None:
    with st.container(border=True, height="stretch", gap="small"):
        if not compared[product]:
            ui.card_header(product, "No saved scenarios")
            return
        plan = model.Levers(product=product, marketing=model.PRODUCTS[product].marketing)
        plan_profit = model.simulate(plan).summary.profit
        best_name, best = max(
            compared[product], key=lambda item: model.simulate(item[1]).summary.profit
        )
        profit = model.simulate(best).summary.profit
        ui.card_header(
            product,
            f"Most profit: **{best_name}**, {ui.money(profit)} "
            f"({ui.signed_pct(ui.pct_change(profit, plan_profit))} vs. plan)".replace(
                "$", r"\$"
            ),
        )
        if view == "Season profit":
            profit_chart(product)
        elif view == "Weekly units":
            units_chart(product)
        else:
            numbers_table(product, plan_profit)


with st.container(horizontal=True, vertical_alignment="center"):
    view = st.segmented_control(
        "Show",
        list(VIEWS),
        default="Season profit",
        required=True,
        key="compare_view",
        label_visibility="collapsed",
    )
    note = "" if view == "Numbers" else " Each product has its own scale."
    st.caption(VIEWS[view] + note)

products = list(model.PRODUCTS)
for start in range(0, len(products), 2):
    for column, product in zip(st.columns(2), products[start : start + 2]):
        with column:
            panel(product, view)

st.caption(
    f"The sidebar levers and **Save scenario** apply to **{levers.product}**, the product "
    "selected at the top. Delete or load saved scenarios on the Scenarios page."
)
