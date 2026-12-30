"""Export the Power BI starter kit from the checked pricing grid."""

import csv
import datetime
import zipfile
from decimal import Decimal
from pathlib import Path

out = Path("outputs/powerbi")
out.mkdir(exist_ok=True, parents=True)
kit = Path(__file__).resolve().parent
source = Path("outputs/tableau")
pts = {}
for r in csv.DictReader((source / "map_marks.csv").open()):
    key = r["section"]
    val = (float(r["label_x"]), round(400 - float(r["label_y"]), 2))
    point = pts.setdefault(key, val)
    assert point == val

rows = list(csv.DictReader((source / "section_replay.csv").open()))
games = set()
ids = set()
with (out / "Seats.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "GameSectionKey",
            "GameID",
            "GameDate",
            "Matchup",
            "Opponent",
            "Section",
            "Deck",
            "Capacity",
            "Paid",
            "Comps",
            "OpenSeats",
            "BookedUSD",
            "ListPrice",
            "PriceFloor",
            "Last7NetSales",
            "HoldOrders",
            "ExpectedPaid",
            "BaseAction",
            "BaseGain",
            "BaseLow",
            "BaseHigh",
            "ArenaX",
            "ArenaY",
        ]
    )
    for r in rows:
        d = datetime.date.fromisoformat(r["date"])
        i = int(r["game_id"]) * 1000 + int(r["section"])
        assert i not in ids and int(r["capacity"]) == sum(
            int(r[k]) for k in ["paid", "comps", "remaining"]
        )
        ids.add(i)
        match = d.isoformat() + " | " + r["opponent"]
        games.add(match)
        w.writerow(
            [i, r["game_id"], r["date"], match]
            + [
                r[k]
                for k in [
                    "opponent",
                    "section",
                    "deck",
                    "capacity",
                    "paid",
                    "comps",
                    "remaining",
                    "net_sales",
                    "price",
                    "floor_price",
                    "pace",
                    "gross",
                    "expected_paid",
                    "action",
                    "base",
                    "low",
                    "high",
                ]
            ]
            + list(pts[r["section"]])
        )
assert (len(games), len(ids), len(pts)) == (28, 672, 24)
tests = {
    int(r["game_id"]) * 1000 + int(r["section"]): (r["action"], Decimal(r["base"]))
    for r in rows
}
with (out / "Offers.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "GameSectionKey",
            "MarkdownPct",
            "ResponsePct",
            "Strategy",
            "OfferPrice",
            "Spend",
            "ExtraNeeded",
            "Orders",
            "NetCash",
            "Gain",
            "LowGain",
            "HighGain",
            "Policy",
            "WinFlag",
        ]
    )
    rr = csv.reader((source / "offers.csv").open())
    next(rr)
    prev = None
    acts, wins = set(), 0
    n = 0
    for (
        game,
        section,
        off,
        resp,
        action,
        price,
        cost,
        gross,
        room,
        need,
        orders,
        net,
        gain,
        low,
        high,
        policy,
        chosen,
    ) in rr:
        i = int(game) * 1000 + int(section)
        assert i in ids
        group = (i, off, resp)
        if group != prev:
            if prev:
                assert len(acts) == 3 and wins == 1
            acts = set()
            wins = 0
            prev = group
        acts.add(action)
        wins += int(chosen == "true")
        if chosen == "true" and off == "10" and resp == "100":
            expected = tests.pop(i)
            assert expected == (action, Decimal(gain))
        w.writerow(
            [
                i,
                off,
                resp,
                action,
                price,
                cost,
                need,
                orders,
                net,
                gain,
                low,
                high,
                policy,
                int(chosen == "true"),
            ]
        )
        n += 1
    assert len(acts) == 3 and wins == 1 and not tests and n == 1735776
print(n, "pricing records checked")

with zipfile.ZipFile(
    out.parent / "GateSeven_PowerBI.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=3
) as z:
    for name in [
        "01-Overview-DAX.txt",
        "02-Pricing-DAX.txt",
        "GateSeven.json",
        "Offers.csv",
        "START-HERE.txt",
        "Seats.csv",
    ]:
        source_dir = out if name.endswith(".csv") else kit
        z.write(source_dir / name, name)
print("Created outputs/GateSeven_PowerBI.zip")
