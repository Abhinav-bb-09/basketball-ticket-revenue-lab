"""Compact, discrete fields for native Tableau Public web authoring."""

from pathlib import Path

import duckdb

db = duckdb.connect()
out = Path("outputs/tableau")
db.sql("""
CREATE VIEW seat AS SELECT *, strftime(date,'%b %d') || '   /   ' || opponent AS matchup,
'Sec ' || section AS block FROM read_csv_auto('outputs/tableau/section_replay.csv')
""")
# One non-financial mark at each vertex. Use the preformatted summary for hover.
db.sql("""
CREATE TABLE bowl AS
SELECT s.matchup, s.block, 'P' || lpad(m.vertex::VARCHAR,2,'0') AS point_order, m.x, m.y,
       s.action, round(100.0*s.paid/(s.capacity-s.comps),1) AS paid_pct,
       s.remaining || ' open   /   $' || s.price || ' list   /   ' ||
       s.gross || ' more orders at list' AS inventory,
       s.pace || ' net sales in 7 days   /   ' ||
       round(100.0*s.paid/(s.capacity-s.comps),1) || '% sold' AS pace,
       s.action || '   /   $' || round(s.base,2) || ' modeled gain' AS decision
FROM seat s JOIN read_csv_auto('outputs/tableau/map_marks.csv') m USING (game_id,section)
ORDER BY s.game_id, s.section, m.vertex
""")
assert db.execute(
    "SELECT count(*),count(distinct(matchup,block,point_order)),count(distinct matchup) FROM bowl"
).fetchall()[0] == (28224, 28224, 28)
db.sql("COPY bowl TO 'outputs/tableau/bowl.csv' (FORMAT CSV, HEADER)")
# Retain the complete engine locally. The web comparison offers five markdowns
# and five preset scenarios to keep the interactive extract compact.
db.sql("""
CREATE TABLE pilot AS
SELECT s.matchup, s.block, lpad(off_pct::VARCHAR,2,'0') || '% off' AS markdown,
       lpad(response_pct::VARCHAR,3,'0') || '% response' AS response_scale,
       o.action AS strategy, CASE WHEN chosen THEN 'PICK' ELSE policy END AS decision,
       '$' || printf('%.2f',ask) AS price_usd, orders || ' of ' || o.remaining AS orders_open,
       CASE WHEN o.action='Hold' THEN 'Baseline' ELSE '+' || need || ' orders' END AS breakeven,
       '$' || printf('%.2f',round(net::DECIMAL(16,6),2)) AS net_usd,
       gain AS gain_usd, downside AS downside_usd, upside AS upside_usd
FROM read_csv_auto('outputs/tableau/offers.csv') o JOIN seat s USING(game_id,section)
WHERE off_pct IN (0,5,10,15,20) AND response_pct IN (0,50,100,150,200)
ORDER BY s.game_id, s.section, off_pct,response_pct,o.action
""")
assert db.execute("SELECT count(*), countif(decision='PICK') FROM pilot").fetchall()[
    0
] == (50400, 16800)
assert (
    db.execute("""SELECT count(*) FROM (SELECT matchup, block, markdown, response_scale
 FROM pilot GROUP BY ALL HAVING count(*)<>3 OR countif(decision='PICK')<>1)""").fetchall()[
        0
    ]
    == (0,)
)
db.sql("COPY pilot TO 'outputs/tableau/pilot.csv' (FORMAT CSV, HEADER)")
for name in ("bowl", "pilot"):
    print(
        name,
        db.execute(
            "select count(*) from read_csv_auto(?)", [str(out / (name + ".csv"))]
        ).fetchall()[0],
    )


# Reconcile every compact offer to the Python policy independently of the
# SQL grid. A repeated vertex, multiple winners or an invalid offer fails.
def verify_web_tables():
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from decimal import ROUND_HALF_UP, Decimal
    from types import SimpleNamespace

    from src.pricing import decide

    def usd(amount):
        cents = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return f"${cents:.2f}"

    rows = db.execute("""
        SELECT matchup,block,price,floor_price,remaining,gross
        FROM seat
    """).fetchall()
    expected = {}
    for match, block, price, floor, room, gross in rows:
        seat = SimpleNamespace(
            price=price, floor_price=floor, remaining=room, gross=gross
        )
        for d in range(0, 21, 5):
            for response in range(0, 201, 50):
                qs, best = decide(seat, d, response)
                for q in qs:
                    k = (
                        match,
                        block,
                        f"{d:02}% off",
                        f"{response:03}% response",
                        q["action"],
                    )
                    policy = q["reason"]
                    if policy == "Eligible":
                        policy = "Downside" if q["low"] < 0 else "Allowed"
                    expected[k] = (
                        "PICK" if q == best else policy,
                        q["base"],
                        q["low"],
                        q["high"],
                        usd(q["offer"]),
                        f"{q['orders']} of {room}",
                        "Baseline"
                        if q["action"] == "Hold"
                        else f"+{q['extra_needed']} orders",
                        usd(q["net"]),
                    )
    records = db.execute("""
        SELECT matchup,block,markdown,response_scale,strategy,decision,
               gain_usd,downside_usd,upside_usd,price_usd,orders_open,breakeven,net_usd
        FROM read_csv_auto('outputs/tableau/pilot.csv')
    """).fetchall()
    for r in records:
        target = expected.pop(r[:5])
        assert target == r[5:], (r, target)
    assert not expected
    assert db.execute("""
        SELECT count(*) FROM (
            SELECT matchup,block FROM read_csv_auto('outputs/tableau/bowl.csv')
            GROUP BY ALL HAVING count(*)<>42 OR count(DISTINCT point_order)<>42
            OR count(DISTINCT action)<>1 OR min(paid_pct)<0 OR max(paid_pct)>100)
    """).fetchall()[0] == (0,)
    print(
        "All 50,400 action rows match Python. All 672 polygons have 42 unique vertices."
    )


verify_web_tables()
