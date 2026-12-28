# Project status

**Private review • December 27, 2026 • S271226-v1**

[Development branch](https://github.com/Abhinav-bb-09/basketball-ticket-revenue-lab/tree/feature/ticketing-lab) · [Pull requests](https://github.com/Abhinav-bb-09/basketball-ticket-revenue-lab/pulls)

## Ready for review

1. [Brief](docs/BRIEF.md) and [source register](docs/SOURCES.md) define the seven-day decision and separate historical schedule facts from synthetic data.
2. [Ledger](src/ledger.py) and [SQL](sql/snapshots.sql) reconcile all 13,776 snapshots. Removed 5,574 repeat scans from attendance.
3. [Forecast audit](docs/audit.json) records the selected forest and chronological test. [Pricing checks](sql/verify.sql) agree with Python for 2,016 default scenarios.
4. [HTML dashboard](dashboard/Ticketing_Lab.html) passed Chromium checks at 1440, 1024 and 390 pixels. The displayed case is game 74, Section 211. [Example query](sql/example.sql) includes a hold case.
5. [Tableau kit](dashboard/tableau/README.md) generates four CSVs. The 1,735,776 action rows matched dashboard pricing logic.
6. [Decision memo](docs/DECISION.md), [slide deck](docs/Ticketing_Case_Study.pdf), [acceptance record](docs/UAT.md), [metric register](METRICS.csv) and [interview notes](INTERVIEW_QA.md) accompany this build. Use the metrics and SQL for later questions. Refresh both after changing the simulation.

## Remaining work

- Native Tableau authoring and verification require a compatible authoring environment. Local Hyper initialization failed under socket restrictions. The CSV route is tested. No Tableau workbook or public URL has been verified.
- Proposed public title **Gate Seven | Basketball Ticket Revenue Lab**, under the owner's Tableau Public profile, URL pending. Review the native preview and public exposure of all four extracts including schedule keys, simulated operations, geometry and conditional projections. Confirm distribution terms and release approval before publication. Check signed-out links and cross-link after publication.
- The GitHub repository stays private pending review. No merge or public release. Keep credentials and generated databases out of version control.
- Power BI coaching on UIUC Anywhere is deferred until the owner is ready. No Power BI claims. Business user sign-off, a live pilot and measured campaign response remain outside this simulation.
