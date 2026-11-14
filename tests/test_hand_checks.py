"""Hand-checked numbers: worked out on paper first, then checked against eua.py."""
import pytest

from eua import contracts_to_buy, futures_price


def test_futures_price_by_hand():
    # 75 x e^(0.03 x 1) = 75 x 1.03045 = 77.28 EUR per tonne
    assert futures_price(75, 0.03, 0, 1) == pytest.approx(77.28, abs=0.01)


def test_lots_by_hand():
    # 80,000 tonnes x 50% / 1,000 per lot = 40 lots
    assert contracts_to_buy(80_000, 0.5) == 40


def test_lots_round_down_by_hand():
    # 80,000 x 33.3% / 1,000 = 26.64 lots -> rounds down to 26
    assert contracts_to_buy(80_000, 0.333) == 26
