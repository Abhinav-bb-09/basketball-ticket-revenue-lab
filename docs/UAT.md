# Business requirements and acceptance record

Independent case study. Stakeholders and current processes are hypothetical. Results below are developer checks. Business user approval is pending. All three Tableau views were checked in the published workbook on December 28, 2026 while signed in.

| ID | Assumed stakeholder request | Functional requirement and acceptance test | Evidence | Result |
|---|---|---|---|---|
| BR1 | As an operations lead I need a trusted count of unsold seats. | Reconcile each snapshot to active issues, exclude refunded tickets, remove comps from sellable capacity. Never allow negative inventory. | src/ledger.py audit across 13,776 rows, tests/test_lab.py | Pass |
| BR2 | As a gate manager I need distinct entries. | Two scans of a valid ticket count once. A no-show generates revenue without a scan. | test_refunds_scans_empty and full ledger audit | Pass |
| BR3 | As a forecaster I need a genuine advance estimate. | Use only completed games before the first cutoff. Group all sections of a game together. Test against a historical curve. | src/forecast.py, outputs/audit.json | Pass |
| BR4 | As the pricing manager I need a protected floor. | A $156.60 offer below $160 must never be selected for game 55, block 102. | test_protected, tests/check_grid.mjs | Pass |
| BR5 | As a finance analyst I need net break-even. | The first feasible total in game 74 block 211 is 237, not 236. Include refunds and marketing. | test_break_even and sql/verify.sql | Pass |
| BR6 | As the director I need a conservative option. | Choose hold at zero response. Respect sold-out, free, zero-capacity and refunded cases. Reject impossible break-even. | tests/test_lab.py and preview.py | Pass |
| BR7 | As an analyst I need a traceable browser workflow. | Navigate from ranking to map, open an offer, inspect downside, switch games, test below-floor and reset. Check 390, 1024 and 1440 px. | preview.py and screenshots | Pass |
| BR8 | As a BI developer I need consistent economics. | All 1,735,776 scenario CSV rows must match JavaScript action, volume, net cash, break-even and gain tests. | tests/check_grid.mjs | Pass |
| BR9a | As a ticketing director I want to compare games in Tableau. | Check 672 imported rows, click Milwaukee and confirm Section 211 has 292 open seats, 5,015 game-wide open seats and 66.8% sell-through. Verify the profile lists the workbook. | Tableau web editor and public listing | Pass |
| BR9b | As a sales lead I need a consistent seating map. | Confirm 24 sections per matchup and a fixed 0–100% scale. Change from Milwaukee to Utah and back in the editor. Hover over Milwaukee 211 in the public viewer and check 62.3% sold and 292 open. | bowl.csv, editor and public viewer | Pass |
| BR9c | As a manager I need a pricing comparison. | Check one winner for each of 16,800 scenarios. At 10% off, Milwaukee 211 switches from Hold to Promote to Discount at 0%, 50% and 100% response. The base discount gain is $1,991.16. | web.py and public pricing tab | Pass |
| BR9d | As a director I need price limits enforced. | Milwaukee 211 at 20% off fails the floor in the editor. In the public viewer, Philadelphia 102 at 10% off and base response flags Below floor and selects Hold. Restore the default matchup and section. | Editor and public pricing tab | Pass |
| BR10 | As a manager I need defensible conclusions. | Review assumptions, campaign costs, recovery rules and pilot guardrails with real decision makers before use. | docs/DECISION.md | Proposed only |

## Known limitations

The historical data contain no identified treatment effect. The response curve is an input. Sales are generated from assumed mechanics, not measured against a franchise. Only 28 games are held out. Sections within games share demand shocks. Each section is optimized separately and the model does not allocate a shared budget or account for displacement. Sold-out demand beyond capacity is unobserved. The primary forecast is booking volume, not attendance or profit.

A forecast trained on this simulation cannot establish the commercial value of a campaign. Calibrate the model with consented operating data and repeat the test before any real-world use.
