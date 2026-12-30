# Sources and assumptions

## Schedule

Retrieved December 27, 2026 from the sports schedule lookup for NBA team CHI, October 21, 2024 through April 14, 2025 and October 20, 2025 through April 14, 2026. Kept only completed home game dates and opponent abbreviations (41 each season). Excluded the January 8, 2026 postponement. No scores, logos, commentary or third-party transaction data are reproduced.

- [NBA schedule archive and date lookup](https://www.nba.com/schedule) for cross-checking dates
- [Official postponement notice](https://pr.nba.com/heat-bulls-game-postponed/)
- [Chicago schedule](https://www.nba.com/bulls/schedule)

The sports lookup did not expose a durable query URL. The links above are reference pages. The CSV is a handoff of factual date and team keys. No license to league branding or a commercial feed is assumed. No affiliation with the league or team. Recheck usage terms before any external distribution.

## Fictional economics

The schedule is the only observed input. All arena dimensions, prices, section labels, fan behavior, campaign costs and response assumptions are hypothetical. No model is trained on team ticket data. Dollar outputs illustrate conditional tradeoffs only. Every date refers to local game days, with D-7 meaning the close of the day seven calendar days before the game.

## Simulation design

Seed 271226. Each game has 12 lower sections of 500 and 12 upper sections of 780. Inventory includes complimentary seats. A 70-day allocation reserves 5–19 comps per section and about 29% of lower and 14% of upper seats for season buyers at the protected floor (92% and 85% of list, rounded to whole dollars). Prices start at $124 lower and $53 upper with adjustments for center seating, assumed opponent tier and Friday–Sunday games. Fictional high tier GSW, BOS, LAL, NYK, MIL and low tier WAS, CHA, UTA, BKN, POR are modeling assumptions. All others are middle tier.

A common game demand shock plus section noise sets booking and remaining-inventory conversion probabilities. Early single-game sales occur D-63 to D-7. About 2.3% of those before D-7 are refunded at the cutoff and re-released. Gross late sales use only remaining capacity. About 2.5% refund at tipoff without resale. One row represents one ticket issue, not a unique seat or person. No partial refunds, transfers, resale, taxes, fees or concessions. The simulation uses pooled section inventory. Some ticket holders do not show up, and repeat scans are deliberately possible. Gross and refunded prices are integer USD. See src/ledger.py for exact parameterization.

| Table | Grain and key | Fields |
|---|---|---|
| games | game_id | date, season start year, opponent, weekend (Fri–Sun), assumed tier 0–2 |
| inventory | game_id + section | capacity, deck, price, floor_price |
| tickets | ticket_id | game_id, section, sold_d and nullable refund_d in days before tipoff, price, channel (0 comp, 1 season, 2 web, 3 box office) |
| scans | scan_id | ticket_id, including repeat scans |
| snapshots | game_id + section + days_left | active paid and comp tickets, remaining seats, net ticket sales to date |
| decision_input | game_id + section | D-7 snapshot and net paid pace since D-14 |
| final_results | game_id + section | final_paid, final_net, comps, distinct attendees |

```mermaid
flowchart TD
G["Games"] --> I["Game and section inventory"]
I --> T["Issued tickets"]
T --> C["Raw scans"]
T --> S["Sales by cutoff"]
S --> D["D-7 decision inputs"]
C --> U["Unique entries"]
U --> F["Final outcomes"]
S --> F
D --> P["Forecast and scenarios"]
F --> V["Held-out evaluation"]
P --> V
```

## Forecast and campaign assumptions

Game IDs 1–41 train the first models. IDs 42–54 validate and select the lowest mean absolute error (MAE) in final paid seats per game-section. Refit on 1–54 and test once on IDs 55–82. The last training game is before the first seven-day cutoff of each evaluation block. Each row has equal weight. These 672 test rows contain 28 games with correlated sections. Forecast quality applies only to this simulator.

Baseline uses mean final-week conversion of open seats from the same section, weekend flag and assumed opponent tier, smoothed with three section-average pseudo-games. The challenger is a random forest predicting this conversion with D-7 input features only. Round gross bookings to whole tickets, then multiply by 0.975 for expected retained seats. No realized sales after D-7 or scans enter features. Later outcomes are used for scoring only.

All three actions affect future bookings. Hold costs $0. Promote assumes 7% more orders at full price and $180 cost per section. Discount assumes 2.5% more orders per percentage point of discount, $50 cost and a 0–20% range constrained by the section floor. These are sensitivity assumptions, not fitted elasticities. Net = capped gross orders × price × 0.975 − campaign cost. Extra orders to break even = ceiling of (foregone yield on baseline orders + campaign cost) / retained offer price. Display the full downside (half response), base and upside (1.5× response). Reject negative downside, below-floor, impossible or nonpositive-base interventions. Compare remaining candidates by base net gain. If none qualify, hold. Zero response is an additional stress test. This analysis excludes substitution across sections, shared marketing budgets and correlated uptake. Do not treat modeled gains as realized revenue or profit.
