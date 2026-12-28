# Tableau authoring kit

**Published December 28, 2026** · [Live workbook](https://public.tableau.com/app/profile/abhinav.sharma2541/viz/GateSevenBasketballTicketRevenueLab/GateSevenTicketstrategy)

For the published version use the [web authoring instructions](#web-authoring-checkpoint). It uses three independent sources and separate tab controls. The full-grid Desktop design below is an optional alternative. The HTML dashboard is the working reference for linked selections and finer sliders. All commercial data are synthetic.

Run `python build.py`, then `python dashboard/tableau/extracts.py`. Open the resulting CSVs as **separate data sources** using the text file connector. They are also bundled in the delivery ZIP. No physical joins. Use Tableau Desktop with Public publishing support where available. The optional `--hyper` code needs the local Hyper service and has not been run successfully in this environment.

## Optional Desktop design and bindings

| File | Row grain | Use |
|---|---|---|
| section_replay.csv | One game and section | ALL financial totals, actions and KPIs at defaults |
| map_marks.csv | One vertex of one section in one game | Polygon rendering only, never sum the repeated values |
| pace.csv | One game at one booking cutoff | Cumulative paid and peer average, never add dates |
| offers.csv | One game, section, discount, response and action | Interactive comparisons only, filter parameters first |

Verify 672, 28,224, 168 and 1,735,776 rows respectively. Do not open the full offers file in a spreadsheet with a lower row limit. Use the URL-free CSV sources directly. Set game_id, section, vertex, days_left, response_pct and off_pct to whole numbers. Treat identifiers as dimensions. Parse chosen as Boolean and date as an ISO date. Tableau may prettify field names on import. Match calculations to actual field names.

## Optional Desktop controls

Create shared integer parameters named Game (55–82, initial 74), Block (101–112 and 201–212, initial 211), Markdown (0–20 by one, initial 10), Response (0–200 by five, initial 100). In each source create a Boolean filter for its views. Set it to true. Do not apply the selected section filter to the full arena or to the full-game KPIs.

```
Game filter       [game_id] = [Game]
Section filter    [game_id] = [Game] AND [section] = [Block]
Offer filter      [game_id] = [Game] AND [section] = [Block]
                  AND [off_pct] = [Markdown] AND [response_pct] = [Response]
```

### 1. Executive overview

Use section_replay with Game filter for the hero and totals. Add game_id, opponent and date as discrete dimensions to a separate ranking sheet with no game filter. Sort descending on estimated unsold, show modeled gain, and create a parameter action on selection that writes the source game_id to Game. Show date and opponent in the title. A user can choose a game from the ranking or parameter.

```
Booked revenue      SUM([net_sales])
Paid sell-through   IF SUM([capacity])-SUM([comps])>0 THEN
                     SUM([paid])/(SUM([capacity])-SUM([comps])) END
Open seats          SUM([remaining])
Projected gain      SUM([base])
Estimated unsold    SUM([capacity])-SUM([comps])-SUM([expected_paid])
Average paid        IF SUM([paid])>0 THEN SUM([net_sales])/SUM([paid]) END
Revenue per seat    IF SUM([capacity])-SUM([comps])>0 THEN
                     SUM([net_sales])/(SUM([capacity])-SUM([comps])) END
```

Draw the pace sheet from pace.csv with Game filter. Use days_left discrete descending 42 to 7. Plot Measure Values for paid and peer_mean, line marks, Measure Names on color. Show peers and cutoff in the tooltip. On a separate section_replay sheet, add Game filter to context, rank sections by SUM(base) descending with section ascending for ties. Use INDEX()=1 across sections to show the leading test. Always label these as the fixed 10% discount and 100% response defaults.

### 2. Section explorer

Use map_marks and Game filter. Place AVG(x) on Columns and AVG(y) on Rows. Set axes from 0–600 and 0–400. Y has already been inverted. Use Polygon marks, section on Detail and discrete vertex ascending on Path. Fit to a 3:2 area. Hide gridlines and headers. Color by MIN(paid)/(MIN(capacity)-MIN(comps)) or ATTR(action). Use MIN or ATTR for all mark details. Label with a separate text sheet at AVG(label_x), AVG(label_y) using the same fixed axes, or use the section table and tooltip. Do not place a floating layer over the click targets.

Add a select parameter action from section to Block. Set clearing to keep the current value. Bind the detail sheet from section_replay to Section filter. Show list and floor prices, remaining, gross, pace, average paid and recommendation. A separate table using Game filter should show all 24 sections. Add a navigation button to the simulator.

### 3. Pricing simulator

Use offers with Offer filter. Require exactly three rows. Put action on Rows and ATTR(policy), MIN(ask), MIN(orders), MIN(net), MIN(gain), MIN(need) on the comparison sheet. Highlight ATTR(chosen). Duplicate it for a recommendation sheet and add chosen = true. Use the same filter for half, base and 1.5× response comparisons with downside, gain and upside. For the discount break-even view filter action to Discount, plot MIN(orders) against MIN(remaining), with a reference at MIN(gross)+MIN(need). The decision engine is precomputed for each parameter combination so the workbook uses the exact tested policy. An offer below the floor is visible but cannot win.

## Suggested Desktop layout and checks

Use a 1280 × 920 desktop canvas, 32 px margins, 16 px gutters, a 64 px header and a tiled grid. Use deep navy #092A39, mint #83F0CB, teal #007765, amber #F2B46F and paper #F1F5F5. Add text status, a visible simulation disclosure, D−7 context, reset via Revert and page navigation. Create a vertical phone layout. Keep workbook filters and data sources clear of confidential data.

1. At Game 74 check $1,077,081, 10,069 paid of 15,084 sellable, 5,015 open and a conditional $28,690.28 gain across independent sections.
2. Select 211. Confirm 482 paid and 292 open. At 10 and 100, the recommendation must be Discount, $71.10, 25 extra orders required, 265 forecast and $1,991.16 base gain.
3. Set response to zero and verify Hold. At markdown 20 the discount must show Below floor. Revert.
4. Game 55, section 102 should hold. Verify the overview is unaffected by changes in the simulator. Check the three original browser screenshots against the Tableau layout.
5. After authorization and account sign-in, publish only the reviewed public-safe workbook and confirm the public link opens while signed out. Cross-link GitHub and Tableau after verification. Keep the GitHub URL private until repository release.

## Web authoring checkpoint

The first public release includes the game ranking, summary metrics and section table. Selecting the Los Angeles game on Jan 26 updated the public detail table. Revert restored March 1 against Milwaukee. The verification used a signed-in Tableau browser.

To regenerate the two additional web inputs, run the core build and extract commands above, then run the following from the repository root.

```bash
python dashboard/tableau/web.py
```

Keep each CSV as its own source. The public overview uses section_replay. Arena uses bowl.csv and Pricing uses pilot.csv. Enable Show sheets as tabs and keep the overview first. Each tab retains its own selection. Do not sum amounts across polygon vertices or across alternative offers.

### Published arena

1. Load bowl.csv. Use the Matchup filter, choose Mar 01 / MIL, show a single-value list and disable the All option. The file contains 28,224 rows, with 42 vertices per section for 28 games and 24 sections.
2. Set Marks to Polygon, Columns to AVG(X), Rows to AVG(Y), Path to Point Order in ascending text order, Detail to Block and Color to AVG(Paid Pct). Point Order uses leading zeroes. Coordinates already have the correct Y direction. Use Entire View, hide both axis headers and set Blue-Teal to a fixed range from 0 to 100.
3. Add Inventory, Pace and Decision to Detail. Keep the visible label for simulated sales seven days before tipoff and explain that the geometry is illustrative. Each game should have 1,008 vertices. The Section 211 hover on Mar 01 / MIL showed 292 open seats and $1,991.16 modeled gain. Check that switching to Jan 14 / UTA changes the values. Keep one game selected.
4. Confirm the game selector, top and bottom of the arena, tooltip and color scale remain visible after publishing. The published map and Section 211 tooltip were checked in the public viewer.

### Published pricing comparison

1. Load pilot.csv separately. Use single-value dropdowns for Matchup and Block, plus a single-value list for Markdown. Hide All in each filter. Set Mar 01 / MIL, Sec 211, 10% off. The five markdowns run from 0% through 20% in steps of five points.
2. Rename Response Scale to Response. Put Response, Strategy, Decision, Orders Open and Breakeven on Rows. Use MIN(Gain Usd) on Columns and show mark labels. Choose Entire View. Each selection has 15 rows, with three alternatives per response assumption. Never sum across alternatives or response groups.
3. For color use `IF [Decision] = "PICK" THEN "Recommended" ELSE "Alternative" END`. Apply teal #00776B and slate #9CADBB respectively. Hide the generated legend title. Retain the text decision so a zero-length Hold bar is still identifiable.
4. Add MIN of Price Usd, Net Usd, Downside Usd and Upside Usd to Detail. Use two decimals for these measures and Gain Usd. Show the action, policy, price, orders, break-even volume, projected cash and scenario gains in the tooltip. Explain that 100% uses the original assumed response and 000% means no extra demand.
5. Rebuild and check the 50,400 records with web.py. The 28 games × 24 sections × 5 markdowns × 5 response settings give 16,800 scenarios with exactly one PICK per three actions. Automated checks cover all rows. Browser checks cover the examples below.

| Case | Expected behavior |
| --- | --- |
| Mar 01 / MIL, Sec 211, 10% off | Hold at zero response. Promote at half response. At base response, the $71.10 discount needs 25 additional orders and projects 265 of 292 orders, $18,320.46 net and $1,991.16 gain. |
| Same game and section, 20% off | At base response a $63.20 offer fails the $67 floor. Promote wins even though the discount projects $1,613.74 gain. |
| Dec 26 / PHI, Sec 102, 10% off | The discount fails the floor and Hold wins at base response. |

The three published views were checked in the signed-in public viewer. The overview was also checked signed out before the two tabs were added. The arena is illustrative. Use the same matchup manually on each tab. The web version has no cross-tab filter action or continuous response slider.
