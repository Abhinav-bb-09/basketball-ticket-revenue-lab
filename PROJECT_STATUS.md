# Project status

**Portfolio release • December 30, 2026 • S271226-v1**

[Development branch](https://github.com/Abhinav-bb-09/basketball-ticket-revenue-lab/tree/feature/ticketing-lab) · [PR #1](https://github.com/Abhinav-bb-09/basketball-ticket-revenue-lab/pull/1) · [Tableau Public](https://public.tableau.com/app/profile/abhinav.sharma2541/viz/GateSevenBasketballTicketRevenueLab/GateSevenTicketstrategy)

## Project contents

1. [Brief](docs/BRIEF.md) and [source register](docs/SOURCES.md) define the seven-day decision and separate historical schedule facts from synthetic data.
2. [Ledger](src/ledger.py) and [SQL](sql/snapshots.sql) reconcile all 13,776 snapshots. Removed 5,574 repeat scans from attendance.
3. [Forecast audit](docs/audit.json) records the selected forest and chronological test. [Pricing checks](sql/verify.sql) agree with Python for 2,016 default scenarios.
4. [HTML dashboard](dashboard/Ticketing_Lab.html) passed Chromium checks at 1440, 1024 and 390 pixels. The displayed case is game 74, Section 211. [Example query](sql/example.sql) includes a hold case.
5. [Tableau kit](dashboard/tableau/README.md) generates four CSVs. The 1,735,776 action rows matched dashboard pricing logic.
6. [Decision memo](docs/DECISION.md), [slide deck](docs/Ticketing_Case_Study.pdf), [acceptance record](docs/UAT.md), [metric register](METRICS.csv) and [interview notes](INTERVIEW_QA.md) accompany this build. Use the metrics and SQL for later questions. Refresh both after changing the simulation.
7. Published the first native Tableau overview with the owner's approval. Confirmed its listing on abhinav.sharma2541 and loaded the visualization. It uses 672 section records. In the editor the March 1 game reconciled to 66.8% paid, 5,015 open, $1,077.1K booked and $28.7K modeled gain. Verified the January 26 selection also changed the header and the section table.
8. Published the native arena and pricing tabs in the same workbook. Checked all three views in the public viewer while signed in. The earlier overview also loaded signed out. The site description discloses the simulation and gives a short walkthrough.

## December 28 verification

- All seven Python tests passed. Regenerated the two [web extracts](dashboard/tableau/web.py) and compared them byte for byte with the files used in Tableau. All 672 polygons have 42 distinct vertices. All 50,400 offer records matched Python, including the policy label, price, volume, break-even orders, net cash and three gain scenarios.
- The public Milwaukee hover showed 62.3% sold, 292 open seats and $1,991.16 modeled gain. The pricing table showed Hold, Promote and Discount at 0%, 50% and 100% of assumed response. Philadelphia Section 102 held at 100% with the 10% discount below the floor.
- [Reproduction and checks](dashboard/tableau/README.md#web-authoring-checkpoint) describe the independent tabs. The HTML includes finer controls. No packaged Tableau backup was verified.

## Power BI and validation limits

- The [Power BI starter kit](dashboard/powerbi) includes a reproducible export, theme, two DAX queries and setup instructions. Generated data files are built locally.
- The native Power BI report and DAX have not been tested in Power BI Desktop. Business user sign-off, a live pilot and measured campaign response remain outside this simulation.
