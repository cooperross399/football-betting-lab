# Pre-registration: drop over picks in windy games (2026-12-04)

Written and committed **before** the test below was run, by the third FOOTBALL
MODEL REVIEW (Cooper, 2026-11-29: "I want this hub to assess the model and every
72 hours and update/make fixes/changes however necessary to improve ROI and
profits").

## Why this test

The team model knows nothing about weather: its ratings and score shape are
fitted from points alone. Books do price wind, and they lower totals for it. So
in a windy game the model sits above the market on every over rung for a reason
that is not information, and the card's edge on an over there is, at least in
part, the market's weather adjustment read backwards. That is the same failure
the NFL market-disagreement guard (#64) exists for, and it is new information
for this model rather than a reweighting of it. Weather has not been tested on
team markets here; the earlier weather note (`CLAUDE.md`) concerned player
props.

## Data

`nfl_pick_selection_rungs.csv.gz` from the `pick-selection-experiments`
artifact (run 45043102215): every priced 2023-25 card-time ladder rung with its
season, week, clubs, model probability, best price and outcome. Wind comes from
the committed nflverse schedule (`data/raw/nfl/schedules/games.csv`, column
`wind`, mph), joined on season and clubs. No credits are spent.

**Known leak, stated now.** nflverse records the wind observed at the game, not
the forecast the card could have read hours earlier. Forecasts at that range
are close to the observation, and the leak favours the screen. If the screen
fails anyway the null is the stronger for it; if it passes, the live card needs
a forecast source, and the forward ledger must confirm it before any claim.

Of 816 regular-season games in 2023-25, nflverse has a wind reading for 500
(domes and closed roofs are blank, and a blank counts as calm). 102 had wind of
12 mph or more (32, 36 and 34 by season), 46 had 15 or more. Only the counts in
this paragraph were read before writing this file; no pick or outcome was.

## The baseline

The card's chain exactly as `run_pick_selection_experiments.card_picks` replays
it (price -160 to +600, edge >= 3.5%, the 15% ceiling, one side per question,
edge strictly above 6%, best rung per question, at most 3 per game). Flat
1-unit stakes, pushes returned, intervals clustered by game.

## H6. Wind screen (one variant, unfitted)

Run the baseline chain, then drop every pick on an **over** (the over side of
`total_points` and `alternate_total_points`, and `home_over` or `away_over` on
`team_total` and `alternate_team_total`) in a game with nflverse wind of **12
mph or more**. Twelve is chosen now, before any pick is seen, as the lowest
round threshold that leaves about thirty windy games a season; 15 would leave
twelve to nineteen.

*Prediction:* the dropped picks lose more per bet than the baseline, and the
screened card beats the baseline in units in each season.

*Diagnostic, decides nothing:* the same screen at 15 mph.

Nothing is fitted, so 2023, 2024 and 2025 are all out of sample.

## The bar, declared now

The screen only removes picks. It ships only if the paired per-game difference
in units (screened minus baseline, over every game the baseline bets) is **not
negative in any of 2023, 2024 and 2025** and is **positive pooled**. If it
clears, it is reported as **betting less, which loses less**, and it reaches the
live card only once a forecast source is wired, which is a separate change. If
it fails in any season, nothing ships and the report says so in those words.

One hypothesis, recorded in the experiment ledger under
`model-review-2026-12-04`. The script is `scripts/run_wind_screen.py`, run by
the `Wind Screen` workflow.
