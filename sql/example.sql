-- Run against outputs/lab.duckdb after python build.py.
-- One row per game, section and action. All USD amounts are simulated.
SELECT d.game_id, d.section, d.remaining, d.gross AS hold_orders,
       s.action, s.offer, s.extra_needed, s.orders, s.reason, s.chosen,
       ROUND(s.net::DECIMAL(18,6),2) AS expected_cash,
       ROUND(s.base::DECIMAL(18,6),2) AS gain_vs_hold,
       ROUND(s.low::DECIMAL(18,6),2) AS half_response_gain
FROM decisions AS d JOIN scenarios AS s USING (game_id, section)
WHERE (d.game_id = 74 AND d.section = 211)
   OR (d.game_id = 55 AND d.section = 102)
ORDER BY d.game_id DESC, s.chosen DESC, s.base DESC;
