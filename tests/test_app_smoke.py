"""Runs the whole Streamlit app without a browser and checks what it displays.

Reference: the headline numbers are the hand calculations written out in
tests/test_displayed_numbers.py. This file shows that the page itself displays them, that the
app starts without an error, and that two misleading input combinations raise a warning.
It needs Streamlit (listed in requirements.txt) and does not open a browser.
"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run_app():
    app = AppTest.from_file(APP, default_timeout=30)
    app.run()
    return app


def metric(app, label):
    return next(m.value for m in app.metric if m.label == label)


def test_app_starts_and_shows_hand_checked_headline_numbers():
    app = run_app()
    assert not app.exception
    assert metric(app, "Model futures · €/t") == "€77.28"
    assert metric(app, "Hedge lots · long") == "48"
    assert metric(app, "Planned allowance need") == "64,000 t"
    assert metric(app, "Base net carbon outlay") == "€5,929,636"
    assert metric(app, "Cost-minimizing reduction") == "21,895 t"
    assert metric(app, "Savings vs. no abatement") == "€711,579"
    assert not app.warning


def test_app_warns_when_scenario_prices_are_out_of_order():
    # Lower scenario 200 EUR/t is above the higher scenario 130 EUR/t
    app = run_app()
    next(n for n in app.number_input if n.label.startswith("Lower future")).set_value(200.0)
    app.run()
    assert not app.exception
    assert any("Scenario order" in w.value for w in app.warning)


def test_app_warns_on_overhedge():
    # 1,000 t less a 20% cut = 800 t; 800 x 75% = 0.6 lots; 'nearest' buys 1 lot = 1,000 t > 800 t
    app = run_app()
    next(n for n in app.number_input if n.label.startswith("Emissions")).set_value(1_000)
    app.selectbox[0].set_value("nearest")
    app.run()
    assert not app.exception
    assert any("Overhedge" in w.value for w in app.warning)
