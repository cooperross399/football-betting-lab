# Pre-registration: are the near-miss screens better than dropping picks at random? (2026-12-10)

Written and committed **before** the test below was run, by the fifth FOOTBALL
MODEL REVIEW (Cooper, 2026-11-29: "I want this hub to assess the model and every
72 hours and update/make fixes/changes however necessary to improve ROI and
profits").

## Why this test

Two screens narrowly failed their bars: the wind screen (H6, NFL #76, pooled
+6.36u over 669 games, 2025 -9.18u) and the rest screen (H7, NFL #78, pooled
+11.91u, 2025 -0.53u). Both are queued for a rescore on the 2026 forward ledger.
But the baseline card loses about 5% a bet, so dropping **any** picks, chosen
for no reason, is expected to gain units. Before either screen spends more
attention, it should beat that. This also measures how often the routine's own
bar ("not negative in any season, positive pooled") is passed by chance.

## Data and baseline

The same as H6 and H7: `nfl_pick_selection_rungs.csv.gz` (run 45043102215), the
card's chain via `run_pick_selection_experiments.card_picks`, nflverse wind and
rest from the committed schedule, flat 1-unit stakes. No credits are spent.

## H8. Placebo for the wind and rest screens

For each screen, compute its real pooled paired gain (screened minus baseline,
in units) and the number of baseline picks it drops. Then draw 2,000 random
subsets of the baseline's picks **of the same size, with the same number per
season**, uniformly and without replacement (seed 20261210), drop each, and
record its pooled gain and whether it passes the routine's bar.

*Prediction:* each real screen's pooled gain sits at or above the 95th
percentile of its placebo distribution. If it does not, the screen is no better
than dropping the same number of picks at random, and its 2026 rescore is
withdrawn from the backlog.

*Also reported:* the share of placebo draws that pass the bar, which is the
bar's false-pass rate at that drop size.

Nothing ships from this test either way; it only decides whether the two
rescores stay queued. One hypothesis, recorded under `model-review-2026-12-10`.
The script is `scripts/run_screen_placebo.py`, run by the `Screen Placebo`
workflow.
