# Fair-price screen (H5, model-review-2026-11-29)

Pre-registered in `docs/preregistered_fair_price_screen.md` before this ran. 371,315 priced 2023-25 card-time ladder rungs over 814 games; no credits spent. Run: Fair Price Screen 46321434419 (rungs from Pick Selection Experiments 45043102215).

| | Bets | Games | Units | ROI | 95% (by game) |
|:--|--:|--:|--:|--:|:--|
| Baseline card | 1,282 | 668 | -66.85 | -5.2% | -13.8% to +3.4% |
| Screened (price at or better than fair) | 517 | 421 | -17.86 | -3.5% | -17.6% to +10.7% |
| Dropped by the screen | 765 | 518 | -48.99 | -6.4% | -16.1% to +3.3% |
| Diagnostic: screen with no model | 2,205 | 814 | -169.94 | -7.7% | -16.6% to +1.2% |

0 baseline picks had no two-sided fair price and were dropped.

| Season | Baseline | Screened | Paired units (screened - baseline) | 95% per game |
|:--|:--|:--|--:|:--|
| 2023 | -4.4% over 432 | -11.9% over 181 | -2.69 over 227 games | -0.188 to +0.164 |
| 2024 | -2.7% over 417 | +4.0% over 149 | +17.05 over 219 games | -0.130 to +0.285 |
| 2025 | -8.5% over 433 | -1.2% over 187 | +34.63 over 223 games | -0.037 to +0.348 |

Pooled paired difference: +48.99 units over 669 games, -0.038 to +0.184 per game.

**Verdict:** does not clear the pre-registered bar. Nothing ships. The screen was negative in 2023 (-2.69u), and the bar required it to be non-negative in every season. Pooled it saved 48.99 units over 669 games, but that interval includes zero, and the screened card is still negative (-3.5% over 517 bets): no demonstrated edge, and at best betting less, which loses less.

Read with the diagnostic: the screen with no model at all is -7.7% over 2,205 bets, so whatever the screen keeps is not free money at the fair price either. Proportional devigging overstates a longshot's fair probability, which plausibly explains why buying "at fair" still loses.

Not re-testable on 2023-25. The same rule, unchanged, can be scored on the 2026 forward ledger once the season has settled, which is a sample it has never seen.
