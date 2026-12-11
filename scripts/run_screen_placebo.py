#!/usr/bin/env python3
"""H8 in docs/preregistered_screen_placebo.md: the wind and rest screens against
random drops of the same number of picks per season.

    PYTHONPATH=src python scripts/run_screen_placebo.py --rungs <nfl_pick_selection_rungs.csv.gz>

Spends no credits. Writes `nfl_screen_placebo.md` and `nfl_screen_placebo.json`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from football_betting_lab.config import OUTPUTS_DIR, RAW_DIR
from football_betting_lab.leagues import DEFAULT_LEAGUE_KEY, league_for
from football_betting_lab.season import schedule_path

SEASONS = (2023, 2024, 2025)
DRAWS = 2000
SEED = 20261210


def _load(name: str):
    path = Path(__file__).with_name(name)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def season_gains(dropped: pd.DataFrame) -> dict[int, float]:
    """Paired gain of dropping these picks = minus their summed profit, per season."""
    return {s: float(-dropped.loc[dropped["season"] == s, "profit"].sum()) for s in SEASONS}


def passes(gains: dict[int, float]) -> bool:
    return all(g >= 0 for g in gains.values()) and sum(gains.values()) > 0


def placebo(baseline: pd.DataFrame, counts: dict[int, int], rng: np.random.Generator) -> dict:
    pooled, passed = [], 0
    by_season = {s: baseline.loc[baseline["season"] == s, "profit"].to_numpy() for s in SEASONS}
    for _ in range(DRAWS):
        gains = {}
        for s in SEASONS:
            pool = by_season[s]
            take = rng.choice(len(pool), size=min(counts[s], len(pool)), replace=False)
            gains[s] = float(-pool[take].sum())
        pooled.append(sum(gains.values()))
        passed += passes(gains)
    pooled = np.array(pooled)
    return {"mean": float(pooled.mean()), "p95": float(np.percentile(pooled, 95)),
            "pass_rate": passed / DRAWS, "pooled": pooled}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--league", default=DEFAULT_LEAGUE_KEY)
    parser.add_argument("--rungs", type=Path, required=True)
    args = parser.parse_args(argv)
    league = league_for(args.league)
    ex = _load("run_pick_selection_experiments.py")
    wind = _load("run_wind_screen.py")
    rest = _load("run_rest_screen.py")

    rungs = pd.read_csv(args.rungs)
    if rungs.empty:
        print("No priced rungs.", file=sys.stderr)
        return 2
    if "implied" not in rungs:
        rungs["implied"] = rungs["odds"].map(ex.american_to_implied)
    schedule = pd.read_csv(schedule_path(league, RAW_DIR))
    keys = list(zip(rungs["season"].astype(int), rungs["home"].astype(str), rungs["away"].astype(str)))
    winds, gaps = wind.wind_by_game(schedule), rest.rest_gap_by_game(schedule)
    rungs["wind"] = [winds.get(k, 0.0) for k in keys]
    rungs["gap"] = [gaps.get(k, 0.0) for k in keys]

    baseline = ex.card_picks(rungs, rungs["model"])
    baseline = baseline.assign(wind=rungs.loc[baseline.index, "wind"], gap=rungs.loc[baseline.index, "gap"])
    staked = baseline[baseline["outcome"].isin(["won", "lost", "push"])]
    screens = {
        "wind (H6)": baseline.drop(wind.screen(baseline, wind.WIND_MPH).index),
        "rest (H7)": baseline.drop(rest.screen(baseline).index),
    }
    rng = np.random.default_rng(SEED)
    results: dict = {"baseline_picks": int(len(staked)), "draws": DRAWS, "seed": SEED, "screens": {}}
    lines = [
        "# Screen placebo (H8, model-review-2026-12-10)",
        "",
        "Pre-registered in `docs/preregistered_screen_placebo.md` before this ran. "
        f"Baseline card: {len(baseline):,} picks. Each screen is compared with {DRAWS:,} random "
        "drops of the same number of baseline picks per season. No credits spent.",
        "",
        "| Screen | Picks dropped | Real pooled gain | Placebo mean | Placebo 95th pct | Real percentile | Placebo draws passing the bar |",
        "|:--|--:|--:|--:|--:|--:|--:|",
    ]
    for name, dropped in screens.items():
        counts = {s: int((dropped["season"] == s).sum()) for s in SEASONS}
        real = season_gains(dropped)
        p = placebo(baseline, counts, rng)
        pct = float((p["pooled"] < sum(real.values())).mean())
        beats = sum(real.values()) >= p["p95"]
        results["screens"][name] = {"dropped": counts, "real_by_season": real,
                                    "real_pooled": sum(real.values()), "placebo_mean": p["mean"],
                                    "placebo_p95": p["p95"], "real_percentile": pct,
                                    "placebo_pass_rate": p["pass_rate"], "beats_p95": bool(beats)}
        lines.append(f"| {name} | {sum(counts.values())} | {sum(real.values()):+.2f} | {p['mean']:+.2f} | "
                     f"{p['p95']:+.2f} | {pct:.1%} | {p['pass_rate']:.1%} |")
    verdicts = [
        f"**{name}:** " + ("at or above the placebo's 95th percentile; its 2026 rescore stays queued."
                           if r["beats_p95"] else
                           "below the placebo's 95th percentile, so it is no better than dropping the "
                           "same number of picks at random. Its 2026 rescore is withdrawn.")
        for name, r in results["screens"].items()
    ]
    lines += ["", *verdicts, "", "Nothing ships from this test."]
    text = "\n".join(lines) + "\n"
    (OUTPUTS_DIR / league.output_name("screen_placebo", ".md")).write_text(text)
    (OUTPUTS_DIR / league.output_name("screen_placebo", ".json")).write_text(
        json.dumps(results, indent=2, default=float) + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
