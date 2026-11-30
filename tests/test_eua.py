"""Independent identities, boundaries, and numerical cross-checks for EUA models.

Reference type: algebraic/accounting identities and separate numerical methods,
not unverifiable market quotes. All input data are hypothetical teaching cases.
"""
from math import exp

import pytest

from eua import (CONTRACT_SIZE, abatement_case, contracts_to_buy,
                 futures_price, hedge_cash_flows, marginal_abatement_cost,
                 optimal_abatement, total_abatement_cost)


def test_lot_size_matches_ice_contract_specification():
    # Independent source: ICE Endex EUA Futures specs https://www.ice.com/products/197/EUA-Futures/specs
    assert CONTRACT_SIZE == 1_000


def test_theoretical_forward_at_delivery_equals_spot():
    # No-arbitrage expiry identity: F_{T,T}=S_T.
    assert futures_price(84, 0.08, 0.02, 0) == 84


def test_forward_with_zero_net_carry_is_flat():
    # No-arbitrage flat curve: r=y => F=S for any T.
    assert futures_price(70, 0.05, 0.05, 3) == pytest.approx(70)


def test_forward_discounting_recovers_spot():
    # Independent rearrangement: S = F * e^(-(r-y)T).
    rate, benefit, years, spot = .06, .01, 1.5, 75.
    f = futures_price(spot, rate, benefit, years)
    assert f * exp(-(rate-benefit) * years) == pytest.approx(spot, abs=1e-10)


def test_forward_increases_with_funding_and_decreases_with_benefit():
    base = futures_price(75, .03, .005, 1)
    assert futures_price(75, .04, .005, 1) > base
    assert futures_price(75, .03, .015, 1) < base


def test_hedge_contracts_never_increase_past_floor_target():
    assert contracts_to_buy(64_500, .75, rounding="floor") == 48
    assert contracts_to_buy(64_500, .75, rounding="nearest") == 48
    assert contracts_to_buy(64_500, .75, rounding="ceil") == 49


def test_hedge_full_coverage_locks_economic_per_tonne_cost():
    # Accounting identity: Q*S - Q*(S-F0) = Q*F0 when Q=N*lot size.
    for terminal_spot in (25, 75, 190):
        flows = hedge_cash_flows(10_000, terminal_spot, 82, 10)
        assert flows["hedged_eur"] == pytest.approx(10_000 * 82, abs=1e-8)


def test_zero_hedge_equals_unhedged_purchase():
    cash = hedge_cash_flows(51_000, 111, 79, 0)
    assert cash["hedged_eur"] == cash["unhedged_eur"]
    assert cash["futures_pnl_eur"] == 0


def test_long_futures_gain_offsets_rising_allowance_price():
    # Identity: changing spot by dp changes hedged cost by dp*(Q-N*lot).
    before = hedge_cash_flows(30_000, 70, 75, 20)
    after = hedge_cash_flows(30_000, 80, 75, 20)
    assert after["hedged_eur"] - before["hedged_eur"] == pytest.approx(10 * (30_000 - 20_000))


def test_terminal_basis_changes_net_cost_by_hedged_volume_times_basis():
    # Independent accounting: delta(hedged cost) = -hedged_quantity * delta_basis.
    normal = hedge_cash_flows(10_000, 90, 70, 7, expiry_futures=90)
    basis = hedge_cash_flows(10_000, 90, 70, 7, expiry_futures=92)
    assert basis["hedged_eur"] - normal["hedged_eur"] == -7_000 * 2


def test_higher_abatement_decreases_remaining_allowances_exactly():
    case = abatement_case(12_000, 2_000, 80, 5_000, 30, 110)
    assert case["remaining_tonnes"] + case["abatement_tonnes"] == 12_000
    assert case["total_cost_eur"] == pytest.approx(case["abatement_cost_eur"] + case["allowance_cost_eur"])


def test_integrated_cost_equals_area_of_linear_mac_trapezoid():
    # Separate method: trapezoid area for a straight line, not the analytic x^2 formula.
    capacity, x, low, high = 100, 40, 20, 120
    left = marginal_abatement_cost(0, capacity, low, high)
    right = marginal_abatement_cost(x, capacity, low, high)
    trap_area = (left + right) / 2 * x
    assert total_abatement_cost(x, capacity, low, high) == pytest.approx(trap_area)


def test_optimal_abatement_matches_brute_force_grid_search():
    # Separate method: evaluate all 0.1 t increments and find minimum total cost.
    baseline, capacity, start, end, price = 150, 100, 20, 120, 65
    candidates = (j / 10 for j in range(1001))
    brute_x = min(candidates, key=lambda x: total_abatement_cost(x, capacity, start, end) + (baseline - x) * price)
    answer = optimal_abatement(price, baseline, capacity, start, end)
    assert answer == pytest.approx(brute_x, abs=.1)
    assert marginal_abatement_cost(answer, capacity, start, end) == pytest.approx(price)


def test_optimal_abate_zero_when_euas_cheap_and_capacity_when_expensive():
    assert optimal_abatement(10, 200, 100, 30, 90) == 0
    assert optimal_abatement(110, 200, 100, 30, 90) == 100
    assert optimal_abatement(70, 200, 0, 30, 90) == 0


def test_constant_mac_corner_solution():
    assert optimal_abatement(50, 100, 50, 60, 60) == 0
    assert optimal_abatement(60, 100, 50, 60, 60) == 50


@pytest.mark.parametrize("bad", [0, -5])
def test_invalid_nonpositive_spot_rejected(bad):
    with pytest.raises(ValueError):
        futures_price(bad, .03, 0, 1)


def test_out_of_range_abatement_rejected():
    with pytest.raises(ValueError):
        total_abatement_cost(100.1, 100, 30, 90)


def test_unrealistic_hedge_and_bad_inputs_rejected():
    with pytest.raises(ValueError):
        contracts_to_buy(5_000, 1.1)
    with pytest.raises(ValueError):
        hedge_cash_flows(5_000, 70, 80, -1)
    with pytest.raises(ValueError):
        optimal_abatement(90, 10_000, 12_000, 20, 100)
