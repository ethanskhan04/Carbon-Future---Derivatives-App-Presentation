"""Small, deterministic EUA futures and abatement calculations (no Streamlit).

Conventions
-----------
Prices and marginal costs: EUR per EUA (one EUA = one tCO2e).
Emissions/abatement: tCO2e; 1 ICE EUA futures contract = 1,000 EUAs.
Rates (r, carry benefit): annual continuously compounded DECIMALS.
Time to futures expiry: years; P&L and costs: EUR.
A positive contracts count is LONG futures (appropriate for a future buyer).
All prices are input scenarios, NOT observed live market quotes.
"""
from __future__ import annotations

from math import ceil, exp, floor, isfinite

CONTRACT_SIZE = 1_000


def _finite(name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be a finite number")


def futures_price(spot: float, risk_free_rate: float, carry_benefit: float, years: float) -> float:
    """EUA theoretical futures EUR/EUA = S*exp((r-y)*T).

    spot: EUR/EUA >0; risk_free_rate and carry_benefit: annual decimals;
    years: nonnegative time to delivery in years. Carry benefit is a model
    adjustment and is NOT an observed market convenience yield.
    """
    for name, value in (("spot", spot), ("risk-free rate", risk_free_rate),
                        ("carry benefit", carry_benefit), ("years", years)):
        _finite(name, value)
    if spot <= 0 or years < 0:
        raise ValueError("spot must be positive and years nonnegative")
    return spot * exp((risk_free_rate - carry_benefit) * years)


def contracts_to_buy(remaining_tonnes: float, hedge_fraction: float,
                     contract_size: int = CONTRACT_SIZE, rounding: str = "floor") -> int:
    """Long whole futures lots against a future EUA purchase.

    remaining_tonnes: tCO2e >= 0; hedge_fraction: [0,1]; contract_size:
    EUAs/lot >0; rounding in {'floor','nearest','ceil'}.
    """
    for name, value in (("remaining_tonnes", remaining_tonnes), ("hedge_fraction", hedge_fraction),
                        ("contract_size", contract_size)):
        _finite(name, value)
    if remaining_tonnes < 0 or not 0 <= hedge_fraction <= 1 or contract_size <= 0:
        raise ValueError("nonnegative exposure, hedge fraction in [0,1], positive lot size required")
    if rounding not in ("floor", "nearest", "ceil"):
        raise ValueError("rounding must be floor, nearest, or ceil")
    raw = remaining_tonnes * hedge_fraction / contract_size
    # Epsilon only protects against floating-point underflow at an exact lot.
    if rounding == "floor":
        return floor(raw + 1e-10)
    if rounding == "ceil":
        return ceil(raw - 1e-10)
    return floor(raw + 0.5 + 1e-10)


def hedge_cash_flows(remaining_tonnes: float, expiry_spot: float, entry_futures: float,
                     contracts: int, expiry_futures: float | None = None,
                     contract_size: int = CONTRACT_SIZE) -> dict[str, float]:
    """Cash-equivalent hedge economics (EUR), assuming a LONG futures position.

    Gross EUA cost = remaining_tonnes * expiry_spot. Futures P&L = lots *
    contract_size * (expiry_futures - entry_futures). Net cost = gross - P&L.
    If expiry_futures is omitted, it equals expiry_spot (zero terminal basis).
    This is an economic P&L illustration, not a physical-delivery cash ledger;
    excludes fees, financing of margin, margin calls and taxes.
    """
    if expiry_futures is None:
        expiry_futures = expiry_spot
    for name, value in (("remaining_tonnes", remaining_tonnes), ("expiry_spot", expiry_spot),
                        ("entry_futures", entry_futures), ("expiry_futures", expiry_futures),
                        ("contracts", contracts), ("contract_size", contract_size)):
        _finite(name, value)
    if remaining_tonnes < 0 or min(expiry_spot, entry_futures, expiry_futures) < 0:
        raise ValueError("exposure and prices cannot be negative")
    if contract_size <= 0 or int(contracts) != contracts or contracts < 0:
        raise ValueError("contracts must be a nonnegative whole number; lot size positive")
    hedge_tonnes = contracts * contract_size
    gross = remaining_tonnes * expiry_spot
    pnl = hedge_tonnes * (expiry_futures - entry_futures)
    return {
        "unhedged_eur": gross,
        "futures_pnl_eur": pnl,
        "hedged_eur": gross - pnl,
        "hedged_tonnes": hedge_tonnes,
        "unhedged_tonnes": remaining_tonnes - hedge_tonnes,
        "effective_eur_per_tonne": (gross - pnl) / remaining_tonnes if remaining_tonnes else 0.0,
    }


def marginal_abatement_cost(abatement_tonnes: float, capacity_tonnes: float,
                            mac_start: float, mac_end: float) -> float:
    """Linear MAC at abatement x, EUR/tCO2e. x and capacity in tCO2e.

    mac_start >=0, mac_end >= mac_start; x in [0,capacity]. For capacity=0,
    only x=0 is possible and the notional marginal starting cost is returned.
    """
    _validate_mac(capacity_tonnes, mac_start, mac_end)
    _finite("abatement_tonnes", abatement_tonnes)
    if abatement_tonnes < 0 or abatement_tonnes > capacity_tonnes:
        raise ValueError("abatement must lie within capacity")
    if capacity_tonnes == 0:
        return mac_start
    return mac_start + (mac_end - mac_start) * abatement_tonnes / capacity_tonnes


def total_abatement_cost(abatement_tonnes: float, capacity_tonnes: float,
                         mac_start: float, mac_end: float) -> float:
    """Area under the linear MAC curve over [0,x], EUR.

    x and capacity in tCO2e; MAC intercept/end in EUR/tCO2e.
    """
    _validate_mac(capacity_tonnes, mac_start, mac_end)
    _finite("abatement_tonnes", abatement_tonnes)
    if abatement_tonnes < 0 or abatement_tonnes > capacity_tonnes:
        raise ValueError("abatement must lie within capacity")
    if capacity_tonnes == 0:
        return 0.0
    return mac_start * abatement_tonnes + (mac_end - mac_start) * abatement_tonnes**2 / (2 * capacity_tonnes)


def optimal_abatement(allowance_price: float, baseline_tonnes: float,
                      capacity_tonnes: float, mac_start: float, mac_end: float) -> float:
    """Cost-minimizing reduction tCO2e where marginal abatement cost = EUA price.

    allowance_price in EUR/tCO2e; capacity cannot exceed baseline emissions.
    No fixed costs and no discrete technology choices are assumed.
    """
    _validate_mac(capacity_tonnes, mac_start, mac_end)
    for name, value in (("allowance_price", allowance_price), ("baseline_tonnes", baseline_tonnes)):
        _finite(name, value)
    if allowance_price < 0 or baseline_tonnes < 0 or capacity_tonnes > baseline_tonnes:
        raise ValueError("invalid allowance price, baseline or capacity")
    if capacity_tonnes == 0 or allowance_price < mac_start:
        return 0.0
    if mac_end == mac_start:
        return capacity_tonnes if allowance_price >= mac_start else 0.0
    return max(0.0, min(capacity_tonnes,
                        capacity_tonnes * (allowance_price - mac_start) / (mac_end - mac_start)))


def abatement_case(baseline_tonnes: float, abatement_tonnes: float,
                   allowance_price: float, capacity_tonnes: float,
                   mac_start: float, mac_end: float) -> dict[str, float]:
    """Total compliance expense (EUR) = reduction cost + remaining EUAs * spot.

    Tonnes are tCO2e; prices and MAC are EUR/tCO2e. A futures position's P&L
    is deliberately separate from the physical reduction decision.
    """
    for name, value in (("baseline_tonnes", baseline_tonnes), ("allowance_price", allowance_price)):
        _finite(name, value)
    if baseline_tonnes < 0 or allowance_price < 0 or abatement_tonnes > baseline_tonnes:
        raise ValueError("baseline, allowance price and abatement must be valid")
    reduction_cost = total_abatement_cost(abatement_tonnes, capacity_tonnes, mac_start, mac_end)
    remaining = baseline_tonnes - abatement_tonnes
    eua_bill = remaining * allowance_price
    return {
        "abatement_tonnes": abatement_tonnes,
        "remaining_tonnes": remaining,
        "abatement_cost_eur": reduction_cost,
        "allowance_cost_eur": eua_bill,
        "total_cost_eur": reduction_cost + eua_bill,
    }


def _validate_mac(capacity_tonnes: float, mac_start: float, mac_end: float) -> None:
    for name, value in (("capacity_tonnes", capacity_tonnes), ("mac_start", mac_start),
                        ("mac_end", mac_end)):
        _finite(name, value)
    if capacity_tonnes < 0 or mac_start < 0 or mac_end < mac_start:
        raise ValueError("capacity and starting MAC cannot be negative; end MAC must be >= start")
