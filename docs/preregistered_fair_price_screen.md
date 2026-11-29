# Pre-registration: keep only picks priced at or better than the market's fair line (2026-11-29)

Written and committed **before** the test below was run, by the first
FOOTBALL MODEL REVIEW (Cooper, 2026-11-29: "I want this hub to assess the model
and every 72 hours and update/make fixes/changes however necessary to improve
ROI and profits").

## Why this test, and not another reweighting

`docs/preregistered_pick_selection.md` (NFL #72) found the team model's weight
is **0.000** beside the devigged market on 224,258 card-time ladder rungs. If
the model carries nothing the price does not, a card pick's expected return is
set by the price alone: roughly `fair / implied - 1`, where `fair` is the
market's devigged probability of the picked side. Picks bought at a price worse
than fair pay the vig on a coin flip; picks at or better than fair do not. That
is information the card has at selection time (every book's two-sided quote on
the rung) and does not use. It is a property of the price, not a refit of the
model, so it is not one of the tests already run.

The live record points the same way and is **not** the evidence here: since the
current rules took effect (2026-10-11), the NFL card's 172 graded picks over 86
games won 30.4% of the time against an average implied 37.0% (tracker,
2026-11-29). That is monitoring, not a test.

## Data

`nfl_pick_selection_rungs.csv.gz` from the `pick-selection-experiments`
artifact (run 45043102215): every priced 2023-25 card-time ladder rung with its
model probability, its devigged fair probability at card time (`fair_card`, the
median over books of each book's proportionally devigged two-sided
probability), its best price and its outcome. No credits are spent.

## The baseline

The card's current chain exactly as `run_pick_selection_experiments.card_picks`
replays it (price -160 to +600, edge >= 3.5%, ceiling drop above 15%, one side
per question, edge strictly above 6%, best rung per question, at most 3 per
game). Flat 1-unit stakes, pushes returned, intervals clustered by game.

## H5. Fair-price screen (one variant, unfitted)

Run the baseline chain, then keep a pick only if its price's implied
probability is **at or below** `fair_card` for that rung. A pick whose rung has
no `fair_card` (no book quoted both sides) is **dropped**: the screen cannot
vouch for it.

*Prediction:* the kept picks return more per bet than the dropped ones, and the
screened card beats the baseline in units in each season.

Nothing is fitted, so 2023, 2024 and 2025 are all out of sample.

*Diagnostic, decides nothing:* the same screen with no model at all (every rung
with implied <= fair_card, best rung per question, at most 3 per game), to show
how much of any difference is the price rather than the model.

## The bar, declared now

The screen only removes picks. It ships to the live card only if the paired
per-game difference in units (screened minus baseline, over every game either
could bet) is **not negative in any of 2023, 2024 and 2025** and is positive
pooled. If it clears, it is reported as **betting less, which loses less**
unless the screened card's own interval excludes zero on the winning side,
which would be the first such result in this lab. If it fails in any season,
nothing ships and the report says so in those words.

One hypothesis, recorded in the experiment ledger under
`model-review-2026-11-29`.
