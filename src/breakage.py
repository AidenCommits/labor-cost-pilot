"""breakage.py - which crew conditions go with breakage, one condition at a time."""
import pandas as pd

from data import NEW_DAYS, TIRED_HOURS
from stats import fisher_exact

FACTORS = {
    "move_back": "Move-back day",
    "thu_fri": "Thursday or Friday",
    "tired": f"Someone already at {TIRED_HOURS}+ hours that week",
    "has_temp": "Agency temp on the crew",
    "has_new_hire": f"A hire under {NEW_DAYS} days on the crew",
    "short_crew": "Fewer people than scheduled",
}


def strength(p):
    return "Very clear" if p < 0.001 else "Clear" if p < 0.01 else "Suggestive" if p < 0.05 else "Not enough data"


def factor_table(jd, factors=FACTORS):
    """For each condition: breakage days with it and without it, and a Fisher exact p."""
    rows = []
    for col, label in factors.items():
        y, n = jd[jd[col]], jd[~jd[col]]
        a, c = int(y["breakage"].sum()), int(n["breakage"].sum())
        p = fisher_exact(a, len(y) - a, c, len(n) - c)
        rows.append({"condition": label, "with": f"{a} of {len(y)} ({a / max(len(y), 1):.0%})",
                     "without": f"{c} of {len(n)} ({c / max(len(n), 1):.1%})",
                     "rate_with": a / max(len(y), 1), "rate_without": c / max(len(n), 1),
                     "p": p, "how_sure": strength(p)})
    return pd.DataFrame(rows).set_index("condition")


def late_week_move_backs(jd):
    """Move-backs only: Thursday-Friday vs Monday-Wednesday."""
    mb = jd[jd["move_back"]]
    late, early = mb[mb["thu_fri"]], mb[~mb["thu_fri"]]
    a, c = int(late["breakage"].sum()), int(early["breakage"].sum())
    return {"late": (a, len(late)), "early": (c, len(early)),
            "p": fisher_exact(a, len(late) - a, c, len(early) - c)}
