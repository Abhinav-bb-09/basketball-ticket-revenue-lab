# Interview notes

Only the game dates and opponents come from real schedules. All ticketing recommendations are conditional on a simulation.

**Why separate tickets and scans?** Transactions determine revenue. A refunded ticket should earn no revenue, a paid no-show still earns revenue, and two scans of the same ticket count once toward attendance. Joining raw scans directly to prices duplicates money.

**How did the model avoid seeing future sales?** All sections of a game stayed together. Historical games had ended before the earliest forecast date in each later block. Candidate selection used validation games only.

**Why hold even when a promotion looks positive?** In game 55 section 102, the 10% offer breaks the price floor. Full-price outreach gains $159.30 at assumed response but loses $10.35 under half response. The conservative policy holds.

**Does a reduced error prove the campaign works?** No. Sales prediction and willingness to respond to a campaign are different questions. A controlled pilot is required.

**How can you audit the dashboard?** Each game and section is keyed in outputs/section_replay.csv. In the simulator compare the three default rows in outputs/scenarios.csv. Check pricing formulae independently against sql/verify.sql. Only the chosen row may contribute to a game’s gain.
