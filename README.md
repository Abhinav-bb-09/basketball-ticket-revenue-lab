# Gate Seven | Basketball Ticket Revenue Lab

Seven days before tipoff, **which sections deserve a discount, which need outreach at full price, and which should hold?**

[Live Tableau workbook](https://public.tableau.com/app/profile/abhinav.sharma2541/viz/GateSevenBasketballTicketRevenueLab/GateSevenTicketstrategy) · [Five-slide case study](docs/Ticketing_Case_Study.pdf) · [Interactive dashboard file](dashboard/Ticketing_Lab.html) · [Decision memo](docs/DECISION.md) · [SQL example](sql/example.sql)

Independent case study by Abhinav Sharma. The 82 Chicago home dates and opponents are historical. The arena, million-ticket ledger, prices and campaign responses are simulated. No affiliation with a team or league. No real revenue impact is claimed.

![Gate Seven shows a proposed Section 211 test, an illustrated arena, booked sales, inventory, comparative pace and a game ranking](docs/overview.jpg)

## Try the decision in 30 seconds

Open **Ticket strategy** in Tableau and select March 1 against Milwaukee. Switch to **Arena** and hover over the outer section at the far left, Section 211. Then open **Pricing** with Mar 01 / MIL, Sec 211 and 10% off. Each tab has independent controls. Scroll to the top if the site header covers the tabs.

- Section 211 has 292 open seats. At $79 the model anticipates 212 more ticket sales. A 10% discount takes the price to $71.10, above the $67 floor.
- The offer must sell 237 tickets, **25 more than holding**, after a 2.5% refund allowance and $50 spend. At the default assumed response, 265 orders yield $1,991.16 more than holding.
- Compare the 100% row group (base response) with the 000% group (zero response). The same discount loses $1,682.93. The recommendation switches to hold. Try Philadelphia on December 26, Section 102. The discount breaches the price floor.

Tableau shows five response assumptions together for each of five markdowns. For finer adjustments download the HTML dashboard file above, open it locally and choose **Test the offer**. It works offline.

The largest projected inventory gap belongs to the Utah matchup. The largest conditional gain belongs to Milwaukee. More empty seats alone do not justify a larger discount. A controlled pilot would test whether the modeled response is credible.

## Evidence and limitations

- Python and DuckDB reconcile 13,776 inventory snapshots to 1,032,649 synthetic issues. Deduplicating entry scans removes 5,574 repeats without changing revenue.
- All sections of each game stay together. Train on 41 games and select on 13. Refit on 54 before the final 28 games. Mean absolute error in final paid tickets per section was **21.18** for the random forest and **43.74** for the historical booking curve across 672 test observations. See the [audit](docs/audit.json).
- The model forecasts baseline demand. Response to a campaign is an assumption. Recommendations reject price-floor breaches, infeasible volumes, negative half-response gains and nonpositive default gains. Sections are evaluated independently. Shared budgets and buyers moving between sections could reduce the total.
- The [acceptance record](docs/UAT.md) distinguishes automated tests from business sign-off. All three Tableau views are public. The HTML version links selections between views and provides the complete slider grid. The [Power BI starter kit](dashboard/powerbi) includes DAX, a theme and a data export script. A native Power BI report has not been built or tested.

## Reproduce locally

Use Python 3.12 from the repository root. The commands below use a macOS or Linux shell. The build uses seed 271226 and the included schedule. Keep Python assertions enabled.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python -m pytest -q
python -c "import duckdb; print(duckdb.connect('outputs/lab.duckdb', read_only=True).sql(open('sql/example.sql').read()))"
```

The build generates the database, CSVs, audit and standalone dashboard in `outputs/`. The reviewed copy under `dashboard/` is for immediate use. After changing code or data, compare it to the rebuilt file and refresh the documentation before release.

### Optional verification

The four BI extracts use about 150 MB. The comparison script was tested with Node.js 24. Browser tests use Playwright Chromium and save screenshots for three screen widths.

```bash
python dashboard/tableau/extracts.py
python dashboard/tableau/web.py
python dashboard/powerbi/export.py
node tests/check_grid.mjs
python -m pip install -r requirements-preview.txt
python -m playwright install chromium
python preview.py
```

The Power BI export creates `outputs/GateSeven_PowerBI.zip` with both data tables and the [build instructions](dashboard/powerbi/START-HERE.txt). The larger table contains 1,735,776 rows. Load it directly into Power BI Desktop.

## Reference

| Question | Where to look |
|---|---|
| Who owns the decision and how does it change? | [Business brief](docs/BRIEF.md) and [requirements and tests](docs/UAT.md) |
| Where did the data come from? | [Sources, assumptions and data model](docs/SOURCES.md) and [sample records](data/sample) |
| How are the numbers calculated? | [Metric register](METRICS.csv), [snapshots](sql/snapshots.sql), [forecast](src/forecast.py), [pricing](src/pricing.py) and [independent SQL check](sql/verify.sql) |
| How can the dashboard be reproduced in Tableau? | [Authoring kit and verification steps](dashboard/tableau/README.md) |
| How can I explain the decision? | [Walkthrough and model questions](INTERVIEW_QA.md) and [project status](PROJECT_STATUS.md) |
