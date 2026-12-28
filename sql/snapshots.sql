-- One row per game, section and cutoff. A ticket is active before its refund.
CREATE OR REPLACE TABLE snapshots AS
WITH cutoffs(days_left) AS (VALUES (42),(28),(21),(14),(10),(7),(0))
SELECT i.game_id, i.section, c.days_left,
       COUNT(t.ticket_id) FILTER (WHERE t.price>0) AS paid,
       COUNT(t.ticket_id) FILTER (WHERE t.price=0) AS comps,
       COALESCE(SUM(t.price),0)::BIGINT AS net_sales,
       i.capacity-COUNT(t.ticket_id) AS remaining
FROM inventory i CROSS JOIN cutoffs c
LEFT JOIN tickets t ON t.game_id=i.game_id AND t.section=i.section
 AND t.sold_d>=c.days_left AND (t.refund_d IS NULL OR t.refund_d<c.days_left)
GROUP BY i.game_id,i.section,c.days_left,i.capacity;

-- Deduplicate physical scans before joining. Refunds must have no scans.
CREATE OR REPLACE TABLE final_results AS
WITH checked AS (
 SELECT t.game_id,t.section,COUNT(DISTINCT s.ticket_id) AS attendees
 FROM tickets t LEFT JOIN scans s USING(ticket_id)
 WHERE t.refund_d IS NULL GROUP BY t.game_id,t.section
)
SELECT f.game_id, f.section, f.paid AS final_paid, f.net_sales AS final_net,
       f.comps, COALESCE(a.attendees,0) AS attendees
FROM snapshots f LEFT JOIN checked a USING(game_id,section) WHERE f.days_left=0;

CREATE OR REPLACE VIEW decision_input AS
SELECT g.*, i.section, i.deck, i.capacity, i.price, i.floor_price,
       s.paid, s.comps, s.remaining, s.net_sales, s.paid-b.paid AS pace
FROM inventory i JOIN games g USING(game_id)
JOIN snapshots s USING(game_id,section) JOIN snapshots b USING(game_id,section)
WHERE s.days_left=7 AND b.days_left=14;
