"""Optional native Tableau Hyper handoff. Run after python build.py."""

import sys
from pathlib import Path

import duckdb

OUT = Path("outputs").resolve()
dest = OUT / "tableau"
dest.mkdir(exist_ok=True)

db = duckdb.connect()
for src in ("section_replay", "arena", "pace", "scenarios"):
    db.execute(
        f"CREATE TABLE {src} AS FROM read_csv_auto(?)", [str(OUT / (src + ".csv"))]
    )
db.execute("""CREATE TABLE map_marks AS
   SELECT d.game_id,d.date,d.opponent,d.section,d.deck,d.paid,d.comps,d.capacity,
          d.remaining,d.price,d.action,d.base,a.vertex,a.x,400-a.y AS y,
          a.label_x,400-a.label_y AS label_y
   FROM section_replay d JOIN arena a USING (section)
   ORDER BY game_id,section,vertex""")
# All positions of the two discrete sliders for each game-section and action.
db.execute("""CREATE TABLE offers AS
WITH knobs AS (
    SELECT a.game_id,a.section,a.action,a.cost,s.remaining,s.price,s.floor_price,s.gross,
           d AS off_pct, r AS response_pct,
           CASE WHEN a.action='Discount' THEN s.price*(100-d)/100.0 ELSE s.price END AS ask,
           CASE WHEN a.action='Discount' THEN d*0.025 WHEN a.action='Promote' THEN .07 ELSE 0 END*r/100.0 AS lift
    FROM scenarios a JOIN section_replay s USING(game_id, section)
    CROSS JOIN range(21) discounts(d) CROSS JOIN range(0,201,5) response(r)
), volume AS (
    SELECT *,CEIL(((price-ask)*gross*0.975+cost)/(ask*0.975)-0.00000001)::INT AS need,
            LEAST(remaining,FLOOR(gross*(1+lift)+0.50000001))::INT AS orders,
            LEAST(remaining,FLOOR(gross*(1+lift/2)+0.50000001))::INT AS weak_orders,
            LEAST(remaining,FLOOR(gross*(1+1.5*lift)+0.50000001))::INT AS strong_orders
    FROM knobs
), cash AS (
    SELECT *,ROUND(orders*ask*0.975-cost,6) AS net,
           ROUND((orders*ask-gross*price)*0.975-cost,6) AS gain,
           ROUND((weak_orders*ask-gross*price)*0.975-cost,6) AS downside,
           ROUND((strong_orders*ask-gross*price)*0.975-cost,6) AS upside,
           CASE WHEN ask<floor_price THEN 'Below floor'
                WHEN remaining=0 AND action<>'Hold' THEN 'No inventory'
                WHEN need>remaining-gross THEN 'Capacity'
                WHEN downside<0 THEN 'Downside' ELSE 'Allowed' END AS policy
    FROM volume
)
SELECT game_id,section,off_pct,response_pct,action,ask,cost,gross,remaining,need,orders,
       net,gain,downside,upside,policy,
       ROW_NUMBER() OVER(PARTITION BY game_id,section,off_pct,response_pct
          ORDER BY CASE WHEN policy='Allowed' THEN gain ELSE -1 END DESC,
          CASE action WHEN 'Hold' THEN 1 WHEN 'Promote' THEN 2 ELSE 3 END)=1 AS chosen
FROM cash ORDER BY game_id,section,off_pct,response_pct,action""")
assert (
    db.sql("""SELECT count(*) FROM offers o JOIN scenarios s USING(game_id,section,action)
 WHERE off_pct=10 AND response_pct=100 AND (o.chosen<>s.chosen OR abs(o.gain-s.base)>0.00001
 OR o.need<>s.extra_needed OR abs(o.downside-s.low)>0.00001 OR abs(o.upside-s.high)>0.00001)""").fetchall()[
        0
    ][0]
    == 0
)
assert (
    db.sql(
        "SELECT COUNT(*) FROM offers WHERE chosen AND (policy<>'Allowed' OR gain<0 OR downside<0)"
    ).fetchall()[0][0]
    == 0
)
assert (
    db.sql("SELECT COUNT(*) FROM offers WHERE chosen").fetchall()[0][0] == 672 * 21 * 41
)
tables = [
    ("section_replay", 672),
    ("map_marks", 672 * 42),
    ("pace", 168),
    ("offers", 672 * 21 * 41 * 3),
]
for name, expected in tables:
    temp = dest / (name + ".csv")
    db.execute(f"COPY {name} TO ? (FORMAT CSV, HEADER)", [str(temp)])
    n = db.execute("SELECT count(*) FROM read_csv_auto(?)", [str(temp)]).fetchall()[0][
        0
    ]
    assert n == expected
    print(name, n)
if "--hyper" not in sys.argv:
    sys.exit(0)

# Optional on a machine that allows local Tableau Hyper services.
from tableauhyperapi import (
    Connection,
    CreateMode,
    HyperProcess,
    SqlType,
    TableDefinition,
    TableName,
    Telemetry,
    escape_string_literal,
)

types = {
    "BIGINT": SqlType.big_int(),
    "INTEGER": SqlType.int(),
    "DOUBLE": SqlType.double(),
    "VARCHAR": SqlType.text(),
    "BOOLEAN": SqlType.bool(),
    "DATE": SqlType.date(),
}
tbl = TableName("Extract", "Extract")
with HyperProcess(
    Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_config": ""}
) as engine:
    for name, expected in tables:
        temp = dest / (name + ".csv")
        db.execute(f"COPY {name} TO ? (FORMAT CSV, HEADER)", [str(temp)])
        columns = [
            TableDefinition.Column(col, types[typ])
            for col, typ, *_ in db.sql("DESCRIBE " + name).fetchall()
        ]
        with Connection(
            engine.endpoint,
            str(dest / (name + ".hyper")),
            CreateMode.CREATE_AND_REPLACE,
        ) as c:
            c.catalog.create_schema("Extract")
            c.catalog.create_table(TableDefinition(tbl, columns))
            c.execute_command(
                f"COPY {tbl} FROM {escape_string_literal(str(temp))} WITH (FORMAT csv, HEADER)"
            )
            count = c.execute_scalar_query(f"SELECT count(*) FROM {tbl}")
            assert count == expected
            print(name, count)
            if name == "offers":
                v = c.execute_scalar_query(
                    f"SELECT gain FROM {tbl} WHERE game_id=74 AND section=211 AND off_pct=10 AND response_pct=100 AND chosen"
                )
                assert abs(v - 1991.1625) < 1e-5
