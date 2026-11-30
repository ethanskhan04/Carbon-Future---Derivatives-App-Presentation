"""Checks for the numbers the app shows on its default screen, plus two gaps a review found.

Reference type: another method. Every expected value below is plain arithmetic written out in
the comment above the test, so it can be redone on a calculator. No expected value is produced
by a function from eua.py.

Default screen (all hypothetical inputs): spot 75 EUR/t, funding rate 3% (continuous), carry
benefit 0, 12 months, emissions 80,000 t, maximum cut 40% (32,000 t), planned cut 20%
(16,000 t), hedge 75%, floor rounding, marginal cut cost 25 to 120 EUR/t, future spot
scenarios 50 / 90 / 130 EUR/t.

Tolerances: lot counts and whole-number products are exact. Euro totals use abs=1 because the
app shows whole euros and the comments round the futures price to four decimals. Tonnes use
abs=0.1 because the comments round to one decimal.
"""
from math import exp

import pytest

from eua import (abatement_case, contracts_to_buy, hedge_cash_flows,
                 optimal_abatement, total_abatement_cost)

# Entry futures price by plain arithmetic: 75 x e^0.03 = 75 x 1.0304545 = 77.2841 EUR/t
ENTRY = 75 * exp(0.03)


def test_default_hedge_is_48_lots():
    # Planned need = 80,000 x (1 - 20%) = 64,000 t; 64,000 x 75% / 1,000 = 48.00 lots
    assert contracts_to_buy(64_000, 0.75) == 48


def test_default_base_scenario_futures_gain_and_net_bill():
    # Unhedged bill = 64,000 x 90 = 5,760,000
    # Futures gain  = 48 x 1,000 x (90 - 77.2841) = 48,000 x 12.7159 = 610,363.7 (shown as 610,364)
    # Net EUA bill  = 5,760,000 - 610,364 = 5,149,636
    flows = hedge_cash_flows(64_000, 90, ENTRY, 48)
    assert flows["unhedged_eur"] == 5_760_000
    assert flows["futures_pnl_eur"] == pytest.approx(610_364, abs=1)
    assert flows["hedged_eur"] == pytest.approx(5_149_636, abs=1)


def test_default_lower_and_higher_scenarios():
    # Lower, 50 EUR/t:   bill 64,000 x 50 = 3,200,000; futures 48,000 x (50 - 77.2841) = -1,309,636;
    #                    net = 3,200,000 + 1,309,636 = 4,509,636
    # Higher, 130 EUR/t: bill 64,000 x 130 = 8,320,000; futures 48,000 x (130 - 77.2841) = 2,530,364;
    #                    net = 8,320,000 - 2,530,364 = 5,789,636
    low = hedge_cash_flows(64_000, 50, ENTRY, 48)
    high = hedge_cash_flows(64_000, 130, ENTRY, 48)
    assert low["futures_pnl_eur"] == pytest.approx(-1_309_636, abs=1)
    assert low["hedged_eur"] == pytest.approx(4_509_636, abs=1)
    assert high["futures_pnl_eur"] == pytest.approx(2_530_364, abs=1)
    assert high["hedged_eur"] == pytest.approx(5_789_636, abs=1)


def test_default_planned_cut_costs_780_000():
    # Cut 16,000 t of a 32,000 t capacity. Marginal cost starts at 25 and reaches
    # 25 + (120 - 25) x 16,000 / 32,000 = 72.50 at the last planned tonne.
    # Trapezoid area = (25 + 72.50) / 2 x 16,000 = 48.75 x 16,000 = 780,000
    assert total_abatement_cost(16_000, 32_000, 25, 120) == pytest.approx(780_000)


def test_default_headline_net_carbon_outlay():
    # Cutting programme 780,000 + net EUA bill 5,149,636 = 5,929,636 (the fourth headline card)
    flows = hedge_cash_flows(64_000, 90, ENTRY, 48)
    plan = abatement_case(80_000, 16_000, 90, 32_000, 25, 120)
    assert plan["abatement_cost_eur"] + flows["hedged_eur"] == pytest.approx(5_929_636, abs=1)


def test_default_cost_minimizing_cut_and_savings():
    # Cut until the marginal cost equals the 90 EUR/t allowance price:
    #   x = (90 - 25) / (120 - 25) x 32,000 = 65 / 95 x 32,000 = 21,894.7 t (shown as 21,895 t)
    # Cost of those cuts (trapezoid) = (25 + 90) / 2 x 21,894.7 = 57.5 x 21,894.7 = 1,258,947
    # Allowances still bought = (80,000 - 21,894.7) x 90 = 58,105.3 x 90 = 5,229,474
    # Total = 6,488,421; buying everything = 80,000 x 90 = 7,200,000; saving = 711,579
    cut = optimal_abatement(90, 80_000, 32_000, 25, 120)
    best = abatement_case(80_000, cut, 90, 32_000, 25, 120)
    buy_all = abatement_case(80_000, 0, 90, 32_000, 25, 120)
    assert cut == pytest.approx(21_894.7, abs=0.1)
    assert best["abatement_cost_eur"] == pytest.approx(1_258_947, abs=1)
    assert best["allowance_cost_eur"] == pytest.approx(5_229_474, abs=1)
    assert buy_all["total_cost_eur"] == 7_200_000
    assert buy_all["total_cost_eur"] - best["total_cost_eur"] == pytest.approx(711_579, abs=1)


def test_cut_at_futures_price_is_smaller_than_at_base_spot():
    # README limitation: priced at the 77.28 futures entry price instead of the 90 base spot,
    # the cut would be (77.2841 - 25) / 95 x 32,000 = 17,611.5 t, not 21,894.7 t
    assert optimal_abatement(ENTRY, 80_000, 32_000, 25, 120) == pytest.approx(17_611.5, abs=0.1)


def test_nearest_rounding_rounds_to_the_closest_lot():
    # Review finding: 48.375 lots rounds to 48 under both floor and nearest, so the earlier test
    # could not tell the two modes apart.
    # 800 x 75% / 1,000 = 0.60 -> 1; 64,600 x 75% / 1,000 = 48.45 -> 48;
    # 64,800 x 75% / 1,000 = 48.60 -> 49; an exact half, 1,000 x 50% / 1,000 = 0.50, rounds up -> 1
    assert contracts_to_buy(800, 0.75, rounding="nearest") == 1
    assert contracts_to_buy(64_600, 0.75, rounding="nearest") == 48
    assert contracts_to_buy(64_800, 0.75, rounding="nearest") == 49
    assert contracts_to_buy(1_000, 0.5, rounding="nearest") == 1


def test_allowance_bill_uses_tonnes_left_after_the_cut():
    # Review finding: the bill must be on remaining tonnes, not baseline tonnes.
    # (12,000 - 2,000) x 80 = 800,000, not 12,000 x 80 = 960,000
    case = abatement_case(12_000, 2_000, 80, 5_000, 30, 110)
    assert case["allowance_cost_eur"] == 800_000
