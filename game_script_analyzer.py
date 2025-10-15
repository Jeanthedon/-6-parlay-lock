#!/usr/bin/env python3
"""
GAME SCRIPT ANALYZER
Lightweight adjustments based on spread/total to reflect likely game flow.

- Reads optional data/override/game_lines.json:
  {
    "<game_id>": {
      "favorite": "KC",
      "spread": -3.5,   # From favorite's perspective
      "total": 47.5
    }
  }

If no game lines available for a leg, returns neutral adjustments.
"""

from typing import Dict, Tuple, List, Any
import json
import os


class GameScriptAnalyzer:
    def __init__(self, game_lines_path: str = "data/override/game_lines.json"):
        self.game_lines_path = game_lines_path
        self.game_lines: Dict[str, Dict[str, Any]] = {}
        self._load_game_lines()

    def _load_game_lines(self):
        try:
            if os.path.exists(self.game_lines_path):
                with open(self.game_lines_path, 'r') as f:
                    self.game_lines = json.load(f) or {}
            else:
                self.game_lines = {}
        except Exception as e:
            print(f"⚠️  Could not load game lines: {e}")
            self.game_lines = {}

    def analyze(self, game_id: str, team: str, market: str) -> Tuple[float, List[str]]:
        """
        Compute confidence adjustment (%) and flags for given market.

        Returns: (adjustment_percent, reasons)
        """
        if not game_id or game_id not in self.game_lines:
            return 0.0, []

        info = self.game_lines.get(game_id, {})
        favorite = info.get('favorite')
        spread = float(info.get('spread', 0))  # negative means favorite -points
        total = float(info.get('total', 0)) if info.get('total') is not None else 0.0

        # Determine perspective spread for this team
        # If team is favorite, team_spread = spread (negative); else opposite.
        team_spread = spread if team and team == favorite else -spread

        adj = 0.0
        reasons: List[str] = []
        m = (market or '').lower()

        # Basic heuristics – conservative adjustments
        # Rush markets prefer leading/favorite scripts; pass markets prefer trailing/underdog scripts
        if m in ["rush_yards", "rush_attempts", "rush_tds"]:
            if team_spread <= -3.0:
                adj += 2.0
                reasons.append("Favored script benefits rushing (+2%)")
            elif team_spread >= 3.0:
                adj -= 3.0
                reasons.append("Underdog script hurts rushing (-3%)")
            if total >= 50.0:
                adj -= 1.0
                reasons.append("High total leans passing (-1%)")

        elif m in ["pass_yards", "completions", "pass_tds"]:
            if team_spread >= 3.0:
                adj += 2.0
                reasons.append("Trailing script boosts passing (+2%)")
            elif team_spread <= -3.0:
                adj -= 1.0
                reasons.append("Leading script may cap passing (-1%)")
            if total >= 49.5:
                adj += 2.0
                reasons.append("High total supports passing (+2%)")

        elif m in ["receptions", "rec_yards", "rec_tds"]:
            if team_spread >= 3.0:
                adj += 1.0
                reasons.append("Underdog volume bump (+1%)")
            if total >= 50.0:
                adj += 2.0
                reasons.append("High total boosts receiving (+2%)")

        # Clamp small range
        adj = max(-5.0, min(5.0, adj))
        return adj, reasons


if __name__ == "__main__":
    gsa = GameScriptAnalyzer()
    print(gsa.analyze("KC@DET-20251012", "KC", "rush_yards"))
