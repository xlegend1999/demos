"""Checks for the added Scenarios Comparison page."""

from pathlib import Path

import pytest

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "streamlit_app.py")
PRODUCTS = ["Jackets", "Boots", "Tents", "Daypacks"]


@pytest.fixture
def at() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30).run()
    return at.switch_page("app_pages/scenarios_comparison.py").run()


def test_all_views_show_four_products(at: AppTest) -> None:
    for view in ["Season profit", "Weekly units", "Numbers"]:
        at.segmented_control(key="compare_view").set_value(view).run()
        assert not at.exception
        text = [m.value for m in at.markdown]
        assert all(f"**{product}**" in text for product in PRODUCTS)
    assert [len(table.value) for table in at.dataframe] == [3, 3, 3, 3]


def test_changed_levers_appear_only_for_the_selected_product(at: AppTest) -> None:
    at.segmented_control(key="compare_view").set_value("Numbers").run()
    at.slider(key="price").set_value(10).run()
    assert not at.exception
    assert [len(table.value) for table in at.dataframe] == [4, 3, 3, 3]
    assert at.dataframe[0].value["Scenario"].iloc[-1] == "Current"


def test_product_with_no_scenarios(at: AppTest) -> None:
    at.session_state["scenarios"]["Tents"] = []
    at.run()
    assert not at.exception
