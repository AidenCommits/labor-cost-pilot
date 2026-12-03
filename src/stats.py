"""
stats.py - the few exact tests this project needs, written out so they need no extra
libraries and so it's clear what each one does.
"""
from math import comb, sqrt


def fisher_exact(a, b, c, d):
    """Two-sided Fisher exact test for a 2x2 table:

                     breakage   no breakage
        with factor      a           b
        without          c           d

    Returns the chance of a split at least this lopsided if breakage were
    spread at random across job-days."""
    n, r1, c1 = a + b + c + d, a + b, a + c
    if n == 0:
        return 1.0
    p = lambda x: comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
    p0 = p(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-9)))


def binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p)."""
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(0, k + 1))


def rate_drop_pvalue(x_after, exposure_after, x_before, exposure_before):
    """One-sided exact test that an event rate fell (Poisson rates, compared by
    conditioning on the total count). Exposure is job-days."""
    n = x_after + x_before
    if n == 0:
        return 1.0
    share = exposure_after / (exposure_after + exposure_before)
    return binom_cdf(x_after, n, share)


def wilson(k, n, z=1.96):
    """95% Wilson interval for a proportion k/n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))
