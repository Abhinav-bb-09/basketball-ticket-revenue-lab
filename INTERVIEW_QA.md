# Interview notes

Only the game dates and opponents come from real schedules. All ticketing recommendations are conditional on a simulation.

**Why separate tickets and scans?** Transactions determine revenue. A refunded ticket should earn no revenue, a paid no-show still earns revenue, and two scans of the same ticket count once toward attendance. Joining raw scans directly to prices duplicates money.

**How did the model avoid seeing future sales?** All sections of a game stayed together. Historical games had ended before the earliest forecast date in each later block. Candidate selection used validation games only.

**Why hold even when a promotion looks positive?** In game 55 section 102, the 10% offer breaks the price floor. Full-price outreach gains $159.30 at assumed response but loses $10.35 under half response. The conservative policy holds.

**Does a reduced error prove the campaign works?** No. Sales prediction and willingness to respond to a campaign are different questions. A controlled pilot is required.

**How can you audit the dashboard?** Each game and section is keyed in outputs/section_replay.csv. In the simulator compare the three default rows in outputs/scenarios.csv. Check pricing formulae independently against sql/verify.sql. Only the chosen row may contribute to a game’s gain.

## 90-second walkthrough

Imagine you have seven days to fill the arena. Would you discount the unsold seats? I built a case study around that decision using real Chicago matchups and simulated ticket transactions. The first challenge was defining inventory correctly. A paid fan who stays home still generates revenue. A repeat scan does not generate another seat sale. I kept scans separate and checked each SQL snapshot against the original ticket ledger.

Open March 1 against Milwaukee. In Section 211 there are 292 seats left. We expect 212 more orders at $79 if we hold. Ten percent off sounds attractive, but it also cuts revenue on tickets likely to sell anyway. After refunds and spend we need 25 extra orders to break even. Under the default assumptions we get 53 extra orders. That is a projected gain of about $1,991.

Now set demand response to zero. The recommendation flips to hold. The model estimates future volume, but it cannot prove a causal effect of a discount. My recommendation is a controlled pilot before offering discounts at scale.

## Questions a hiring manager might ask

**Why use this game?** It has the highest modeled total gain at the defaults among 28 replays. This is an illustrative opportunity selected after analysis, not a representative expected return.

**What did the forest learn?** It mapped booking pace, inventory, price and game context to the fraction of open seats likely to sell. The validation period selected it before testing. Model performance reflects the simulated demand process.

**What does 21.18 mean?** Mean absolute error of final paid seats across 672 held-out section-games. The denominator is 28 games × 24 sections. It is neither a percentage nor a game-level error.

**Why does the hypothetical discount earn $1,991.16?** Hold gives 212 × $79 × 0.975. The offer gives 265 × $71.10 × 0.975 less $50. Subtract the first from the second. The refund allowance applies to future orders only.

**What would you improve?** Add campaign controls, quantify demand uncertainty at the game level, learn substitution between sections and jointly optimize under a marketing budget. First validate with real, appropriately licensed and anonymized ticketing data.

**What would you demonstrate in Tableau?** In Pricing use Mar 01 / MIL, Sec 211 and 10% off. Hold at zero response, promote at half response and test the discount at base response. Base means the assumed 25% lift for this discount, so 212 projected orders become 265. The 100% label means one times that assumption. At 20% off, even a positive $1,613.74 projected gain fails the $67 price floor because the ticket would cost $63.20.

## Résumé wording after reviewing the build

- Developed a Python and DuckDB ticketing simulation using 82 Chicago home matchups and over one million synthetic ticket records. Reconciled 13,776 booking snapshots against the ticket ledger.
- Compared two forecasting approaches across 28 held-out games and built a three-view Tableau workbook to assess break-even volume, downside risk and price-floor constraints across 24 seating sections.

Describe this as an AI-assisted independent portfolio project. Do not claim a team engagement, actual revenue gains, business user sign-off or a Power BI implementation. The Tableau Public overview, arena and pricing comparison are live. The full slider implementation is currently in the HTML dashboard. Be ready to demonstrate code and calculations yourself.
