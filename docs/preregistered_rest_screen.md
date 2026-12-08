# Pre-registration: drop margin picks on the team with less rest (2026-12-07)

Written and committed **before** the test below was run, by the fourth FOOTBALL
MODEL REVIEW (Cooper, 2026-11-29: "I want this hub to assess the model and every
72 hours and update/make fixes/changes however necessary to improve ROI and
profits").

## Why this test

The team model rates clubs from points alone and knows nothing about the
schedule: a club coming off a bye and a club on a short week are priced as if
both had a normal week. Books do adjust for rest. So when one club has several
days less rest than the other, the model leans toward the tired club relative to
the market for a reason that is not information, and the card's edge on that
club's margin is partly the market's rest adjustment read backwards. Same
mechanism as the wind screen (H6), on a different missing input. Rest has not
been tested on team markets here. It is known before kickoff, so there is no
leak: `home_rest` and `away_rest` are in the schedule when it is published.

## Data

`nfl_pick_selection_rungs.csv.gz` from the `pick-selection-experiments`
artifact (run 45043102215), joined on season and clubs to the committed nflverse
schedule (`home_rest`, `away_rest`, days). No credits are spent.

Of 816 regular-season games in 2023-25, every one has both rest values. 179 have
a rest gap of 3 days or more (56, 65 and 58 by season). Only these counts were
read before writing this file; no pick or outcome was.

## The baseline

The card's chain exactly as `run_pick_selection_experiments.card_picks` replays
it (price -160 to +600, edge >= 3.5%, the 15% ceiling, one side per question,
edge strictly above 6%, best rung per question, at most 3 per game). Flat
1-unit stakes, pushes returned, intervals clustered by game.

## H7. Rest screen (one variant, unfitted)

Run the baseline chain, then drop every **margin** pick (`moneyline`, `spread`,
`alternate_spread`) on the club with **3 or more days less rest** than its
opponent. Three days is chosen now as the gap that separates a bye or a short
week from ordinary scheduling noise (1-2 days), and leaves about 60 games a
season.

*Prediction:* the dropped picks lose more per bet than the baseline, and the
screened card beats the baseline in units in each season.

*Diagnostic, decides nothing:* the dropped picks' return, and the return of
margin picks on the better-rested club in the same games.

Nothing is fitted, so 2023, 2024 and 2025 are all out of sample.

## The bar, declared now

The screen only removes picks. It ships to the live card only if the paired
per-game difference in units (screened minus baseline, over every game the
baseline bets) is **not negative in any of 2023, 2024 and 2025** and is
**positive pooled**. If it clears, it is reported as **betting less, which loses
less**. If it fails in any season, nothing ships and the report says so in
those words.

One hypothesis, recorded in the experiment ledger under
`model-review-2026-12-07`. The script is `scripts/run_rest_screen.py`, run by the
`Rest Screen` workflow.
