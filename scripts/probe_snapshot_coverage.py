#!/usr/bin/env python3
"""Diagnostic, decides nothing: which bought snapshots hold team-ladder prices.

    PYTHONPATH=src python scripts/probe_snapshot_coverage.py --cache <historical_prices dir>

Spends no credits and tests no hypothesis. The pick-selection experiments
(NFL #72, H4) found no usable closing team-market quotes; this counts, per
snapshot phase (`card`, `mid`, `close`) and team market, the events, rows and
median lead before kickoff, so a line-movement study is designed on what the
cache actually holds. Writes `nfl_snapshot_coverage.md`.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from football_betting_lab.config import OUTPUTS_DIR
from football_betting_lab.leagues import DEFAULT_LEAGUE_KEY, league_for
from football_betting_lab.reports.card_pricing import MODELLED_TEAM_MARKETS
from football_betting_lab.reports.props_backtest import label_snapshots, load_bought_prices


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--league", default=DEFAULT_LEAGUE_KEY)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args(argv)
    league = league_for(args.league)

    prices = label_snapshots(load_bought_prices(args.cache, league))
    if prices.empty:
        print("No bought prices.")
        return 2
    stamp = pd.to_datetime(prices["snapshot"], format="%Y%m%dT%H%M%SZ", utc=True, errors="coerce")
    kickoff = pd.to_datetime(prices["commence_time"], utc=True, errors="coerce")
    prices["lead_min"] = (kickoff - stamp).dt.total_seconds() / 60

    lines = ["# Bought snapshot coverage by phase and market (diagnostic)", "",
             f"{len(prices):,} price rows over {prices['event_id'].nunique():,} events. No credits spent.", "",
             "| Phase | Events | Rows | Median lead (min) |", "|:--|--:|--:|--:|"]
    for phase, frame in prices.groupby("phase"):
        lines.append(f"| {phase} | {frame['event_id'].nunique():,} | {len(frame):,} | {frame['lead_min'].median():.0f} |")
    team = prices[prices["market"].isin(MODELLED_TEAM_MARKETS)]
    lines += ["", "Team markets the card prices:", "",
              "| Market | card events | mid events | close events |", "|:--|--:|--:|--:|"]
    for market, frame in team.groupby("market"):
        counts = frame.groupby("phase")["event_id"].nunique()
        lines.append(f"| {market} | {counts.get('card', 0):,} | {counts.get('mid', 0):,} | {counts.get('close', 0):,} |")
    text = "\n".join(lines) + "\n"
    (OUTPUTS_DIR / league.output_name("snapshot_coverage", ".md")).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
