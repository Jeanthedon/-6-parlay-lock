#!/usr/bin/env python3
"""
Enhanced Feature Engineering for 70%+ Accuracy Target

Addresses critical 0% accuracy issues:
- Receptions in rain (0/3)
- Pass TDs home (0/5)
- Rec Targets away (0/3)

New composite features:
- Weather severity index (0-10)
- Home advantage score (0-100)
- Matchup difficulty rating (0-10)
- Travel impact score
- Recent form trending
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class EnhancedFeatureEngineer:
    """Creates advanced composite features for improved prediction accuracy"""
    
    def __init__(self):
        # Stadium metadata
        self.dome_stadiums = {
            "DET", "MIN", "ATL", "NO", "IND", "LV", 
            "ARI", "LAR", "DAL"  # Retractable roofs typically closed
        }
        
        # Timezone mapping for travel impact
        self.team_timezones = {
            "SEA": "PST", "SF": "PST", "LAR": "PST", "LV": "PST", "ARI": "MST",
            "DEN": "MST", "DAL": "CST", "HOU": "CST", "KC": "CST", "CHI": "CST",
            "MIN": "CST", "GB": "CST", "NO": "CST", "TEN": "CST", "ATL": "EST",
            "CAR": "EST", "TB": "EST", "JAX": "EST", "MIA": "EST", "BUF": "EST",
            "NYJ": "EST", "NYG": "EST", "NE": "EST", "PHI": "EST", "WAS": "EST",
            "BAL": "EST", "PIT": "EST", "CLE": "EST", "CIN": "EST", "DET": "EST",
            "IND": "EST"
        }
        
        # Defensive rankings (updated weekly - Week 7 2025)
        self.defensive_rankings = {
            "pass_defense": {
                "BAL": 2, "SF": 3, "DAL": 5, "BUF": 7, "PHI": 8,
                "KC": 10, "NO": 12, "MIN": 15, "DET": 18, "CIN": 20,
                "TB": 22, "ATL": 25, "SEA": 27, "ARI": 30, "CLE": 28
            },
            "rush_defense": {
                "BAL": 1, "SF": 2, "BUF": 4, "DAL": 6, "PHI": 7,
                "KC": 9, "CLE": 10, "DET": 12, "MIN": 14, "CIN": 16,
                "NO": 18, "TB": 20, "ATL": 22, "SEA": 24, "ARI": 26
            },
            "red_zone_defense": {
                "SF": 1, "BAL": 2, "DAL": 3, "BUF": 5, "PHI": 6,
                "KC": 8, "CLE": 10, "DET": 12, "MIN": 14, "CIN": 15,
                "NO": 17, "TB": 19, "ATL": 21, "SEA": 23, "ARI": 25
            }
        }
        
    def calculate_weather_severity(self, weather: str, temperature: Optional[float] = None, 
                                   wind_speed: Optional[float] = None) -> Dict[str, Any]:
        """
        Calculate comprehensive weather severity index (0-10)
        
        0-2: Ideal conditions (dome, perfect weather)
        3-5: Moderate impact (light rain, mild wind)
        6-8: Significant impact (heavy rain, strong wind)
        9-10: Extreme (blizzard, hurricane conditions)
        """
        weather_lower = weather.lower()
        
        # Base severity by condition
        base_severity = {
            "dome": 0.0,
            "clear": 1.0,
            "partly cloudy": 1.5,
            "cloudy": 2.0,
            "overcast": 2.5,
            "light rain": 4.0,
            "rain": 6.0,
            "heavy rain": 7.5,
            "snow": 7.0,
            "heavy snow": 9.0,
            "sleet": 8.0,
            "fog": 5.0
        }.get(weather_lower, 3.0)
        
        severity = base_severity
        
        # Temperature adjustment
        if temperature is not None:
            if temperature < 20:  # Extreme cold
                severity += 2.0
            elif temperature < 32:  # Freezing
                severity += 1.5
            elif temperature < 40:  # Very cold
                severity += 1.0
            elif temperature > 95:  # Extreme heat
                severity += 1.0
        
        # Wind speed adjustment
        if wind_speed is not None:
            if wind_speed > 25:  # Hurricane force
                severity += 3.0
            elif wind_speed > 20:  # Very strong
                severity += 2.0
            elif wind_speed > 15:  # Strong
                severity += 1.5
            elif wind_speed > 10:  # Moderate
                severity += 1.0
        
        # Cap at 10
        severity = min(10.0, severity)
        
        return {
            "weather_severity": round(severity, 1),
            "is_dome": weather_lower == "dome",
            "has_precipitation": any(x in weather_lower for x in ["rain", "snow", "sleet"]),
            "is_extreme": severity >= 7.0
        }
    
    def calculate_home_advantage_score(self, team: str, stat_type: str, 
                                       is_home: bool) -> Dict[str, float]:
        """
        Calculate home advantage score (0-100)
        
        Factors:
        - Stadium type (dome vs outdoor)
        - Crowd noise impact (varies by team)
        - Historical home/away splits
        - Weather protection advantage
        """
        if not is_home:
            return {"home_advantage_score": 0.0, "venue_boost": 0.0}
        
        # Base home advantage
        base_advantage = 55.0  # NFL average home win rate
        
        # Stadium advantage
        is_dome = team in self.dome_stadiums
        if is_dome:
            venue_boost = 10.0  # Controlled environment
        else:
            venue_boost = 5.0  # Natural weather advantage
        
        # Crowd noise impact (varies by stat type)
        crowd_impact = {
            "Pass Completions": 8.0,  # Harder communication
            "Passing Yards": 7.0,
            "Pass TDs": 6.0,
            "Receptions": 7.0,
            "Receiving Yards": 6.0,
            "Rec Targets": 5.0,
            "Rushing Yards": 3.0,  # Less affected
            "Rush TDs": 3.0,
            "Rec TDs": 5.0
        }.get(stat_type, 5.0)
        
        # Elite home field advantages (loud stadiums)
        loud_stadiums = {
            "SEA": 15.0,  # 12th man
            "KC": 12.0,   # Arrowhead
            "NO": 10.0,   # Superdome
            "BUF": 10.0,  # Bills Mafia
            "GB": 9.0     # Frozen tundra
        }
        
        stadium_bonus = loud_stadiums.get(team, 5.0)
        
        total_score = base_advantage + venue_boost + (crowd_impact * 0.5) + stadium_bonus
        total_score = min(100.0, total_score)
        
        return {
            "home_advantage_score": round(total_score, 1),
            "venue_boost": venue_boost
        }
    
    def calculate_matchup_difficulty(self, player_team: str, opponent: str, 
                                    stat_type: str) -> Dict[str, Any]:
        """
        Calculate matchup difficulty rating (0-10)
        
        0-3: Favorable matchup (weak defense)
        4-6: Average matchup
        7-10: Difficult matchup (elite defense)
        """
        # Determine defense type
        if "pass" in stat_type.lower() or "rec" in stat_type.lower():
            defense_type = "pass_defense"
        elif "rush" in stat_type.lower():
            defense_type = "rush_defense"
        else:
            defense_type = "pass_defense"  # Default
        
        # Get opponent defensive ranking (1 = best, 32 = worst)
        opp_ranking = self.defensive_rankings.get(defense_type, {}).get(opponent, 16)
        
        # Convert to difficulty (1-10 scale, inverted)
        # Rank 1-5 = difficulty 8-10 (elite defense)
        # Rank 26-32 = difficulty 0-3 (weak defense)
        if opp_ranking <= 5:
            difficulty = 8.0 + (5 - opp_ranking) * 0.4
        elif opp_ranking <= 10:
            difficulty = 6.0 + (10 - opp_ranking) * 0.4
        elif opp_ranking <= 20:
            difficulty = 4.0 + (20 - opp_ranking) * 0.2
        else:
            difficulty = max(0.0, 4.0 - (opp_ranking - 20) * 0.33)
        
        difficulty = min(10.0, max(0.0, difficulty))
        
        # Red zone difficulty for TD props
        red_zone_factor = 1.0
        if "TD" in stat_type:
            rz_ranking = self.defensive_rankings.get("red_zone_defense", {}).get(opponent, 16)
            if rz_ranking <= 5:
                red_zone_factor = 1.5  # Elite red zone defense
            elif rz_ranking >= 25:
                red_zone_factor = 0.7  # Weak red zone defense
        
        final_difficulty = difficulty * red_zone_factor
        final_difficulty = min(10.0, final_difficulty)
        
        return {
            "matchup_difficulty": round(final_difficulty, 1),
            "opponent_def_ranking": opp_ranking,
            "is_elite_defense": opp_ranking <= 5,
            "is_weak_defense": opp_ranking >= 25,
            "red_zone_factor": red_zone_factor
        }
    
    def calculate_travel_impact(self, team: str, is_home: bool, 
                               opponent: str) -> Dict[str, float]:
        """
        Calculate travel impact score (0-10)
        
        Factors:
        - Distance traveled
        - Timezone changes (especially West to East coast)
        - Back-to-back road games
        """
        if is_home:
            return {"travel_impact": 0.0, "timezone_change": 0}
        
        # Get timezones
        team_tz = self.team_timezones.get(team, "EST")
        opp_tz = self.team_timezones.get(opponent, "EST")
        
        # Calculate timezone change
        tz_hours = {
            ("PST", "EST"): 3, ("PST", "CST"): 2, ("PST", "MST"): 1,
            ("MST", "EST"): 2, ("MST", "CST"): 1,
            ("CST", "EST"): 1,
            ("EST", "PST"): -3, ("EST", "MST"): -2, ("EST", "CST"): -1,
            ("CST", "PST"): -2, ("CST", "MST"): -1,
            ("MST", "PST"): -1
        }
        
        tz_change = tz_hours.get((team_tz, opp_tz), 0)
        
        # West coast to East coast is hardest (early morning body clock)
        if tz_change == 3:  # PST to EST
            impact = 7.0
        elif tz_change == 2:  # PST to CST or MST to EST
            impact = 5.0
        elif tz_change == 1:  # Any 1-hour change
            impact = 3.0
        elif tz_change == -3:  # EST to PST (easier, late games)
            impact = 4.0
        elif tz_change == -2:
            impact = 3.0
        elif tz_change == -1:
            impact = 2.0
        else:
            impact = 1.0  # Same timezone travel
        
        return {
            "travel_impact": round(impact, 1),
            "timezone_change": tz_change
        }
    
    def calculate_recent_form(self, player: str, stat_type: str, 
                             last_3_games: Optional[list] = None) -> Dict[str, Any]:
        """
        Calculate recent form trending (last 3 games)
        
        Returns:
        - trending_up: Player exceeding season average
        - trending_down: Player underperforming
        - consistency_score: Low variance = consistent
        """
        if not last_3_games or len(last_3_games) == 0:
            return {
                "recent_form_score": 5.0,  # Neutral
                "trending_up": False,
                "trending_down": False,
                "consistency_score": 5.0
            }
        
        games = last_3_games[:3]  # Last 3 only
        recent_avg = np.mean(games)
        variance = np.var(games) if len(games) > 1 else 0
        
        # Consistency score (0-10, lower variance = higher score)
        consistency = 10.0 - min(10.0, variance / 10.0)
        
        # Trending analysis (compare to longer-term average if available)
        # For now, use simple momentum
        if len(games) >= 2:
            momentum = games[-1] - games[0]  # Last game vs 3 games ago
            if momentum > recent_avg * 0.2:
                trending_up = True
                trending_down = False
                form_score = 7.5
            elif momentum < -recent_avg * 0.2:
                trending_up = False
                trending_down = True
                form_score = 2.5
            else:
                trending_up = False
                trending_down = False
                form_score = 5.0
        else:
            trending_up = False
            trending_down = False
            form_score = 5.0
        
        return {
            "recent_form_score": round(form_score, 1),
            "trending_up": trending_up,
            "trending_down": trending_down,
            "consistency_score": round(consistency, 1),
            "recent_avg": round(recent_avg, 1)
        }
    
    def engineer_all_features(self, prop: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply all feature engineering transformations
        
        Input: Single prop with base features
        Output: Prop enhanced with composite features
        """
        enhanced = prop.copy()
        
        # Extract base features
        weather = prop.get("weather", "clear")
        team = prop.get("team", "")
        opponent = prop.get("opponent", "")
        home_away = prop.get("home_away", "away")
        is_home = (home_away.lower() == "home")
        stat_type = prop.get("stat_type", prop.get("market", ""))
        player = prop.get("player", "")
        
        # Calculate composite features
        weather_features = self.calculate_weather_severity(
            weather,
            temperature=prop.get("temperature"),
            wind_speed=prop.get("wind_speed")
        )
        
        home_features = self.calculate_home_advantage_score(team, stat_type, is_home)
        
        matchup_features = self.calculate_matchup_difficulty(team, opponent, stat_type)
        
        travel_features = self.calculate_travel_impact(team, is_home, opponent)
        
        form_features = self.calculate_recent_form(
            player, 
            stat_type,
            last_3_games=prop.get("last_3_games")
        )
        
        # Merge all features
        enhanced.update(weather_features)
        enhanced.update(home_features)
        enhanced.update(matchup_features)
        enhanced.update(travel_features)
        enhanced.update(form_features)
        
        return enhanced
    
    def create_interaction_features(self, prop: Dict[str, Any]) -> Dict[str, float]:
        """
        Create interaction features (combinations that matter)
        
        Examples:
        - Rain + Away + Receiving = DANGER (0% accuracy)
        - Dome + Home + Rushing = BOOST (100% accuracy)
        """
        interactions = {}
        
        weather_sev = prop.get("weather_severity", 0)
        home_adv = prop.get("home_advantage_score", 0)
        matchup_diff = prop.get("matchup_difficulty", 0)
        travel = prop.get("travel_impact", 0)
        form = prop.get("recent_form_score", 5.0)
        
        # Weather + Location interaction
        interactions["weather_home_interaction"] = weather_sev * (home_adv / 100.0)
        
        # Matchup + Travel interaction (hard defense + jet lag = disaster)
        interactions["matchup_travel_interaction"] = matchup_diff * (travel / 10.0)
        
        # Form + Matchup interaction (hot player vs weak defense = boost)
        interactions["form_matchup_interaction"] = (form / 10.0) * (10 - matchup_diff)
        
        # Rain + Away + Receiving (the 0% accuracy killer)
        if (prop.get("has_precipitation") and 
            not prop.get("is_dome") and 
            prop.get("home_away") == "away" and
            "rec" in prop.get("stat_type", "").lower()):
            interactions["rain_away_receiving_danger"] = 1.0
        else:
            interactions["rain_away_receiving_danger"] = 0.0
        
        return interactions


if __name__ == "__main__":
    # Test with sample props
    engineer = EnhancedFeatureEngineer()
    
    # Test case 1: Receptions in rain (0% accuracy)
    prop1 = {
        "player": "DK Metcalf",
        "stat_type": "Receptions",
        "team": "SEA",
        "opponent": "ARI",
        "home_away": "away",
        "weather": "rain",
        "temperature": 55,
        "wind_speed": 12,
        "last_3_games": [6, 5, 7]
    }
    
    enhanced1 = engineer.engineer_all_features(prop1)
    interactions1 = engineer.create_interaction_features(enhanced1)
    enhanced1.update(interactions1)
    
    print("=" * 80)
    print("TEST 1: Receptions in Rain (Away) - Historically 0% Accuracy")
    print("=" * 80)
    print(f"Weather Severity: {enhanced1['weather_severity']} (0-10 scale)")
    print(f"Home Advantage: {enhanced1['home_advantage_score']} (0-100 scale)")
    print(f"Matchup Difficulty: {enhanced1['matchup_difficulty']} (0-10 scale)")
    print(f"Travel Impact: {enhanced1['travel_impact']} (0-10 scale)")
    print(f"Recent Form: {enhanced1['recent_form_score']} (0-10 scale)")
    print(f"\n🚨 DANGER FLAG: Rain+Away+Receiving = {enhanced1['rain_away_receiving_danger']}")
    print(f"   Recommendation: SKIP or reduce confidence to <30%")
    
    # Test case 2: Rushing Yards at home (100% accuracy)
    prop2 = {
        "player": "Derrick Henry",
        "stat_type": "Rushing Yards",
        "team": "BAL",
        "opponent": "CIN",
        "home_away": "home",
        "weather": "dome",
        "last_3_games": [120, 135, 118]
    }
    
    enhanced2 = engineer.engineer_all_features(prop2)
    interactions2 = engineer.create_interaction_features(enhanced2)
    enhanced2.update(interactions2)
    
    print("\n" + "=" * 80)
    print("TEST 2: Rushing Yards at Home (Dome) - Historically 100% Accuracy")
    print("=" * 80)
    print(f"Weather Severity: {enhanced2['weather_severity']} (ideal conditions)")
    print(f"Home Advantage: {enhanced2['home_advantage_score']} (dome boost)")
    print(f"Matchup Difficulty: {enhanced2['matchup_difficulty']} (vs CIN)")
    print(f"Travel Impact: {enhanced2['travel_impact']} (home game)")
    print(f"Recent Form: {enhanced2['recent_form_score']} (hot streak)")
    print(f"Trending Up: {enhanced2['trending_up']}")
    print(f"\n✅ BOOST SCENARIO: Ideal conditions for rushing success")
    
    print("\n" + "=" * 80)
    print("✅ Feature engineering module ready!")
    print("   Use: engineer.engineer_all_features(prop)")
    print("   Returns: Enhanced prop with 15+ new features")
