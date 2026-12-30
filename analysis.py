"""Reproducible data quality audit of entirely synthetic support tickets."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
DATA.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

def generate():
    rng = np.random.default_rng(42)
    categories = rng.choice(["Billing", "Technical", "Account", "General"], 120)
    means = {"Billing": 6, "Technical": 14, "Account": 4, "General": 8}
    rows = pd.DataFrame({
        "ticket_id": [f"T{i:04d}" for i in range(1, 121)],
        "opened_date": pd.Timestamp("2026-10-01") + pd.to_timedelta(rng.integers(0, 30, 120), unit="D"),
        "category": categories,
        "priority": rng.choice(["High", "Medium", "Low"], 120),
        "resolution_hours": [round(max(0.5, rng.normal(means[c], 2)), 1) for c in categories],
    })
    rows.loc[4, "category"] = " technical "
    rows.loc[9, "priority"] = "HIGH "
    rows.loc[15, "resolution_hours"] = np.nan
    rows.loc[26, "resolution_hours"] = -3.5
    rows.loc[37, "category"] = "Unclassified"
    rows.loc[48, "priority"] = None
    rows.loc[62, "opened_date"] = pd.NaT
    # Exact duplicates are added deliberately so the cleaning rule is testable.
    rows = pd.concat([rows, rows.iloc[[2, 19, 45]]], ignore_index=True)
    rows.to_csv(DATA/"raw_tickets.csv", index=False)

def clean():
    raw = pd.read_csv(DATA/"raw_tickets.csv")
    dedup = raw.drop_duplicates().copy()
    dedup["category"] = dedup["category"].str.strip().str.title()
    dedup["priority"] = dedup["priority"].str.strip().str.title()
    dedup["opened_date"] = pd.to_datetime(dedup["opened_date"], errors="coerce")
    dedup["resolution_hours"] = pd.to_numeric(dedup["resolution_hours"], errors="coerce")
    checks = {
        "Missing ticket ID": dedup["ticket_id"].isna(),
        "Conflicting ticket ID": dedup["ticket_id"].duplicated(keep=False),
        "Missing or invalid date": dedup["opened_date"].isna(),
        "Unknown category": ~dedup["category"].isin(["Billing","Technical","Account","General"]),
        "Missing or invalid priority": ~dedup["priority"].isin(["High","Medium","Low"]),
        "Missing or negative resolution time": dedup["resolution_hours"].isna() | (dedup["resolution_hours"] < 0),
    }
    flags = pd.DataFrame(checks)
    bad = flags.any(axis=1)
    quarantine = dedup.loc[bad].copy()
    quarantine["reason"] = flags.loc[bad].apply(
        lambda x: "; ".join(x.index[x]), axis=1
    )
    accepted = dedup.loc[~bad].copy()
    assert len(raw) == (len(raw)-len(dedup)) + len(quarantine) + len(accepted)
    assert accepted["ticket_id"].is_unique
    assert accepted["resolution_hours"].ge(0).all()
    assert not accepted.isna().any().any()
    accepted.to_csv(OUT/"clean_tickets.csv", index=False)
    quarantine.to_csv(OUT/"quarantined_tickets.csv", index=False)
    audit = pd.DataFrame([
        {"stage":"Raw rows","count":len(raw)},
        {"stage":"Exact duplicate rows removed","count":len(raw)-len(dedup)},
        {"stage":"Unique records quarantined","count":len(quarantine)},
        {"stage":"Valid records retained","count":len(accepted)},
    ])
    audit.to_csv(OUT/"quality_audit.csv", index=False)
    summary = accepted.groupby("category", as_index=False).agg(
        valid_tickets=("ticket_id","count"),
        mean_hours=("resolution_hours","mean"),
        median_hours=("resolution_hours","median"),
    ).sort_values("median_hours", ascending=False)
    summary.to_csv(OUT/"category_summary.csv", index=False, float_format="%.2f")
    # Descriptive sample medians; no population inference is claimed.
    fig, ax = plt.subplots(figsize=(8.2,4.3), dpi=200)
    fig.patch.set_facecolor("white")
    labels = [f"{c} (n={n})" for c,n in zip(summary.category, summary.valid_tickets)]
    ax.barh(labels, summary.median_hours, color="#1F6F5F", height=.55)
    ax.invert_yaxis()
    ax.set_xlim(0, max(summary.median_hours)*1.22)
    ax.set_xlabel("Median resolution time (hours)", fontsize=11)
    ax.set_title("Resolution time by ticket category", loc="left", fontsize=14, fontweight="semibold", pad=14)
    for i,v in enumerate(summary.median_hours):
        ax.text(v+.25, i, f"{v:.1f}", va="center", fontsize=10, color="#171717")
    ax.spines[["top","right","left"]].set_visible(False)
    ax.spines["bottom"].set_color("#ACB1AE")
    ax.grid(axis="x", color="#E4E7E5", linewidth=.7)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=10, colors="#171717")
    fig.text(.02,.02,"Synthetic demonstration data; valid records only. Descriptive medians, not a real business result.",fontsize=9,color="#5E6462")
    fig.subplots_adjust(left=.23,right=.96,top=.85,bottom=.21)
    fig.savefig(OUT/"resolution_by_category.png", dpi=200)
    fig.savefig(OUT/"resolution_by_category.svg")
    plt.close(fig)
    stats = {"raw":len(raw),"duplicates":len(raw)-len(dedup),"quarantined":len(quarantine),"valid":len(accepted),"categories":summary.round(2).to_dict("records")}
    (OUT/"summary.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print(json.dumps(stats,indent=2))
    return stats

if __name__ == "__main__":
    generate()
    clean()
