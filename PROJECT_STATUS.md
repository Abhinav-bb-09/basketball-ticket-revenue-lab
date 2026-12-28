# Project status

**Private review • December 27, 2026 • S271226-v1**

[Development branch](https://github.com/Abhinav-bb-09/basketball-ticket-revenue-lab/tree/feature/ticketing-lab) · [PR #1](https://github.com/Abhinav-bb-09/basketball-ticket-revenue-lab/pull/1) · [Tableau Public](https://public.tableau.com/app/profile/abhinav.sharma2541/viz/GateSevenBasketballTicketRevenueLab/GateSevenTicketstrategy)

## Ready for review

1. [Brief](docs/BRIEF.md) and [source register](docs/SOURCES.md) define the seven-day decision and separate historical schedule facts from synthetic data.
2. [Ledger](src/ledger.py) and [SQL](sql/snapshots.sql) reconcile all 13,776 snapshots. Removed 5,574 repeat scans from attendance.
3. [Forecast audit](docs/audit.json) records the selected forest and chronological test. [Pricing checks](sql/verify.sql) agree with Python for 2,016 default scenarios.
4. [HTML dashboard](dashboard/Ticketing_Lab.html) passed Chromium checks at 1440, 1024 and 390 pixels. The displayed case is game 74, Section 211. [Example query](sql/example.sql) includes a hold case.
5. [Tableau kit](dashboard/tableau/README.md) generates four CSVs. The 1,735,776 action rows matched dashboard pricing logic.
6. [Decision memo](docs/DECISION.md), [slide deck](docs/Ticketing_Case_Study.pdf), [acceptance record](docs/UAT.md), [metric register](METRICS.csv) and [interview notes](INTERVIEW_QA.md) accompany this build. Use the metrics and SQL for later questions. Refresh both after changing the simulation.

7. Published the first native Tableau overview with the owner's approval. Confirmed its listing on abhinav.sharma2541 and loaded the visualization. It uses 672 section records. In the editor the March 1 game reconciled to 66.8% paid, 5,015 open, $1,077.1K booked and $28.7K modeled gain. Verified the January 26 selection also changed the header and the section table.

## Remaining work

- Extend native Tableau coverage to the arena and pricing model. The public overview uses section_replay only. Avoid linking a private repository from a public portfolio. Verify the public experience independently when possible.
- The GitHub repository stays private pending review. No merge or public release. Keep credentials and generated databases out of version control.
- Power BI coaching on UIUC Anywhere is deferred until the owner is ready. No Power BI claims. Business user sign-off, a live pilot and measured campaign response remain outside this simulation.

## December 28 web authoring checkpoint

The public overview passed a Jan 26 game selection and Revert test. The signed-in web editor rendered an arena draft with 24 polygons per game. The session stalled during pricing extract creation. The arena and pricing tabs are not confirmed saved or published. The local price-grid and geometry checks passed independently. See [web authoring notes](dashboard/tableau/README.md#web-authoring-checkpoint) and [reproducible extracts](dashboard/tableau/web.py). The current release remains the overview. No signed-out review or native workbook backup was verified.
