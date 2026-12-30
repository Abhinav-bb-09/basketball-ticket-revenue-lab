from pathlib import Path
from types import SimpleNamespace as Row

import duckdb
import pytest

from src.pricing import decide, quote


def test_sold_out_and_zero_capacity():
    assert quote(100, 80, 0, 0, "Promote")["reason"] == "No inventory"
    assert quote(100, 80, 0, 0, "Hold")["base"] == 0


def test_no_sales():
    assert quote(70, 60, 40, 0, "Discount")["base"] == -50


def test_protected():
    assert quote(174, 160, 38, 32, "Discount")["reason"] == "Below floor"
    assert (
        decide(Row(price=174, floor_price=160, remaining=38, gross=32))[1]["action"]
        == "Hold"
    )


def test_limit():
    assert quote(70, 60, 100, 100, "Discount")["reason"] == "Capacity"
    with pytest.raises(ValueError):
        quote(70, 60, 100, 101, "Discount")


def test_break_even():
    q = quote(79, 67, 292, 212, "Discount")
    assert q["extra_needed"] == 25 and q["base"] == pytest.approx(1991.1625)
    assert 236 * 71.1 * 0.975 - 50 < 212 * 79 * 0.975 <= 237 * 71.1 * 0.975 - 50


def test_no_lift():
    assert (
        decide(Row(price=79, floor_price=67, remaining=292, gross=212), response=0)[1][
            "action"
        ]
        == "Hold"
    )


def test_refunds_scans_empty():
    c = duckdb.connect()
    c.execute("""
    CREATE TABLE games AS SELECT 1 AS game_id;
    CREATE TABLE inventory(game_id int, section int,capacity int,price int,floor_price int,deck VARCHAR);
    INSERT INTO inventory VALUES (1,101,4,100,80,'Lower'),(1,102,0,100,80,'Lower');
    CREATE TABLE tickets(game_id int,section int,ticket_id int,price int,sold_d int,refund_d int);
    INSERT INTO tickets VALUES (1,101,1,100,15,7),(1,101,2,100,14,NULL),(1,101,3,0,70,NULL),
    (1,101,4,100,6,0),(1,101,5,100,1,NULL);
    CREATE TABLE scans(ticket_id int);
    INSERT INTO scans VALUES (2),(2),(3);
    """)
    c.execute(Path("sql/snapshots.sql").read_text())
    assert c.sql(
        "SELECT paid,comps,net_sales,remaining FROM decision_input ORDER BY section"
    ).fetchall() == [(1, 1, 100, 2), (0, 0, 0, 0)]
    assert c.sql(
        "SELECT final_paid,final_net,attendees FROM final_results ORDER BY section"
    ).fetchall() == [(2, 200, 2), (0, 0, 0)]
    assert c.sql(
        "SELECT SUM(paid)/NULLIF(SUM(capacity),0) FROM decision_input WHERE section=102"
    ).fetchall() == [(None,)]
