"""Conditional scenarios. Demand response is specified, never inferred."""

import math

RETAIN = 0.975
ACTIONS = ("Hold", "Promote", "Discount")


def quote(price, floor, room, gross, action, off=10, response=100):
    if (
        not 0 <= gross <= room
        or not 0 <= off <= 20
        or price <= 0
        or action not in ACTIONS
    ):
        raise ValueError("Invalid inventory, forecast, price or offer")
    cut = off / 100 if action == "Discount" else 0
    cost = {"Hold": 0, "Promote": 180, "Discount": 50}[action]
    offer = round(price * (1 - cut), 2)
    lift = {"Hold": 0, "Promote": 0.07, "Discount": 2.5 * cut}[action] * response / 100
    base = gross * price * RETAIN
    # Expected incremental gross orders, rounded up to the first whole ticket.
    need = math.ceil(
        ((price - offer) * gross * RETAIN + cost) / (offer * RETAIN) - 1e-8
    )
    reason = (
        "Below floor"
        if offer + 1e-8 < floor
        else "No inventory"
        if not room and action != "Hold"
        else "Capacity"
        if need > room - gross
        else "Eligible"
    )
    q = {
        "action": action,
        "offer": offer,
        "cost": cost,
        "extra_needed": need,
        "reason": reason,
    }
    for col, scale in [("low", 0.5), ("base", 1), ("high", 1.5)]:
        orders = min(room, math.floor(gross * (1 + scale * lift) + 0.5 + 1e-8))
        q[col] = round(orders * offer * RETAIN - cost - base, 6)
        if col == "base":
            q["orders"] = orders
            q["net"] = round(orders * offer * RETAIN - cost, 6)
    return q


def decide(row, off=10, response=100):
    choices = [
        quote(row.price, row.floor_price, row.remaining, row.gross, a, off, response)
        for a in ACTIONS
    ]
    best = max(
        [choices[0]]
        + [
            c
            for c in choices[1:]
            if c["reason"] == "Eligible" and c["low"] >= 0 and c["base"] > 0
        ],
        key=lambda c: c["base"],
    )
    return choices, best
