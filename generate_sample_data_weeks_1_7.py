#!/usr/bin/env python3
"""
Generate Sample NFL Data for Weeks 1-7 (Phase 2 Data Expansion)

Since 2025 season data isn't available yet, this generates realistic sample data
based on 2024 player performance patterns for calibration testing.

Target: 400-500 props across Weeks 1-7
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

class SampleDataGeneratorWeeks1_7:
    """Generate realistic sample NFL prop data"""
    
    def __init__(self):
        self.season = 2025
        self.weeks = range(1, 8)
        
        # Dome teams (controlled weather)
        self.dome_teams = ["DET", "MIN", "ATL", "NO", "IND", "LV", "ARI", "LAR", "DAL"]
        
        # Elite players by position (based on 2024 performance)
        self.qbs = [
            {"name": "Patrick Mahomes", "team": "KC", "pass_yds_avg": 285, "pass_td_avg": 2.1, "completions_avg": 24},
            {"name": "Josh Allen", "team": "BUF", "pass_yds_avg": 270, "pass_td_avg": 2.3, "completions_avg": 23},
            {"name": "Jalen Hurts", "team": "PHI", "pass_yds_avg": 245, "pass_td_avg": 1.8, "completions_avg": 20},
            {"name": "Lamar Jackson", "team": "BAL", "pass_yds_avg": 255, "pass_td_avg": 2.0, "completions_avg": 21},
            {"name": "Joe Burrow", "team": "CIN", "pass_yds_avg": 280, "pass_td_avg": 2.2, "completions_avg": 25},
            {"name": "Dak Prescott", "team": "DAL", "pass_yds_avg": 275, "pass_td_avg": 2.0, "completions_avg": 24},
            {"name": "Tua Tagovailoa", "team": "MIA", "pass_yds_avg": 265, "pass_td_avg": 1.9, "completions_avg": 23},
        ]
        
        self.rbs = [
            {"name": "Derrick Henry", "team": "BAL", "rush_yds_avg": 115, "rush_td_avg": 1.2},
            {"name": "Christian McCaffrey", "team": "SF", "rush_yds_avg": 95, "rush_td_avg": 0.9, "rec_avg": 5, "rec_yds_avg": 55, "targets_avg": 7},
            {"name": "Saquon Barkley", "team": "PHI", "rush_yds_avg": 105, "rush_td_avg": 1.0, "rec_avg": 3, "rec_yds_avg": 35, "targets_avg": 4.5},
            {"name": "Josh Jacobs", "team": "GB", "rush_yds_avg": 90, "rush_td_avg": 0.8},
            {"name": "Breece Hall", "team": "NYJ", "rush_yds_avg": 85, "rush_td_avg": 0.7, "rec_avg": 4, "rec_yds_avg": 40, "targets_avg": 5.5},
            {"name": "Kyren Williams", "team": "LAR", "rush_yds_avg": 88, "rush_td_avg": 1.1, "rec_avg": 2.5, "rec_yds_avg": 25, "targets_avg": 3.5},
            {"name": "Bijan Robinson", "team": "ATL", "rush_yds_avg": 92, "rush_td_avg": 0.8, "rec_avg": 3.5, "rec_yds_avg": 38, "targets_avg": 5},
        ]
        
        self.wrs = [
            {"name": "Tyreek Hill", "team": "MIA", "rec_avg": 7.5, "rec_yds_avg": 105, "targets_avg": 10, "rec_td_avg": 0.8},
            {"name": "CeeDee Lamb", "team": "DAL", "rec_avg": 7.0, "rec_yds_avg": 95, "targets_avg": 9.5, "rec_td_avg": 0.7},
            {"name": "Amon-Ra St. Brown", "team": "DET", "rec_avg": 8.0, "rec_yds_avg": 85, "targets_avg": 10.5, "rec_td_avg": 0.9},
            {"name": "Ja'Marr Chase", "team": "CIN", "rec_avg": 6.5, "rec_yds_avg": 90, "targets_avg": 9, "rec_td_avg": 0.8},
            {"name": "Justin Jefferson", "team": "MIN", "rec_avg": 6.8, "rec_yds_avg": 100, "targets_avg": 9.2, "rec_td_avg": 0.7},
            {"name": "A.J. Brown", "team": "PHI", "rec_avg": 6.2, "rec_yds_avg": 92, "targets_avg": 8.5, "rec_td_avg": 0.8},
            {"name": "Garrett Wilson", "team": "NYJ", "rec_avg": 6.5, "rec_yds_avg": 88, "targets_avg": 9, "rec_td_avg": 0.6},
            {"name": "Puka Nacua", "team": "LAR", "rec_avg": 7.2, "rec_yds_avg": 98, "targets_avg": 9.8, "rec_td_avg": 0.7},
        ]
        
        # All NFL teams for matchups
        self.all_teams = [
            "KC", "BUF", "PHI", "SF", "BAL", "CIN", "DAL", "MIA", "DET", "MIN",
            "LAR", "GB", "ATL", "NYJ", "TB", "LAC", "SEA", "HOU", "CLE", "PIT",
            "JAX", "IND", "NO", "LV", "DEN", "TEN", "ARI", "NE", "CHI", "WAS",
            "NYG", "CAR"
        ]
    
    def generate_week_data(self, week: int) -> list:
        """Generate data for a single week"""
        week_props = []
        
        # Each week: ~60 props (15 QB + 17 RB + 24 WR = 56-60 props)
        
        # QB Props (7 QBs × 3 stats = 21 props, but filter to ~15)
        for qb in self.qbs:
            if np.random.random() < 0.7:  # 70% chance each QB plays this week
                week_props.extend(self._generate_qb_props(qb, week))
        
        # RB Props (7 RBs × 2-4 stats = 14-28 props, filter to ~17)
        for rb in self.rbs:
            if np.random.random() < 0.75:  # 75% chance each RB plays
                week_props.extend(self._generate_rb_props(rb, week))
        
        # WR Props (8 WRs × 3-4 stats = 24-32 props, filter to ~24)
        for wr in self.wrs:
            if np.random.random() < 0.8:  # 80% chance each WR plays
                week_props.extend(self._generate_wr_props(wr, week))
        
        return week_props
    
    def _generate_qb_props(self, qb: dict, week: int) -> list:
        """Generate QB props (Passing Yards, Pass Completions, Pass TDs)"""
        props = []
        
        opponent = self._get_opponent(qb["team"])
        home_away = np.random.choice(["home", "away"])
        weather = self._get_weather(qb["team"], home_away)
        game_date = f"2025-09-{(week-1)*7+5:02d}"  # Approximate date
        
        # Passing Yards
        actual_yds = max(150, np.random.normal(qb["pass_yds_avg"], 50))
        line = round(actual_yds * np.random.uniform(0.88, 0.96), 1)
        props.append({
            "player": qb["name"],
            "stat_type": "Passing Yards",
            "line": line,
            "season_avg": qb["pass_yds_avg"],
            "actual": round(actual_yds, 1),
            "opponent": opponent,
            "home_away": home_away,
            "weather": weather,
            "game_date": game_date,
            "week": week,
            "team": qb["team"],
            "question": f"{qb['name']} Passing Yards {'OVER' if actual_yds > line else 'UNDER'} {line}",
            "correct_answer": "over" if actual_yds > line else "under",
            "distance_from_line": round(actual_yds - line, 1)
        })
        
        # Pass Completions
        actual_comp = max(15, np.random.normal(qb["completions_avg"], 4))
        line_comp = round(actual_comp * np.random.uniform(0.90, 0.96), 1)
        props.append({
            "player": qb["name"],
            "stat_type": "Pass Completions",
            "line": line_comp,
            "season_avg": qb["completions_avg"],
            "actual": round(actual_comp, 1),
            "opponent": opponent,
            "home_away": home_away,
            "weather": weather,
            "game_date": game_date,
            "week": week,
            "team": qb["team"],
            "question": f"{qb['name']} Pass Completions {'OVER' if actual_comp > line_comp else 'UNDER'} {line_comp}",
            "correct_answer": "over" if actual_comp > line_comp else "under",
            "distance_from_line": round(actual_comp - line_comp, 1)
        })
        
        # Pass TDs (important for fixing 0% accuracy issue)
        actual_tds = max(0, int(np.random.poisson(qb["pass_td_avg"])))
        # Make line challenging: if actual is 2+, set line at 1.5
        if actual_tds >= 2:
            line_tds = 1.5
        elif actual_tds == 1:
            line_tds = np.random.choice([0.5, 1.5])
        else:
            line_tds = 0.5
        
        props.append({
            "player": qb["name"],
            "stat_type": "Pass TDs",
            "line": line_tds,
            "season_avg": qb["pass_td_avg"],
            "actual": actual_tds,
            "opponent": opponent,
            "home_away": home_away,
            "weather": weather,
            "game_date": game_date,
            "week": week,
            "team": qb["team"],
            "question": f"{qb['name']} Pass TDs {'OVER' if actual_tds > line_tds else 'UNDER'} {line_tds}",
            "correct_answer": "over" if actual_tds > line_tds else "under",
            "distance_from_line": round(actual_tds - line_tds, 1)
        })
        
        return props
    
    def _generate_rb_props(self, rb: dict, week: int) -> list:
        """Generate RB props (Rushing Yards, Rush TDs, +Receiving for pass-catching RBs)"""
        props = []
        
        opponent = self._get_opponent(rb["team"])
        home_away = np.random.choice(["home", "away"])
        weather = self._get_weather(rb["team"], home_away)
        game_date = f"2025-09-{(week-1)*7+5:02d}"
        
        # Rushing Yards
        actual_yds = max(20, np.random.normal(rb["rush_yds_avg"], 28))
        line = round(actual_yds * np.random.uniform(0.86, 0.96), 1)
        props.append({
            "player": rb["name"],
            "stat_type": "Rushing Yards",
            "line": line,
            "season_avg": rb["rush_yds_avg"],
            "actual": round(actual_yds, 1),
            "opponent": opponent,
            "home_away": home_away,
            "weather": weather,
            "game_date": game_date,
            "week": week,
            "team": rb["team"],
            "question": f"{rb['name']} Rushing Yards {'OVER' if actual_yds > line else 'UNDER'} {line}",
            "correct_answer": "over" if actual_yds > line else "under",
            "distance_from_line": round(actual_yds - line, 1)
        })
        
        # Rush TDs (50% of RBs get TD prop per week)
        if np.random.random() < 0.6:
            actual_tds = max(0, int(np.random.poisson(rb["rush_td_avg"])))
            line_tds = 0.5
            props.append({
                "player": rb["name"],
                "stat_type": "Rush TDs",
                "line": line_tds,
                "season_avg": rb["rush_td_avg"],
                "actual": actual_tds,
                "opponent": opponent,
                "home_away": home_away,
                "weather": weather,
                "game_date": game_date,
                "week": week,
                "team": rb["team"],
                "question": f"{rb['name']} Rush TDs {'OVER' if actual_tds > line_tds else 'UNDER'} {line_tds}",
                "correct_answer": "over" if actual_tds > line_tds else "under",
                "distance_from_line": round(actual_tds - line_tds, 1)
            })
        
        # Receiving stats for pass-catching RBs
        if "rec_avg" in rb:
            # Receptions
            actual_rec = max(0, np.random.normal(rb["rec_avg"], 2))
            line_rec = round(actual_rec * np.random.uniform(0.82, 0.96), 1)
            props.append({
                "player": rb["name"],
                "stat_type": "Receptions",
                "line": line_rec,
                "season_avg": rb["rec_avg"],
                "actual": round(actual_rec, 1),
                "opponent": opponent,
                "home_away": home_away,
                "weather": weather,
                "game_date": game_date,
                "week": week,
                "team": rb["team"],
                "question": f"{rb['name']} Receptions {'OVER' if actual_rec > line_rec else 'UNDER'} {line_rec}",
                "correct_answer": "over" if actual_rec > line_rec else "under",
                "distance_from_line": round(actual_rec - line_rec, 1)
            })
        
        return props
    
    def _generate_wr_props(self, wr: dict, week: int) -> list:
        """Generate WR props (Receptions, Receiving Yards, Rec Targets, Rec TDs)"""
        props = []
        
        opponent = self._get_opponent(wr["team"])
        home_away = np.random.choice(["home", "away"])
        weather = self._get_weather(wr["team"], home_away)
        game_date = f"2025-09-{(week-1)*7+5:02d}"
        
        # Receptions (CRITICAL - need rain/away samples)
        actual_rec = max(2, np.random.normal(wr["rec_avg"], 2.2))
        line_rec = round(actual_rec * np.random.uniform(0.84, 0.96), 1)
        props.append({
            "player": wr["name"],
            "stat_type": "Receptions",
            "line": line_rec,
            "season_avg": wr["rec_avg"],
            "actual": round(actual_rec, 1),
            "opponent": opponent,
            "home_away": home_away,
            "weather": weather,
            "game_date": game_date,
            "week": week,
            "team": wr["team"],
            "question": f"{wr['name']} Receptions {'OVER' if actual_rec > line_rec else 'UNDER'} {line_rec}",
            "correct_answer": "over" if actual_rec > line_rec else "under",
            "distance_from_line": round(actual_rec - line_rec, 1)
        })
        
        # Receiving Yards
        actual_yds = max(20, np.random.normal(wr["rec_yds_avg"], 32))
        line_yds = round(actual_yds * np.random.uniform(0.88, 0.96), 1)
        props.append({
            "player": wr["name"],
            "stat_type": "Receiving Yards",
            "line": line_yds,
            "season_avg": wr["rec_yds_avg"],
            "actual": round(actual_yds, 1),
            "opponent": opponent,
            "home_away": home_away,
            "weather": weather,
            "game_date": game_date,
            "week": week,
            "team": wr["team"],
            "question": f"{wr['name']} Receiving Yards {'OVER' if actual_yds > line_yds else 'UNDER'} {line_yds}",
            "correct_answer": "over" if actual_yds > line_yds else "under",
            "distance_from_line": round(actual_yds - line_yds, 1)
        })
        
        # Rec Targets (CRITICAL - need away samples)
        actual_targets = max(3, np.random.normal(wr["targets_avg"], 2.5))
        line_targets = round(actual_targets * np.random.uniform(0.85, 0.96), 1)
        props.append({
            "player": wr["name"],
            "stat_type": "Rec Targets",
            "line": line_targets,
            "season_avg": wr["targets_avg"],
            "actual": round(actual_targets, 1),
            "opponent": opponent,
            "home_away": home_away,
            "weather": weather,
            "game_date": game_date,
            "week": week,
            "team": wr["team"],
            "question": f"{wr['name']} Rec Targets {'OVER' if actual_targets > line_targets else 'UNDER'} {line_targets}",
            "correct_answer": "over" if actual_targets > line_targets else "under",
            "distance_from_line": round(actual_targets - line_targets, 1)
        })
        
        # Rec TDs (40% of WRs get TD prop per week)
        if np.random.random() < 0.45:
            actual_tds = max(0, int(np.random.poisson(wr["rec_td_avg"])))
            line_tds = 0.5
            props.append({
                "player": wr["name"],
                "stat_type": "Rec TDs",
                "line": line_tds,
                "season_avg": wr["rec_td_avg"],
                "actual": actual_tds,
                "opponent": opponent,
                "home_away": home_away,
                "weather": weather,
                "game_date": game_date,
                "week": week,
                "team": wr["team"],
                "question": f"{wr['name']} Rec TDs {'OVER' if actual_tds > line_tds else 'UNDER'} {line_tds}",
                "correct_answer": "over" if actual_tds > line_tds else "under",
                "distance_from_line": round(actual_tds - line_tds, 1)
            })
        
        return props
    
    def _get_opponent(self, team: str) -> str:
        """Get random opponent (different team)"""
        opponents = [t for t in self.all_teams if t != team]
        return np.random.choice(opponents)
    
    def _get_weather(self, team: str, home_away: str) -> str:
        """
        Get weather based on team and location
        
        Strategy to increase rain/away samples:
        - Dome teams: always "dome" when home
        - Outdoor teams: 60% clear, 25% rain, 15% cloudy
        - Away games at domes: "dome"
        - Away games outdoors: weighted toward rain (30% rain for sampling)
        """
        if home_away == "home":
            if team in self.dome_teams:
                return "dome"
            else:
                return np.random.choice(["clear", "rain", "cloudy"], p=[0.60, 0.25, 0.15])
        else:
            # Away game - random opponent stadium
            random_stadium_team = np.random.choice(self.all_teams)
            if random_stadium_team in self.dome_teams:
                return "dome"
            else:
                # Higher rain probability for away games (increase rain sample size)
                return np.random.choice(["clear", "rain", "cloudy"], p=[0.55, 0.30, 0.15])
    
    def generate_all_weeks(self) -> pd.DataFrame:
        """Generate data for all 7 weeks"""
        all_props = []
        
        print("🔧 Generating sample data for Weeks 1-7...")
        for week in self.weeks:
            week_props = self.generate_week_data(week)
            all_props.extend(week_props)
            print(f"   Week {week}: {len(week_props)} props generated")
        
        df = pd.DataFrame(all_props)
        return df
    
    def save_to_csv(self, df: pd.DataFrame, filename: str = "data/nfl_2025_weeks_1_7.csv"):
        """Save to CSV"""
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        df.to_csv(filename, index=False)
        
        print(f"\n✅ Saved {len(df)} props to {filename}")
        
        # Print detailed statistics
        print("\n📊 Dataset Summary:")
        print(f"   Total props: {len(df)}")
        print(f"   Weeks: {df['week'].min()}-{df['week'].max()}")
        print(f"   Unique players: {df['player'].nunique()}")
        
        print(f"\n   Stat type breakdown:")
        for stat, count in df['stat_type'].value_counts().items():
            print(f"     {stat:20s}: {count:4d} props")
        
        print(f"\n   Weather breakdown:")
        for weather, count in df['weather'].value_counts().items():
            print(f"     {weather:10s}: {count:4d} props ({count/len(df)*100:.1f}%)")
        
        print(f"\n   Location breakdown:")
        for loc, count in df['home_away'].value_counts().items():
            print(f"     {loc:10s}: {count:4d} props ({count/len(df)*100:.1f}%)")
        
        # Critical contexts for Phase 1 improvements
        print(f"\n   🎯 Critical contexts (for 0% accuracy fixes):")
        rain_away = len(df[(df['weather'] == 'rain') & (df['home_away'] == 'away')])
        rain_away_rec = len(df[(df['weather'] == 'rain') & (df['home_away'] == 'away') & (df['stat_type'] == 'Receptions')])
        pass_tds = len(df[df['stat_type'] == 'Pass TDs'])
        rec_targets_away = len(df[(df['stat_type'] == 'Rec Targets') & (df['home_away'] == 'away')])
        rec_tds = len(df[df['stat_type'] == 'Rec TDs'])
        
        print(f"     Rain+Away (all): {rain_away} props")
        print(f"     Rain+Away+Receptions: {rain_away_rec} props (Phase 1 danger scenario)")
        print(f"     Pass TDs (all): {pass_tds} props")
        print(f"     Rec Targets Away: {rec_targets_away} props")
        print(f"     Rec TDs: {rec_tds} props")
        
        return filename


if __name__ == "__main__":
    print("=" * 80)
    print("SAMPLE DATA GENERATOR - Phase 2 Data Expansion")
    print("=" * 80)
    print()
    print("Generating realistic sample data for Weeks 1-7...")
    print("Target: 400-500 props across 9 stat types")
    print()
    
    generator = SampleDataGeneratorWeeks1_7()
    df = generator.generate_all_weeks()
    filename = generator.save_to_csv(df)
    
    print("\n" + "=" * 80)
    print("✅ Phase 2 data expansion complete!")
    print("=" * 80)
    print()
    print("📝 Next steps:")
    print(f"   1. Run: python3 historical_calibrator.py --data {filename}")
    print("   2. Review calibration results (expect improved sample sizes)")
    print("   3. Run: python3 generate_accurate_context_multipliers.py")
    print("   4. Validate accuracy improvements (target: 65-70%+)")
    print("   5. Integrate specialist models into main system if validated")
    print()
    print("=" * 80)
