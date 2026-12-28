"""Rebuild the complete lab from the checked-in schedule."""

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.export import export
from src.forecast import forecast
from src.ledger import KEY, audit, make_inputs
from src.pricing import decide


def main():

    OUT = Path("outputs")
    OUT.mkdir(exist_ok=True)
    db = duckdb.connect()
    db.execute("SET threads=4")
    ledger, scans, inv = make_inputs(db)
    facts = audit(db, ledger, scans, inv)
    print(facts)

    decisions, scores, _history = forecast(db)
    records = []
    for x in decisions.itertuples():
        qs, best = decide(x)
        for q in qs:
            records.append(
                dict(game_id=x.game_id, section=x.section, chosen=q == best, **q)
            )
    scenario = pd.DataFrame(records).sort_values(KEY + ["action"])
    db.execute("CREATE TABLE decisions AS FROM decisions")
    db.execute("CREATE TABLE scenarios AS FROM scenario")
    ref = db.sql(Path("sql/verify.sql").read_text()).df()
    assert (
        ref[KEY + ["action"]].values.tolist()
        == scenario[KEY + ["action"]].values.tolist()
    )
    for a, b in [
        ("need", "extra_needed"),
        ("delta", "base"),
        ("downside", "low"),
        ("upside", "high"),
    ]:
        np.testing.assert_allclose(ref[a], scenario[b], atol=1e-6)
    np.testing.assert_array_equal(ref.eligible, scenario.reason == "Eligible")
    assert len(scenario) == 3 * len(
        decisions
    ) == 3 * 28 * 24 and scenario.chosen.sum() == len(decisions)
    print(scores)
    print(scenario[scenario.chosen].groupby("action").base.agg(["size", "sum"]))
    print(scenario[scenario.chosen].nlargest(3, "base"))
    print(scenario[scenario.chosen & (scenario.action == "Hold")].head(2))
    facts["forecasts"] = scores
    (OUT / "audit.json").write_text(json.dumps(facts, indent=2))
    decisions.to_csv(OUT / "decisions.csv", index=False, float_format="%.6f")
    scenario.to_csv(OUT / "scenarios.csv", index=False)
    curves = db.sql("""SELECT game_id,section,days_left,paid,remaining,net_sales
        FROM snapshots WHERE days_left>=7 ORDER BY game_id,section,days_left DESC""").df()
    curves.to_csv(OUT / "curves.csv", index=False)
    db.sql("FROM final_results ORDER BY game_id, section").df().to_csv(
        OUT / "final_results.csv", index=False
    )
    db.sql("FROM games ORDER BY game_id").df().to_csv(OUT / "games.csv", index=False)
    sample = ledger[(ledger.game_id == 55) & (ledger.section == 101)]
    sample.to_csv("data/sample/tickets.csv", index=False)
    scans[scans.ticket_id.isin(sample.ticket_id)].to_csv(
        "data/sample/scans.csv", index=False
    )
    db.execute("ATTACH 'outputs/lab.duckdb' AS lab")
    for t in [
        "games",
        "inventory",
        "tickets",
        "scans",
        "snapshots",
        "final_results",
        "decisions",
        "scenarios",
    ]:
        db.execute(f"CREATE OR REPLACE TABLE lab.{t} AS FROM {t}")
    db.execute("USE lab")
    db.execute(
        "CREATE OR REPLACE VIEW"
        + Path("sql/snapshots.sql").read_text().split("CREATE OR REPLACE VIEW")[-1]
    )
    db.close()
    export(OUT)


if __name__ == "__main__":
    main()
