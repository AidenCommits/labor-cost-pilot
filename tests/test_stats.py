"""The exact tests, checked against textbook values."""
import pytest

from stats import binom_cdf, fisher_exact, rate_drop_pvalue, wilson


def test_fisher_lady_tasting_tea():
    # Fisher's classic example: 3 of 4 right each way -> two-sided p = 0.486
    assert fisher_exact(3, 1, 1, 3) == pytest.approx(0.4857, abs=1e-4)


def test_fisher_perfect_split():
    assert fisher_exact(4, 0, 0, 4) == pytest.approx(0.0286, abs=1e-4)


def test_fisher_no_difference_is_one():
    assert fisher_exact(2, 8, 2, 8) == pytest.approx(1.0)


def test_binom_cdf_matches_hand_value():
    assert binom_cdf(1, 3, 0.5) == pytest.approx(0.5)
    assert binom_cdf(3, 3, 0.2) == pytest.approx(1.0)


def test_rate_drop_pvalue_behaves():
    # Same rate before and after: no evidence of a drop
    assert rate_drop_pvalue(10, 100, 10, 100) > 0.5
    # Rate fell from 20 per 100 to 2 per 100: strong evidence
    assert rate_drop_pvalue(2, 100, 20, 100) < 0.001
    assert rate_drop_pvalue(0, 100, 0, 100) == 1.0


def test_wilson_interval_contains_estimate():
    lo, hi = wilson(9, 18)
    assert lo < 0.5 < hi
    assert 0 <= lo and hi <= 1
