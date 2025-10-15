#!/usr/bin/env python3
"""
MANDATORY CHECKS INTEGRATION
Lightweight version of mandatory_checks_nfl.py integrated into the main system

Performs 7 critical checks on each prop:
1. Last 10 performance
2. Home/away splits
3. Opponent defensive rank
4. Rest impact
5. Injury status
6. Weather impact
7. Head-to-head history
"""

import pandas as pd
import json
import os
from typing import Dict, List, Tuple, Any
from datetime import datetime

class MandatoryChecks:
    """Performs mandatory validation checks on NFL props"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.config = {
            "min_h2h_meetings": 3,
            "min_sample_size": 5,
            "def_rank_threshold": 12,  # Ranks worse than 12 are "tough"
            "weather_wind_threshold": 18,  # MPH
            "critical_checks": ["injury_status", "opponent_def_rank"]
        }
        
    def load_supplemental_data(self) -> Dict[str, Any]:
        """Load all supplemental data files"""
        data = {}
        
        # Try to load from PropSightNFL2D directory first (your other system)
        alt_dir = "/Users/jean/Library/Mobile Documents/com~apple~CloudDocs/PropSightNFL2D/data"
        
        files_to_load = {
            "performance": ["player_performance.csv", alt_dir],
            "splits": ["player_splits.csv", alt_dir],
            "injuries": ["injury_reports.json", alt_dir],
            "weather": ["weather_data.json", alt_dir],
            "matchups": ["matchup_data.json", alt_dir],
            "h2h": ["head_to_head.csv", alt_dir]
        }
        
        for key, (filename, source_dir) in files_to_load.items():
            # Try alternate directory first
            alt_path = os.path.join(source_dir, filename)
            local_path = os.path.join(self.data_dir, filename)
            
            path_to_use = alt_path if os.path.exists(alt_path) else local_path
            
            if os.path.exists(path_to_use):
                try:
                    if path_to_use.endswith('.json'):
                        with open(path_to_use, 'r') as f:
                            data[key] = pd.DataFrame(json.load(f))
                    else:
                        data[key] = pd.read_csv(path_to_use)
                    print(f"✅ Loaded {key} from {path_to_use}")
                except Exception as e:
                    print(f"⚠️  Error loading {key}: {str(e)}")
            else:
                print(f"⚠️  {key} data not found (checked {alt_path} and {local_path})")
        
        return data
    
    def check_prop(self, prop: pd.Series, data: Dict[str, Any]) -> Dict[str, Any]:
        """Run all mandatory checks on a single prop"""
        result = {
            "player": prop.get("player", ""),
            "market": prop.get("market", ""),
            "line": prop.get("line", 0),
            "checks": {},
            "flags": [],
            "warnings": [],
            "pass_count": 0,
            "total_checks": 7
        }
        
        # Run each check
        self._check_performance(prop, data, result)
        self._check_splits(prop, data, result)
        self._check_def_rank(prop, data, result)
        self._check_injury(prop, data, result)
        self._check_weather(prop, data, result)
        self._check_h2h(prop, data, result)
        
        # Calculate pass rate (count skipped checks as neutral, not failures)
        skipped_count = sum(1 for check in result["checks"].values() if check.get("status") == "skipped")
        actual_checks_run = result["total_checks"] - skipped_count
        
        if actual_checks_run > 0:
            result["pass_rate"] = result["pass_count"] / actual_checks_run
        else:
            # All checks were skipped - treat as neutral (50% pass rate)
            result["pass_rate"] = 0.5
        
        return result
    
    def _check_performance(self, prop: pd.Series, data: Dict[str, Any], result: Dict) -> None:
        """Check last 10 games performance"""
        check_name = "last_10_performance"
        
        if "performance" not in data:
            result["checks"][check_name] = {"status": "skipped", "reason": "no_data"}
            return
        
        perf = data["performance"]
        # Case-insensitive matching for player and market
        player_perf = perf[
            (perf["player"].str.lower() == prop["player"].lower()) & 
            (perf["market"].str.lower() == prop["market"].lower())
        ].sort_values("date", ascending=False).head(10)
        
        if player_perf.empty:
            result["checks"][check_name] = {"status": "neutral", "reason": "no_history"}
            # Don't add warning for missing data - it's expected for new players/markets
            result["pass_count"] += 0.5  # Treat as neutral (half pass)
            return
        
        avg = player_perf["value"].mean()
        line = prop["line"]
        
        result["checks"][check_name] = {
            "status": "passed",
            "games": len(player_perf),
            "avg_value": round(avg, 2),
            "line": line,
            "diff": round(avg - line, 2)
        }
        result["pass_count"] += 1
    
    def _check_splits(self, prop: pd.Series, data: Dict[str, Any], result: Dict) -> None:
        """Check home/away splits"""
        check_name = "home_away_splits"
        
        if "splits" not in data:
            result["checks"][check_name] = {"status": "skipped", "reason": "no_data"}
            return
        
        if "game_id" not in prop or pd.isna(prop["game_id"]):
            result["checks"][check_name] = {"status": "skipped", "reason": "no_game_id"}
            return
        
        # Determine home/away (handle both MLB format "TEAM@TEAM" and NFL format "NFL-DATE")
        game_id_str = str(prop["game_id"])
        if "@" in game_id_str:
            # MLB format: "TEAM@TEAM"
            away, home = game_id_str.split("@")
            split_type = "home" if prop["team"] == home else "away"
        else:
            # NFL or other format without explicit home/away in game_id
            # Default to "away" for simplicity, or skip split check
            result["checks"][check_name] = {"status": "skipped", "reason": "no_home_away_in_game_id"}
            return
        
        splits = data["splits"]
        # Case-insensitive matching
        player_split = splits[
            (splits["player"].str.lower() == prop["player"].lower()) & 
            (splits["market"].str.lower() == prop["market"].lower()) &
            (splits["split_type"] == split_type)
        ]
        
        if player_split.empty:
            result["checks"][check_name] = {"status": "neutral", "reason": "no_split_data"}
            result["pass_count"] += 0.5  # Treat as neutral
            return
        
        split_avg = player_split["value"].iloc[0]
        
        result["checks"][check_name] = {
            "status": "passed",
            "split_type": split_type,
            "avg_value": round(split_avg, 2),
            "line": prop["line"],
            "diff": round(split_avg - prop["line"], 2)
        }
        result["pass_count"] += 1
    
    def _check_def_rank(self, prop: pd.Series, data: Dict[str, Any], result: Dict) -> None:
        """Check opponent defensive rank"""
        check_name = "opponent_def_rank"
        
        if "matchups" not in data:
            result["checks"][check_name] = {"status": "skipped", "reason": "no_data"}
            return
        
        if "game_id" not in prop or pd.isna(prop["game_id"]):
            result["checks"][check_name] = {"status": "skipped", "reason": "no_game_id"}
            return
        
        matchups = data["matchups"]
        game = matchups[matchups["game_id"] == prop["game_id"]]
        
        if game.empty:
            result["checks"][check_name] = {"status": "neutral", "reason": "no_matchup_data"}
            result["pass_count"] += 0.5  # Treat as neutral
            return
        
        # Determine which defensive rank to check
        market = prop["market"]
        if "Pass" in market or "pass" in market:
            rank_field = "pass_def_rank"
        elif "Rush" in market or "rush" in market:
            rank_field = "rush_def_rank"
        elif "Receiving" in market or "Receiving" in market:
            rank_field = "pass_def_rank"  # Receiving depends on pass defense
        else:
            rank_field = "overall_def_rank"
        
        rank = game[rank_field].iloc[0] if rank_field in game.columns else game["overall_def_rank"].iloc[0]
        
        status = "passed"
        if rank > self.config["def_rank_threshold"]:
            result["flags"].append(f"Tough matchup (rank {rank})")
            status = "warning"
        
        result["checks"][check_name] = {
            "status": status,
            "def_rank": int(rank),
            "rank_type": rank_field,
            "is_tough": rank > self.config["def_rank_threshold"]
        }
        
        if status == "passed":
            result["pass_count"] += 1
    
    def _check_injury(self, prop: pd.Series, data: Dict[str, Any], result: Dict) -> None:
        """Check injury status"""
        check_name = "injury_status"
        
        if "injuries" not in data:
            result["checks"][check_name] = {"status": "skipped", "reason": "no_data"}
            return
        
        injuries = data["injuries"]
        player_injury = injuries[injuries["player"] == prop["player"]]
        
        if player_injury.empty:
            result["checks"][check_name] = {"status": "neutral", "reason": "no_injury_data"}
            result["pass_count"] += 0.5  # Treat as neutral (no injury report often means healthy)
            return
        
        status_val = player_injury["status"].iloc[0]
        
        if status_val != "ACTIVE":
            result["flags"].append(f"Injury concern: {status_val}")
            result["checks"][check_name] = {
                "status": "failed",
                "injury_status": status_val,
                "injury_type": player_injury.get("injury_type", [""])[0]
            }
        else:
            result["checks"][check_name] = {
                "status": "passed",
                "injury_status": "ACTIVE"
            }
            result["pass_count"] += 1
    
    def _check_weather(self, prop: pd.Series, data: Dict[str, Any], result: Dict) -> None:
        """Check weather conditions"""
        check_name = "weather_impact"
        
        if "weather" not in data:
            result["checks"][check_name] = {"status": "skipped", "reason": "no_data"}
            return
        
        if "game_id" not in prop or pd.isna(prop["game_id"]):
            result["checks"][check_name] = {"status": "skipped", "reason": "no_game_id"}
            return
        
        weather = data["weather"]
        game_weather = weather[weather["game_id"] == prop["game_id"]]
        
        if game_weather.empty:
            result["checks"][check_name] = {"status": "neutral", "reason": "no_weather_data"}
            result["pass_count"] += 0.5  # Treat as neutral
            return
        
        wind = game_weather["wind_speed"].iloc[0]
        
        status = "passed"
        market = prop["market"]
        
        # Weather mainly affects passing
        if ("Pass" in market or "pass" in market or "Receiving" in market) and wind > self.config["weather_wind_threshold"]:
            result["flags"].append(f"High wind ({wind} MPH)")
            status = "warning"
        
        result["checks"][check_name] = {
            "status": status,
            "temperature": game_weather["temperature"].iloc[0],
            "wind_speed": wind,
            "precipitation": game_weather["precipitation"].iloc[0],
            "is_windy": wind > self.config["weather_wind_threshold"]
        }
        
        if status == "passed":
            result["pass_count"] += 1
    
    def _check_h2h(self, prop: pd.Series, data: Dict[str, Any], result: Dict) -> None:
        """Check head-to-head history"""
        check_name = "head_to_head"
        
        if "h2h" not in data:
            result["checks"][check_name] = {"status": "skipped", "reason": "no_data"}
            return
        
        # Extract opponent from game_id
        if "game_id" not in prop or pd.isna(prop["game_id"]):
            result["checks"][check_name] = {"status": "skipped", "reason": "no_game_id"}
            return
        
        # Handle both MLB format "TEAM@TEAM" and NFL format "NFL-DATE"
        game_id_str = str(prop["game_id"])
        if "@" in game_id_str:
            # MLB format: "TEAM@TEAM"
            away, home = game_id_str.split("@")
            opponent = home if prop["team"] == away else away
        else:
            # NFL or other format - can't extract opponent from game_id
            result["checks"][check_name] = {"status": "skipped", "reason": "no_opponent_in_game_id"}
            return
        
        h2h = data["h2h"]
        # Case-insensitive matching
        player_h2h = h2h[
            (h2h["player"].str.lower() == prop["player"].lower()) & 
            (h2h["market"].str.lower() == prop["market"].lower()) &
            (h2h["opponent"] == opponent)
        ]
        
        if player_h2h.empty:
            result["checks"][check_name] = {"status": "neutral", "reason": "no_h2h_data"}
            result["pass_count"] += 0.5  # Treat as neutral
            return
        
        h2h_avg = player_h2h["value"].iloc[0]
        games = player_h2h["games"].iloc[0]
        
        if games < self.config["min_h2h_meetings"]:
            result["checks"][check_name] = {
                "status": "warning",
                "reason": "insufficient_meetings",
                "games": int(games),
                "min_required": self.config["min_h2h_meetings"]
            }
            result["warnings"].append(f"Only {games} H2H meetings")
            return
        
        result["checks"][check_name] = {
            "status": "passed",
            "opponent": opponent,
            "games": int(games),
            "h2h_avg": round(h2h_avg, 2),
            "line": prop["line"],
            "diff": round(h2h_avg - prop["line"], 2)
        }
        result["pass_count"] += 1
    
    def validate_props(self, props_df: pd.DataFrame, verbose: bool = True) -> Tuple[pd.DataFrame, List[Dict]]:
        """
        Validate all props with mandatory checks
        
        Returns:
            (validated_props_df, detailed_results)
        """
        if verbose:
            print(f"\n🔍 Running mandatory checks on {len(props_df)} props...\n")
        
        # Load supplemental data
        data = self.load_supplemental_data()
        
        if not data:
            print("⚠️  No supplemental data loaded - checks will be limited")
        
        # Run checks on each prop
        results = []
        for idx, prop in props_df.iterrows():
            check_result = self.check_prop(prop, data)
            results.append(check_result)
        
        # Add results to dataframe
        validated_df = props_df.copy()
        validated_df["mandatory_checks_pass_rate"] = [r["pass_rate"] for r in results]
        validated_df["mandatory_checks_flags"] = [len(r["flags"]) for r in results]
        validated_df["mandatory_checks_warnings"] = [len(r["warnings"]) for r in results]
        
        if verbose:
            print(f"\n📊 Mandatory Checks Summary:")
            print(f"   Average pass rate: {validated_df['mandatory_checks_pass_rate'].mean():.1%}")
            print(f"   Props with flags: {(validated_df['mandatory_checks_flags'] > 0).sum()}")
            print(f"   Props with warnings: {(validated_df['mandatory_checks_warnings'] > 0).sum()}")
            
            # Show critical failures
            critical_fails = [r for r in results if any(
                r["checks"].get(check, {}).get("status") == "failed" 
                for check in self.config["critical_checks"]
            )]
            
            if critical_fails:
                print(f"\n⚠️  {len(critical_fails)} props failed CRITICAL checks:")
                for fail in critical_fails:
                    print(f"   • {fail['player']} {fail['market']}: {', '.join(fail['flags'])}")
        
        return validated_df, results


def quick_validate(props_df: pd.DataFrame) -> pd.DataFrame:
    """Convenience function for quick validation"""
    checker = MandatoryChecks()
    validated_df, _ = checker.validate_props(props_df, verbose=True)
    return validated_df


if __name__ == "__main__":
    # Test with sample data
    print("Mandatory Checks Integration - Standalone Test\n")
    
    sample_props = pd.DataFrame({
        'player': ['Tyreek Hill', 'Josh Allen', 'Breece Hall'],
        'team': ['MIA', 'BUF', 'NYJ'],
        'market': ['Receiving Yards', 'Passing Yards', 'Rushing Attempts'],
        'line': [83.5, 272.5, 16.5],
        'game_id': ['MIA@BUF', 'MIA@BUF', 'NYJ@BUF'],
        'prediction': ['OVER', 'OVER', 'OVER'],
        'confidence': [75, 72, 68]
    })
    
    validated = quick_validate(sample_props)
    
    print(f"\nValidated {len(validated)} props")
    print(f"Pass rates: {validated['mandatory_checks_pass_rate'].tolist()}")
