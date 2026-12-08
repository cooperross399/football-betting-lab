#!/usr/bin/env python3
"""H7 in docs/preregistered_rest_screen.md: drop margin picks on the club with
3 or more days less rest than its opponent.

    PYTHONPATH=src python scripts/run_rest_screen.py --rungs <nfl_pick_selection_rungs.csv.gz>

Spends no credits. Replays the card's chain with
`run_pick_selection_experiments.card_picks`, joins nflverse rest days on season
and clubs, and compares the screened card with the baseline per season, paired
by game. Writes `nfl_rest_screen.md` and `nfl_rest_screen.json`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

from football_betting_lab.config import OUTPUTS_DIR, RAW_DIR
from football_betting_lab.leagues import DEFAULT_LEAGUE_KEY, league_for
from football_betting_lab.season import schedule_path

SEASONS = (2023, 2024, 2025)
REST_GAP = 3
MARGIN_MARKETS = {"moneyline", "spread", "alternate_spread"}


def _experiments():
    path = Path(__file__).with_name("run_pick_selection_experiments.py")
    spec = importlib.util.spec_from_file_location("run_pick_selection_experiments", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rest_gap_by_game(schedule: pd.DataFrame) -> dict:
    """(season, home, away) -> home_rest - away_rest in days (0 when unknown)."""
    regular = schedule[schedule["game_type"] == "REG"]
    out = {}
    for r in regular.itertuples():
        gap = r.home_rest - r.away_rest
        out[(int(r.season), str(r.home_team), str(r.away_team))] = 0.0 if pd.isna(gap) else float(gap)
    return out


def on_tired_club(picks: pd.DataFrame) -> pd.Series:
    """A margin pick backing the club with REST_GAP or more days less rest."""
    margin = picks["market"].isin(MARGIN_MARKETS)
    side = picks["selection"].astype(str)
    return margin & (
        ((side == "home") & (picks["gap"] <= -REST_GAP))
        | ((side == "away") & (picks["gap"] >= REST_GAP))
    )


def on_rested_club(picks: pd.DataFrame) -> pd.Series:
    margin = picks["market"].isin(MARGIN_MARKETS)
    side = picks["selection"].astype(str)
    return margin & (
        ((side == "home") & (picks["gap"] >= REST_GAP))
        | ((side == "away") & (picks["gap"] <= -REST_GAP))
    )


def screen(picks: pd.DataFrame) -> pd.DataFrame:
    return picks[~on_tired_club(picks)]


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
    gaps = rest_gap_by_game(pd.read_csv(schedule_path(league, RAW_DIR)))
    keys = list(zip(rungs["season"].astype(int), rungs["home"].astype(str), rungs["away"].astype(str)))
    rungs["gap"] = [gaps.get(k) for k in keys]
    unmatched = int(rungs["gap"].isna().sum())
    rungs["gap"] = rungs["gap"].fillna(0.0)

    baseline = ex.card_picks(rungs, rungs["model"])
    baseline = baseline.assign(gap=rungs.loc[baseline.index, "gap"])
    screened = screen(baseline)
    dropped = baseline.drop(screened.index)
    rested = baseline[on_rested_club(baseline)]

    results: dict = {
        "rungs": int(len(rungs)),
        "games": int(rungs["event_id"].nunique()),
        "rungs_without_schedule_match": unmatched,
        "rest_gap_games": int(rungs.loc[rungs["gap"].abs() >= REST_GAP, "event_id"].nunique()),
        "baseline": ex.roi_interval(baseline),
        "screened": ex.roi_interval(screened),
        "dropped": ex.roi_interval(dropped),
        "diagnostic_rested_side": ex.roi_interval(rested),
        "seasons": {},
    }
    for season in SEASONS:
        b = baseline[baseline["season"] == season]
        s = screened[screened["season"] == season]
        games = sorted(set(b["event_id"]))
        results["seasons"][str(season)] = {
            "baseline": ex.roi_interval(b),
            "screened": ex.roi_interval(s),
            "dropped": ex.roi_interval(dropped[dropped["season"] == season]),
            "paired": ex.paired_difference(s, b, games),
        }
    results["paired_pooled"] = ex.paired_difference(
        screened, baseline, sorted(set(baseline["event_id"]))
    )
    by_season = [results["seasons"][str(s)]["paired"]["units"] for s in SEASONS]
    results["clears_bar"] = bool(all(u >= 0 for u in by_season) and results["paired_pooled"]["units"] > 0)

    lines = [
        "# Rest screen (H7, model-review-2026-12-07)",
        "",
        "Pre-registered in `docs/preregistered_rest_screen.md` before this ran. "
        f"{results['rungs']:,} priced 2023-25 card-time ladder rungs over {results['games']:,} games; "
        f"{results['rest_gap_games']} games had a rest gap of {REST_GAP}+ days "
        f"({unmatched:,} rungs had no schedule match and count as level). No credits spent.",
        "",
        "| | Bets | Games | Units | ROI | 95% (by game) |",
        "|:--|--:|--:|--:|--:|:--|",
        "| Baseline card " + ex.fmt(results["baseline"]),
        f"| Screened (no margin picks on the club {REST_GAP}+ days less rested) " + ex.fmt(results["screened"]),
        "| Dropped by the screen " + ex.fmt(results["dropped"]),
        "| Diagnostic: margin picks on the better-rested club " + ex.fmt(results["diagnostic_rested_side"]),
        "",
        "| Season | Dropped | Paired units (screened - baseline) | 95% per game |",
        "|:--|:--|--:|:--|",
    ]
    for season in SEASONS:
        row = results["seasons"][str(season)]
        d, p = row["dropped"], row["paired"]
        dropped_text = f"{d['units']:+.2f}u over {d['bets']} bets" if d["bets"] else "no bets"
        lines.append(f"| {season} | {dropped_text} | {p['units']:+.2f} over {p['games']} games | "
                     f"{p['low']:+.3f} to {p['high']:+.3f} |")
    p = results["paired_pooled"]
    lines += [
        "",
        f"Pooled paired difference: {p['units']:+.2f} units over {p['games']} games, "
        f"{p['low']:+.3f} to {p['high']:+.3f} per game.",
        "",
        "**Verdict:** "
        + ("clears the pre-registered bar (not negative in any season, positive pooled). It removes "
           "picks, so this is betting less, which loses less."
           if results["clears_bar"] else "does not clear the pre-registered bar. Nothing ships."),
    ]
    text = "\n".join(lines) + "\n"
    (OUTPUTS_DIR / league.output_name("rest_screen", ".md")).write_text(text)
    (OUTPUTS_DIR / league.output_name("rest_screen", ".json")).write_text(
        json.dumps(results, indent=2, default=float) + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
