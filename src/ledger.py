"""Synthetic primary sales for a fictional arena. Only the schedule is observed."""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 271226
KEY = ["game_id", "section"]
DAYS = [42, 28, 21, 14, 10, 7, 0]


def make_inputs(db):
    rng = np.random.default_rng(SEED)
    schedule = pd.read_csv("data/schedule.csv", parse_dates=["date"])
    assert schedule.groupby("season").size().to_dict() == {2024: 41, 2025: 41}
    assert schedule.date.is_unique and schedule.date.is_monotonic_increasing
    schedule.insert(0, "game_id", np.arange(1, 83))
    schedule["weekend"] = (schedule.date.dt.weekday >= 4).astype(int)
    schedule["tier"] = np.select(
        [
            schedule.opponent.isin(["GSW", "BOS", "LAL", "NYK", "MIL"]),
            schedule.opponent.isin(["WAS", "CHA", "UTA", "BKN", "POR"]),
        ],
        [2, 0],
        1,
    )
    db.execute("CREATE TABLE games AS SELECT * FROM schedule")
    inventory, sales, entries, offset = [], [], [], 0
    for g in schedule.itertuples():
        pulse = rng.normal(0, 0.108) + 0.08 * (g.tier - 1) + 0.057 * g.weekend
        late_shock = rng.normal(0, 0.052)
        for j in range(24):
            upper = j >= 12
            sec = (201 if upper else 101) + j % 12
            center = j % 6 in [1, 4]
            cap = 780 if upper else 500
            price = round(
                (53 if upper else 124)
                * (1 + 0.26 * center + 0.09 * g.tier + 0.05 * g.weekend)
            )
            floor = round(price * (0.85 if upper else 0.92))
            inventory.append(
                (g.game_id, sec, "Upper" if upper else "Lower", cap, price, floor)
            )
            comps = int(rng.integers(5, 20))
            season = round(cap * (0.14 if upper else 0.29))
            room = cap - comps - season
            demand = np.clip(
                0.53 + pulse + 0.04 * center - 0.046 * upper + rng.normal(0, 0.045),
                0.09,
                0.99,
            )
            early = rng.binomial(room, demand)
            early_days = rng.integers(7, 64, early)
            # Early cancellations are settled at D-7 and seats released for the final window.
            cancel = (rng.random(early) < 0.023) & (early_days > 7)
            left = room - early + cancel.sum()
            conversion = np.clip(
                0.48
                + 1.76 * pulse
                + 0.105 * upper
                + 0.03 * center
                + late_shock
                + rng.normal(0, 0.045),
                0.03,
                1,
            )
            late = rng.binomial(left, conversion)
            late_days = rng.integers(1, 7, late)
            void = rng.random(late) < 0.025
            n = comps + season + early + late
            ids = np.arange(offset, offset + n)
            offset += n
            sold = np.r_[np.full(comps + season, 70), early_days, late_days]
            refunds = np.r_[
                np.full(comps + season, np.nan),
                np.where(cancel, 7, np.nan),
                np.where(void, 0, np.nan),
            ]
            prices = np.r_[
                np.zeros(comps, int),
                np.full(season, floor),
                np.full(early + late, price),
            ]
            channel = np.r_[
                np.zeros(comps, int),
                np.ones(season, int),
                rng.choice([2, 3], early + late, p=[0.84, 0.16]),
            ]
            sales.append(
                pd.DataFrame(
                    {
                        "ticket_id": ids,
                        "game_id": g.game_id,
                        "section": sec,
                        "channel": channel,
                        "sold_d": sold,
                        "refund_d": refunds,
                        "price": prices,
                    }
                )
            )
            entered = ids[
                np.isnan(refunds) & (rng.random(n) > np.where(prices == 0, 0.24, 0.081))
            ]
            entries.extend([entered, entered[rng.random(len(entered)) < 0.006]])
    inv = pd.DataFrame(
        inventory, columns=KEY + ["deck", "capacity", "price", "floor_price"]
    )
    ledger = pd.concat(sales, ignore_index=True)
    scans = pd.DataFrame({"ticket_id": np.concatenate(entries)})
    scans["scan_id"] = scans.index
    db.execute("CREATE TABLE inventory AS FROM inv")
    db.execute(
        "CREATE TABLE tickets AS SELECT * REPLACE (refund_d::INT AS refund_d) FROM ledger"
    )
    db.execute("CREATE TABLE scans AS FROM scans")
    db.execute(Path("sql/snapshots.sql").read_text())
    return ledger, scans, inv


def audit(db, ledger, scans, inv):
    assert ledger.ticket_id.is_unique and not inv.duplicated(KEY).any()
    valid = ledger[ledger.refund_d.isna()]
    assert scans.scan_id.is_unique and scans.ticket_id.isin(valid.ticket_id).all()
    assert (ledger.refund_d.dropna() < ledger.sold_d[ledger.refund_d.notna()]).all()
    assert set(zip(inv.game_id, inv.section)) == set(
        map(tuple, ledger[KEY].drop_duplicates().values)
    )
    assert (ledger.price >= 0).all()
    assert not db.execute("""SELECT COUNT(*) FROM tickets JOIN inventory USING(game_id,section)
                 WHERE tickets.price>0 AND tickets.price<floor_price""").fetchall()[0][
        0
    ]
    snap = db.sql("FROM snapshots").df().set_index(KEY + ["days_left"]).sort_index()
    assert snap.index.is_unique and len(snap) == len(inv) * len(DAYS)
    assert (snap.remaining >= 0).all()
    for day in DAYS:
        t = ledger[(ledger.sold_d >= day) & (ledger.refund_d.fillna(-1) < day)]
        g = t.groupby(KEY).price
        s = snap.xs(day, level=2)
        np.testing.assert_array_equal(g.sum(), s.net_sales)
        np.testing.assert_array_equal(t[t.price > 0].groupby(KEY).size(), s.paid)
        np.testing.assert_array_equal(
            g.size() + s.remaining, inv.set_index(KEY).capacity
        )
        np.testing.assert_array_equal(g.size(), s.paid + s.comps)
    checkins = valid[valid.ticket_id.isin(scans.ticket_id)].groupby(KEY).size()
    np.testing.assert_array_equal(
        checkins,
        db.sql("SELECT attendees FROM final_results ORDER BY game_id,section")
        .df()
        .attendees,
    )
    assert db.sql("SELECT count(*) FROM decision_input").fetchall()[0][0] == len(inv)
    return {
        "tickets": len(ledger),
        "refunds": int(ledger.refund_d.notna().sum()),
        "scans": len(scans),
        "attendees": int(checkins.sum()),
        "dup_scans": len(scans) - int(checkins.sum()),
        "snapshots": len(snap),
        "sections": len(inv),
        "net": int(valid.price.sum()),
        "final_paid": int((valid.price > 0).sum()),
    }
