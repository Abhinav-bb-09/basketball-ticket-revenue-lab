"""Build a self-contained browser report and a Tableau handoff from the same tables."""

import csv
import json
import math
from pathlib import Path

import pandas as pd

from src.ledger import KEY


def geometry(out):
    arena = []
    for i in range(24):
        # Parametric superellipse. 12 aligned sectors per bowl, clockwise from top left.
        def point(a, w, h):
            def comp(t):
                return math.copysign(abs(t) ** 0.62, t)

            return [
                round(300 + w * comp(math.cos(a)), 2),
                round(200 + h * comp(math.sin(a)), 2),
            ]

        j = i % 12
        start = (j - 1.5) * math.pi / 6 - math.pi / 2
        end = start + math.pi / 6
        angles = [start + 0.009 + (end - start - 0.018) * v / 20 for v in range(21)]
        inside, outside = (
            ((136, 83), (203, 126)) if i < 12 else ((213, 136), (291, 192))
        )
        pts = [point(a, *outside) for a in angles] + [
            point(a, *inside) for a in angles[::-1]
        ]
        label = point(
            (start + end) / 2, *[(x + y) / 2 for x, y in zip(inside, outside)]
        )
        arena.append(
            {"section": (101 if i < 12 else 201) + j, "xy": label, "points": pts}
        )
    with (out / "arena.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["section", "vertex", "x", "y", "label_x", "label_y"])
        for a in arena:
            for n, p in enumerate(a["points"]):
                w.writerow([a["section"], n, *p, *a["xy"]])
    return arena


def export(out):
    facts = json.loads((out / "audit.json").read_text())
    d = pd.read_csv(out / "decisions.csv")
    curves = pd.read_csv(out / "curves.csv")
    sc = pd.read_csv(out / "scenarios.csv")
    games = pd.read_csv(out / "games.csv")
    areas = geometry(out)
    # One row per case. Never attach the three-action fan-out to sales or geometry.
    clean = d.drop(columns=["final_paid", "curve", "forest"])
    handoff = clean.merge(
        sc.loc[
            sc.chosen, KEY + ["action", "base", "low", "high", "extra_needed", "reason"]
        ],
        on=KEY,
        validate="1:1",
    )
    handoff.to_csv(out / "section_replay.csv", index=False)
    game_curve = (
        curves.groupby(["game_id", "days_left"])
        .paid.sum()
        .unstack()
        .sort_index(axis=1, ascending=False)
    )
    game_curve.columns = game_curve.columns.astype(str)
    games = games.join(game_curve, on="game_id")
    records = []
    for gid, t in clean.groupby("game_id"):
        p = games.loc[games.game_id == gid].iloc[0]
        hist = games[
            (games.game_id <= 54)
            & (games.tier == p.tier)
            & (games.weekend == p.weekend)
        ]
        if len(hist) < 3:
            hist = games[(games.game_id <= 54) & (games.tier == p.tier)]
        for day in game_curve.columns:
            records.append(
                [gid, int(day), p[day], round(hist[day].mean(), 3), len(hist)]
            )
    pace = pd.DataFrame(
        records, columns=["game_id", "days_left", "paid", "peer_mean", "peers"]
    )
    pace.to_csv(out / "pace.csv", index=False)
    cols = [
        "game_id",
        "date",
        "opponent",
        "section",
        "deck",
        "capacity",
        "price",
        "floor_price",
        "paid",
        "comps",
        "remaining",
        "net_sales",
        "pace",
        "gross",
    ]
    data = {
        "cols": cols,
        "rows": clean[cols].values.tolist(),
        "pace": pace.values.tolist(),
        "arena": areas,
    }
    text = (
        Path("dashboard/template.html")
        .read_text()
        .replace("/*DATA*/", json.dumps(data, separators=(",", ":")))
    )
    for label, model in [("@@MAE@@", "forest"), ("@@BASE@@", "curve")]:
        text = text.replace(label, format(facts["forecasts"]["test"][model], ".2f"))
    (out / "Ticketing_Lab.html").write_text(text)
    rid = "S271226-v1"
    metrics = []

    def metric(
        name, meaning, formula, unit, sample, day, kind, src, query, value, display
    ):
        metrics.append(
            [
                name,
                meaning,
                formula,
                unit,
                sample,
                day,
                kind,
                src,
                query,
                value,
                rid,
                "checked",
                display,
            ]
        )

    for name, formula in [
        ("tickets", "COUNT of issues"),
        ("attendees", "distinct valid scanned tickets"),
        ("refunds", "COUNT with refund_d"),
        ("dup_scans", "scans minus attendees"),
        ("net", "sum unrefunded price"),
        ("final_paid", "count unrefunded positive-price tickets"),
    ]:
        metric(
            name,
            name.replace("_", " "),
            formula,
            "USD" if name == "net" else "count",
            "82 games",
            "final",
            "synthetic",
            "ledger",
            "sql/snapshots.sql",
            facts[name],
            "audit",
        )
    metric(
        "entry_rate",
        "Distinct scans per valid issue",
        "attendees/(tickets-refunds)",
        "ratio",
        "82 games",
        "final",
        "synthetic",
        "ledger",
        "sql/snapshots.sql",
        facts["attendees"] / (facts["tickets"] - facts["refunds"]),
        "audit",
    )
    for label, ddl in [("curve", "Historical baseline"), ("forest", "Random forest")]:
        metric(
            "MAE_" + label,
            ddl,
            "sum(abs(final_paid-paid-0.975*predicted_orders))/672",
            "seats per section",
            "games 55–82",
            "D-7 vs final",
            "backtest",
            "decisions.csv",
            "src/forecast.py",
            facts["forecasts"]["test"][label],
            "method",
        )
    for gid, a in handoff.groupby("game_id"):
        sums = a.select_dtypes("number").sum()
        for key, formula, u, val in [
            ("paid", "sum(paid)", "seats", sums.paid),
            ("open", "sum(remaining)", "seats", sums.remaining),
            (
                "sell_through",
                "paid/(capacity-comps)",
                "ratio",
                sums.paid / (sums.capacity - sums.comps),
            ),
            ("booked", "sum(net_sales)", "USD", sums.net_sales),
            ("realized_price", "net_sales/paid", "USD", sums.net_sales / sums.paid),
            (
                "revenue_per_sellable",
                "net_sales/(capacity-comps)",
                "USD",
                sums.net_sales / (sums.capacity - sums.comps),
            ),
            ("pace", "net change D-14 to D-7", "seats", sums.pace),
            ("forecast", "sum(paid+gross*0.975)", "seats", sums.expected_paid),
            ("opportunity", "sum(selected base minus hold)", "USD", sums.base),
        ]:
            metric(
                key,
                key.replace("_", " "),
                formula,
                u,
                f"game {gid}",
                "D-7",
                "scenario"
                if key == "opportunity"
                else ("forecast" if key == "forecast" else "synthetic"),
                "section_replay.csv",
                "sql/verify.sql" if key == "opportunity" else "src/export.py",
                round(val, 6),
                "overview",
            )
    for r in sc.query(
        "game_id==74 and section==211 or game_id==55 and section==102"
    ).itertuples():
        for col in ["orders", "extra_needed", "net", "low", "base", "high"]:
            metric(
                col,
                r.action + " " + col,
                {
                    "orders": "capped rounded future orders",
                    "extra_needed": "ceiling of dilution and spend divided by net price",
                    "net": "gross orders * offer * .975 - spend",
                }.get(col, "future net minus hold"),
                "orders" if col in ["orders", "extra_needed"] else "USD",
                f"game {r.game_id} section {r.section}",
                "D-7",
                "scenario",
                "scenarios.csv",
                "sql/verify.sql",
                getattr(r, col),
                "pricing",
            )
    with open("METRICS.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "metric_id",
                "definition",
                "formula",
                "unit",
                "filters",
                "cutoff",
                "data_status",
                "source",
                "sql_path",
                "value",
                "run_id",
                "validation",
                "dashboard",
            ]
        )
        w.writerows(metrics)
