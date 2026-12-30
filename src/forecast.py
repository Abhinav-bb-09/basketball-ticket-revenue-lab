"""Forecast gross late orders. D-7 gross predictions are reduced by 2.5% for refunds."""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from src.ledger import SEED
from src.pricing import RETAIN

FEATURES = [
    "weekend",
    "tier",
    "price",
    "capacity",
    "pace",
    "open_rate",
    "section",
    "paid",
]
GROUP = ["section", "weekend", "tier"]


def predict(train, test):
    """Back off from sparse groups to section history with 3 pseudo-games."""
    hist = train.assign(conversion=train.orders / train.remaining.clip(lower=1))
    sums = hist.groupby(GROUP).conversion.agg(["sum", "count"])
    x = test.join(sums, on=GROUP).fillna({"sum": 0, "count": 0})
    prior = test.section.map(hist.groupby("section").conversion.mean())
    base = (x["sum"] + 3 * prior) / (x["count"] + 3)
    model = RandomForestRegressor(
        n_estimators=160,
        min_samples_leaf=10,
        max_features=0.8,
        random_state=SEED,
        n_jobs=1,
    )
    model.fit(hist[FEATURES], hist.conversion)
    return {
        k: np.rint(test.remaining * rate).astype(int)
        for k, rate in [("curve", base), ("forest", model.predict(test[FEATURES]))]
    }


def forecast(db):
    data = db.sql("""SELECT d.*, f.final_paid, coalesce(l.orders,0) AS orders
          FROM decision_input d JOIN final_results f USING(game_id,section)
          LEFT JOIN (SELECT game_id,section,COUNT(*) AS orders FROM tickets
                     WHERE sold_d<7 AND price>0 GROUP BY game_id,section) l USING(game_id,section)
          ORDER BY game_id,section""").df()
    data["open_rate"] = data.remaining / data.capacity
    results = {}
    for stage, start, end in [("validation", 42, 54), ("test", 55, 82)]:
        test = data[data.game_id.between(start, end)].copy()
        cutoff = test.date.min() - pd.Timedelta(days=7)
        train = data[data.date < cutoff].copy()
        assert train.date.max() < cutoff and not set(test.game_id) & set(train.game_id)
        forecasts = predict(train, test)
        stats = {
            "train_games": int(train.game_id.nunique()),
            "last_training": str(train.date.max().date()),
            "first_cutoff": str(cutoff.date()),
            "games": int(test.game_id.nunique()),
        }
        for key, value in forecasts.items():
            test[key] = value
            stats[key] = float(
                (test.final_paid - test.paid - value * RETAIN).abs().mean()
            )
        results[stage] = stats
        if stage == "validation":
            choice = min(forecasts, key=lambda k: stats[k])
    results["choice"] = choice
    test["gross"] = test[choice]
    test["expected_paid"] = test.paid + test.gross * RETAIN
    test["date"] = test.date.dt.strftime("%Y-%m-%d")
    return test.drop(columns=["orders", "open_rate"]), results, train
