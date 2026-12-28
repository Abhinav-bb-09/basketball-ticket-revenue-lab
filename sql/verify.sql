-- Independent reference for the default 10% offer and 100% response scale.
WITH policy(action,mult,cost,surge) AS
(VALUES ('Hold',1.0,0,0.00),('Promote',1.0,180,0.07),('Discount',0.9,50,0.25)),
a AS (
 SELECT d.*, p.*, price*mult AS ask,
        CEIL(((price-price*mult)*gross*0.975+cost)/(price*mult*0.975)-0.00000001) AS need,
        gross*price*0.975 AS baseline
 FROM decisions d CROSS JOIN policy p
)
SELECT game_id,section,action,need,
       LEAST(remaining,ROUND(gross*(1+surge)))*ask*0.975-cost-baseline AS delta,
       LEAST(remaining,ROUND(gross*(1+0.5*surge)))*ask*0.975-cost-baseline AS downside,
       LEAST(remaining,ROUND(gross*(1+1.5*surge)))*ask*0.975-cost-baseline AS upside,
       (ask>=floor_price AND need<=remaining-gross AND
          (remaining>0 OR action='Hold')) AS eligible
FROM a ORDER BY game_id,section,action;
