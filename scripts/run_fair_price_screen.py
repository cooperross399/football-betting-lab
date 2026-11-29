#!/usr/bin/env python3
"""H5 in docs/preregistered_fair_price_screen.md: keep only card picks priced at
or better than the market's devigged fair probability.

    PYTHONPATH=src python scripts/run_fair_price_screen.py --rungs <nfl_pick_selection_rungs.csv.gz>

Spends no credits. Reads the rungs file `run_pick_selection_experiments.py`
wrote (kept in the `pick-selection-experiments` artifact), replays the card's
chain with that script's own `card_picks`, and compares the screened card with
the baseline per season, paired by game.

Writes `nfl_fair_price_screen.md` and `nfl_fair_price_screen.json`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

from football_betting_lab.config import MAX_DEFAULT_JUICE, MAX_DEFAULT_PRICE, OUTPUTS_DIR
from football_betting_lab.leagues import DEFAULT_LEAGUE_KEY, league_for
from football_betting_lab.reports.gameday_card import best_rung_per_question, cap_per_game

SEASONS = (2023, 2024, 2025)


def _experiments():
    """The pick-selection script, loaded by path so its replay is reused, not copied."""
    path = Path(__file__).with_name("run_pick_selection_experiments.py")
    spec = importlib.util.spec_from_file_location("run_pick_selection_experiments", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def screen(picks: pd.DataFrame) -> pd.DataFrame:
    """Keep a pick only when its implied probability is at or below `fair_card`.

    A pick with no `fair_card` is dropped: nothing vouches for its price.
    """
    return picks[picks["fair_card"].notna() & (picks["implied"] <= picks["fair_card"])]


def blind(rungs: pd.DataFrame) -> pd.DataFrame:
    """Diagnostic: the same screen with no model, best rung per question, 3 per game."""
    frame = rungs.dropna(subset=["fair_card"])
    frame = frame[(frame["odds"] >= MAX_DEFAULT_JUICE) & (frame["odds"] <= MAX_DEFAULT_PRICE)]
    frame = frame.assign(edge=frame["fair_card"] - frame["implied"])
    frame = frame[frame["edge"] >= 0]
    picks = [
        {"game": r.event_id, "market": r.market, "selection": r.selection, "line": r.line,
         "odds": r.odds, "edge": r.edge, "_index": r.Index}
        for r in frame.itertuples()
    ]
    picks, _ = best_rung_per_question(picks)
    picks, _ = cap_per_game(picks)
    return frame.loc[[p["_index"] for p in picks]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--league", default=DEFAULT_LEAGUE_KEY)
    parser.add_argument("--rungs", type=Path, required=True)
    args = parser.parse_args(argv)
    league = league_for(args.league)
    ex = _experiments()

    rungs = pd.read_csv(args.rungs)
    if rungs.empty:
        print("No priced rungs.", file=sys.stderr)
        return 2
    if "implied" not in rungs:
        rungs["implied"] = rungs["odds"].map(ex.american_to_implied)

    baseline = ex.card_picks(rungs, rungs["model"])
    screened = screen(baseline)
    dropped = baseline.drop(screened.index)
    no_model = blind(rungs)

    results: dict = {
        "rungs": int(len(rungs)),
        "games": int(rungs["event_id"].nunique()),
        "baseline": ex.roi_interval(baseline),
        "screened": ex.roi_interval(screened),
        "dropped": ex.roi_interval(dropped),
        "dropped_no_fair": int(baseline["fair_card"].isna().sum()),
        "blind_diagnostic": ex.roi_interval(no_model),
        "seasons": {},
    }
    for season in SEASONS:
        b = baseline[baseline["season"] == season]
        s = screened[screened["season"] == season]
        games = sorted(set(b["event_id"]) | set(s["event_id"]))
        results["seasons"][str(season)] = {
            "baseline": ex.roi_interval(b),
            "screened": ex.roi_interval(s),
            "blind_diagnostic": ex.roi_interval(no_model[no_model["season"] == season]),
            "paired": ex.paired_difference(s, b, games),
        }
    pooled_games = sorted(set(baseline["event_id"]))
    results["paired_pooled"] = ex.paired_difference(screened, baseline, pooled_games)

    by_season = [results["seasons"][str(s)]["paired"]["units"] for s in SEASONS]
    clears = all(u >= 0 for u in by_season) and results["paired_pooled"]["units"] > 0
    results["clears_bar"] = bool(clears)

    lines = [
        "# Fair-price screen (H5, model-review-2026-11-29)",
        "",
        "Pre-registered in `docs/preregistered_fair_price_screen.md` before this ran. "
        f"{results['rungs']:,} priced 2023-25 card-time ladder rungs over "
        f"{results['games']:,} games; no credits spent.",
        "",
        "| | Bets | Games | Units | ROI | 95% (by game) |",
        "|:--|--:|--:|--:|--:|:--|",
        "| Baseline card " + ex.fmt(results["baseline"]),
        "| Screened (price at or better than fair) " + ex.fmt(results["screened"]),
        "| Dropped by the screen " + ex.fmt(results["dropped"]),
        "| Diagnostic: screen with no model " + ex.fmt(results["blind_diagnostic"]),
        "",
        f"{results['dropped_no_fair']:,} baseline picks had no two-sided fair price and were dropped.",
        "",
        "| Season | Baseline | Screened | Paired units (screened - baseline) | 95% per game |",
        "|:--|:--|:--|--:|:--|",
    ]
    for season in SEASONS:
        row = results["seasons"][str(season)]
        b, s, p = row["baseline"], row["screened"], row["paired"]
        def short(x):
            return f"{x['roi']:+.1%} over {x['bets']:,}" if x["bets"] else "no bets"
        lines.append(
            f"| {season} | {short(b)} | {short(s)} | {p['units']:+.2f} over {p['games']} games | "
            f"{p['low']:+.3f} to {p['high']:+.3f} |"
        )
    p = results["paired_pooled"]
    lines += [
        "",
        f"Pooled paired difference: {p['units']:+.2f} units over {p['games']} games, "
        f"{p['low']:+.3f} to {p['high']:+.3f} per game.",
        "",
        "**Verdict:** "
        + (
            "clears the pre-registered bar (not negative in any season, positive pooled). "
            "It removes picks, so unless the screened card's own interval excludes zero "
            "on the winning side this is betting less, which loses less, not an edge."
            if clears
            else "does not clear the pre-registered bar. Nothing ships."
        ),
    ]
    text = "\n".join(lines) + "\n"
    (OUTPUTS_DIR / league.output_name("fair_price_screen", ".md")).write_text(text)
    (OUTPUTS_DIR / league.output_name("fair_price_screen", ".json")).write_text(
        json.dumps(results, indent=2, default=float) + "\n"
    )
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
