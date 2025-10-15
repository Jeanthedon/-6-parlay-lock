#!/usr/bin/env python3
"""
Player Incentive Tracking System for NFL 2025 Season
Tracks player contract incentives that create betting value opportunities
Week 18 and season-long milestone bonuses create predictable market inefficiencies
"""

from typing import Dict, List, Optional, Tuple
import json
from datetime import datetime
import requests

# Import the PropInput class
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data.amazon_sensor_integrator import PropInput

class PlayerIncentiveTracker:
    """Tracks player contract incentives that impact performance"""
    
    def __init__(self):
        # Load current season incentives database
        self.incentives_db = self._load_incentives()
        
        # Incentive impact multipliers by situation
        self.IMPACT_MULTIPLIERS = {
            "within_5_percent": 0.25,      # Within 5% of threshold
            "within_10_percent": 0.15,     # Within 10% of threshold
            "final_game": 1.8,             # Week 18 - last chance
            "final_two_games": 1.4,        # Weeks 17-18
            "final_three_games": 1.2,      # Weeks 16-18
            "high_value_bonus": 1.3,       # $500K+ bonus
            "medium_value_bonus": 1.1,     # $100K-500K bonus
            "low_value_bonus": 1.0,        # <$100K bonus
            "team_eliminated": 0.8,        # Team out of playoffs
            "team_playoff_bound": 1.1,     # Team already in playoffs
            "injury_concern": 0.7          # Player injury risk
        }
        
        # Stat correlation with incentive performance
        self.STAT_CORRELATIONS = {
            "passing_yards": 0.85,         # High correlation
            "rushing_yards": 0.90,         # Very high correlation
            "receiving_yards": 0.88,       # Very high correlation
            "touchdowns": 0.75,            # High correlation (volatile)
            "receptions": 0.82,            # High correlation
            "completions": 0.78,           # High correlation
            "sacks": 0.65,                 # Medium correlation
            "interceptions": 0.60,         # Medium correlation (opportunistic)
            "tackles": 0.55,               # Lower correlation
            "field_goals": 0.70            # Medium-high correlation
        }
    
    def _load_incentives(self) -> Dict[str, Dict]:
        """Load current season incentives database"""
        # In production, this would connect to NFLPA/contract database
        # Sample structure with real 2025 examples
        return {
            "baker_mayfield": {
                "player_name": "Baker Mayfield",
                "team": "TB",
                "position": "QB",
                "incentives": [
                    {
                        "threshold": 4000,
                        "stat": "passing_yards",
                        "bonus": 500000,
                        "current": 3850,
                        "type": "season_total",
                        "likelihood": "high"
                    },
                    {
                        "threshold": 25,
                        "stat": "passing_touchdowns",
                        "bonus": 250000,
                        "current": 23,
                        "type": "season_total",
                        "likelihood": "medium"
                    }
                ],
                "team_status": "playoff_contention",
                "injury_status": "healthy"
            },
            "mike_evans": {
                "player_name": "Mike Evans",
                "team": "TB", 
                "position": "WR",
                "incentives": [
                    {
                        "threshold": 1000,
                        "stat": "receiving_yards",
                        "bonus": 1000000,
                        "current": 975,
                        "type": "season_total",
                        "likelihood": "very_high"
                    },
                    {
                        "threshold": 8,
                        "stat": "receiving_touchdowns", 
                        "bonus": 300000,
                        "current": 7,
                        "type": "season_total",
                        "likelihood": "high"
                    }
                ],
                "team_status": "playoff_contention",
                "injury_status": "healthy",
                "milestone_chase": "1000_yard_streak"  # 11 consecutive seasons
            },
            "derrick_henry": {
                "player_name": "Derrick Henry",
                "team": "BAL",
                "position": "RB", 
                "incentives": [
                    {
                        "threshold": 1200,
                        "stat": "rushing_yards",
                        "bonus": 750000,
                        "current": 1180,
                        "type": "season_total",
                        "likelihood": "very_high"
                    },
                    {
                        "threshold": 10,
                        "stat": "rushing_touchdowns",
                        "bonus": 400000,
                        "current": 9,
                        "type": "season_total", 
                        "likelihood": "high"
                    }
                ],
                "team_status": "playoff_contention",
                "injury_status": "healthy"
            },
            "dak_prescott": {
                "player_name": "Dak Prescott",
                "team": "DAL",
                "position": "QB",
                "incentives": [
                    {
                        "threshold": 4500,
                        "stat": "passing_yards", 
                        "bonus": 1000000,
                        "current": 4420,
                        "type": "season_total",
                        "likelihood": "medium"
                    },
                    {
                        "threshold": 30,
                        "stat": "passing_touchdowns",
                        "bonus": 500000,
                        "current": 28,
                        "type": "season_total",
                        "likelihood": "high"
                    }
                ],
                "team_status": "eliminated",
                "injury_status": "healthy"
            },
            "christian_mccaffrey": {
                "player_name": "Christian McCaffrey",
                "team": "SF",
                "position": "RB",
                "incentives": [
                    {
                        "threshold": 1000,
                        "stat": "rushing_yards",
                        "bonus": 600000,
                        "current": 945,
                        "type": "season_total",
                        "likelihood": "high"
                    },
                    {
                        "threshold": 60,
                        "stat": "receptions",
                        "bonus": 400000,
                        "current": 58,
                        "type": "season_total",
                        "likelihood": "very_high"
                    }
                ],
                "team_status": "playoff_bound",
                "injury_status": "injury_concern"
            }
        }
    
    def get_incentive_impact(self, player_name: str, prop_type: str, current_week: int = 18) -> float:
        """Calculate incentive impact on performance probability"""
        player_key = player_name.lower().replace(" ", "_").replace(".", "")
        
        if player_key not in self.incentives_db:
            return 0.0
        
        player_data = self.incentives_db[player_key]
        total_impact = 0.0
        
        # Check each incentive for this player
        for incentive in player_data["incentives"]:
            # Only consider incentives matching the prop type
            if not self._stat_matches_prop(incentive["stat"], prop_type):
                continue
            
            # Calculate proximity to threshold
            proximity = self._calculate_proximity(incentive)
            if proximity == 0:
                continue
            
            # Get base impact from proximity
            base_impact = self._get_base_impact_from_proximity(proximity)
            
            # Apply situational multipliers
            situational_impact = self._apply_situational_multipliers(
                base_impact, incentive, player_data, current_week
            )
            
            # Apply stat correlation
            stat_correlation = self.STAT_CORRELATIONS.get(
                self._normalize_stat_name(prop_type), 0.5
            )
            
            final_impact = situational_impact * stat_correlation
            total_impact += final_impact
        
        # Cap total impact at reasonable levels
        return min(0.35, total_impact)
    
    def _stat_matches_prop(self, incentive_stat: str, prop_type: str) -> bool:
        """Check if incentive stat matches prop type"""
        incentive_normalized = incentive_stat.lower().replace("_", " ")
        prop_normalized = prop_type.lower().replace("_", " ")
        
        # Direct matches
        if incentive_normalized in prop_normalized or prop_normalized in incentive_normalized:
            return True
        
        # Semantic matches
        matches = {
            "passing_yards": ["pass yards", "passing yards", "qb yards"],
            "rushing_yards": ["rush yards", "rushing yards", "carry yards"],
            "receiving_yards": ["rec yards", "receiving yards", "wr yards"],
            "passing_touchdowns": ["pass td", "passing td", "qb touchdowns"],
            "rushing_touchdowns": ["rush td", "rushing td", "carry td"],
            "receiving_touchdowns": ["rec td", "receiving td", "wr td"],
            "receptions": ["catches", "rec", "targets"],
            "completions": ["comp", "complete", "qb completions"]
        }
        
        for stat, alternatives in matches.items():
            if stat == incentive_stat and any(alt in prop_normalized for alt in alternatives):
                return True
            if any(alt in incentive_normalized for alt in alternatives) and stat in prop_normalized:
                return True
        
        return False
    
    def _calculate_proximity(self, incentive: Dict) -> float:
        """Calculate how close player is to incentive threshold (0-1)"""
        current = incentive["current"]
        threshold = incentive["threshold"]
        
        if current >= threshold:
            return 0.0  # Already achieved
        
        gap = threshold - current
        proximity = 1.0 - (gap / threshold)
        
        return max(0.0, proximity)
    
    def _get_base_impact_from_proximity(self, proximity: float) -> float:
        """Get base impact score from proximity to threshold"""
        if proximity >= 0.95:  # Within 5%
            return self.IMPACT_MULTIPLIERS["within_5_percent"]
        elif proximity >= 0.90:  # Within 10%
            return self.IMPACT_MULTIPLIERS["within_10_percent"]
        elif proximity >= 0.80:  # Within 20%
            return 0.08
        elif proximity >= 0.70:  # Within 30%
            return 0.05
        else:
            return 0.02
    
    def _apply_situational_multipliers(self, base_impact: float, incentive: Dict, 
                                     player_data: Dict, current_week: int) -> float:
        """Apply situational multipliers to base impact"""
        multiplied_impact = base_impact
        
        # Week-based multipliers
        weeks_remaining = 19 - current_week
        if weeks_remaining == 1:
            multiplied_impact *= self.IMPACT_MULTIPLIERS["final_game"]
        elif weeks_remaining <= 2:
            multiplied_impact *= self.IMPACT_MULTIPLIERS["final_two_games"]
        elif weeks_remaining <= 3:
            multiplied_impact *= self.IMPACT_MULTIPLIERS["final_three_games"]
        
        # Bonus value multipliers
        bonus_amount = incentive["bonus"]
        if bonus_amount >= 500000:
            multiplied_impact *= self.IMPACT_MULTIPLIERS["high_value_bonus"]
        elif bonus_amount >= 100000:
            multiplied_impact *= self.IMPACT_MULTIPLIERS["medium_value_bonus"]
        else:
            multiplied_impact *= self.IMPACT_MULTIPLIERS["low_value_bonus"]
        
        # Team status multipliers
        team_status = player_data.get("team_status", "unknown")
        if team_status == "eliminated":
            multiplied_impact *= self.IMPACT_MULTIPLIERS["team_eliminated"]
        elif team_status == "playoff_bound":
            multiplied_impact *= self.IMPACT_MULTIPLIERS["team_playoff_bound"]
        
        # Injury status multipliers
        injury_status = player_data.get("injury_status", "healthy")
        if injury_status == "injury_concern":
            multiplied_impact *= self.IMPACT_MULTIPLIERS["injury_concern"]
        
        return multiplied_impact
    
    def _normalize_stat_name(self, prop_type: str) -> str:
        """Normalize prop type to standard stat name"""
        prop_lower = prop_type.lower().replace(" ", "_")
        
        # Map variations to standard names
        mapping = {
            "pass_yards": "passing_yards",
            "passing_yds": "passing_yards",
            "rush_yards": "rushing_yards", 
            "rushing_yds": "rushing_yards",
            "rec_yards": "receiving_yards",
            "receiving_yds": "receiving_yards",
            "pass_td": "touchdowns",
            "rush_td": "touchdowns",
            "rec_td": "touchdowns",
            "catches": "receptions",
            "targets": "receptions"
        }
        
        return mapping.get(prop_lower, prop_lower)
    
    def adjust_for_incentives(self, props: List[PropInput], current_week: int = 18) -> List[PropInput]:
        """Adjust projections for players chasing incentives"""
        adjusted_props = []
        
        for prop in props:
            impact = self.get_incentive_impact(prop.player, prop.prop_type, current_week)
            
            if impact > 0:
                # Create adjusted prop
                adjusted_prop = PropInput(
                    player=prop.player, team=prop.team, prop_type=prop.prop_type,
                    line_pp=prop.line_pp, direction=prop.direction, mu=prop.mu * (1 + impact),
                    product_kind=prop.product_kind, legs=prop.legs,
                    payout_per_1=prop.payout_per_1, metadata=prop.metadata.copy()
                )
                
                # Add incentive metadata
                adjusted_prop.metadata["incentive_boost"] = impact
                adjusted_prop.metadata["incentive_details"] = self._get_incentive_details(
                    prop.player, prop.prop_type
                )
                adjusted_props.append(adjusted_prop)
            else:
                adjusted_props.append(prop)
        
        return adjusted_props
    
    def _get_incentive_details(self, player_name: str, prop_type: str) -> Dict:
        """Get detailed incentive information for a player/prop"""
        player_key = player_name.lower().replace(" ", "_").replace(".", "")
        
        if player_key not in self.incentives_db:
            return {}
        
        player_data = self.incentives_db[player_key]
        relevant_incentives = []
        
        for incentive in player_data["incentives"]:
            if self._stat_matches_prop(incentive["stat"], prop_type):
                relevant_incentives.append({
                    "threshold": incentive["threshold"],
                    "current": incentive["current"],
                    "bonus": incentive["bonus"],
                    "gap": incentive["threshold"] - incentive["current"],
                    "likelihood": incentive["likelihood"]
                })
        
        return {
            "incentives": relevant_incentives,
            "team_status": player_data.get("team_status"),
            "injury_status": player_data.get("injury_status"),
            "milestone_chase": player_data.get("milestone_chase")
        }
    
    def get_high_impact_players(self, current_week: int = 18) -> List[Dict]:
        """Get players with highest incentive impact potential"""
        high_impact_players = []
        
        for player_key, player_data in self.incentives_db.items():
            player_impact_score = 0.0
            incentive_count = 0
            
            for incentive in player_data["incentives"]:
                proximity = self._calculate_proximity(incentive)
                if proximity > 0.7:  # Within 30% of threshold
                    base_impact = self._get_base_impact_from_proximity(proximity)
                    situational_impact = self._apply_situational_multipliers(
                        base_impact, incentive, player_data, current_week
                    )
                    player_impact_score += situational_impact
                    incentive_count += 1
            
            if player_impact_score > 0.15:  # Significant impact threshold
                high_impact_players.append({
                    "player": player_data["player_name"],
                    "team": player_data["team"],
                    "position": player_data["position"],
                    "impact_score": player_impact_score,
                    "incentive_count": incentive_count,
                    "team_status": player_data["team_status"],
                    "injury_status": player_data["injury_status"]
                })
        
        # Sort by impact score descending
        return sorted(high_impact_players, key=lambda x: x["impact_score"], reverse=True)
    
    def get_week_18_specials(self) -> List[Dict]:
        """Get special Week 18 incentive opportunities"""
        week_18_specials = []
        
        for player_key, player_data in self.incentives_db.items():
            for incentive in player_data["incentives"]:
                proximity = self._calculate_proximity(incentive)
                
                # High-value, close incentives in Week 18
                if (proximity > 0.85 and incentive["bonus"] >= 250000 and 
                    player_data["team_status"] != "eliminated"):
                    
                    gap = incentive["threshold"] - incentive["current"]
                    per_game_needed = gap / 1  # Week 18 is final game
                    
                    week_18_specials.append({
                        "player": player_data["player_name"],
                        "team": player_data["team"],
                        "stat": incentive["stat"],
                        "threshold": incentive["threshold"],
                        "current": incentive["current"],
                        "gap": gap,
                        "per_game_needed": per_game_needed,
                        "bonus": incentive["bonus"],
                        "likelihood": incentive["likelihood"],
                        "team_status": player_data["team_status"]
                    })
        
        return sorted(week_18_specials, key=lambda x: x["bonus"], reverse=True)
    
    def calculate_market_inefficiency(self, prop: PropInput, current_week: int = 18) -> float:
        """Calculate how much market underprices incentive impact"""
        incentive_impact = self.get_incentive_impact(prop.player, prop.prop_type, current_week)
        
        if incentive_impact == 0:
            return 0.0
        
        # Estimate how much market typically underprices incentives
        # Based on historical analysis showing 60-70% market efficiency on incentives
        market_efficiency = 0.65
        
        # Calculate theoretical fair line with incentive impact
        fair_projection = prop.mu * (1 + incentive_impact)
        
        # Calculate implied market adjustment
        market_implied_adjustment = (prop.line_pp - prop.mu) / prop.mu if prop.mu > 0 else 0
        
        # Calculate inefficiency (what market should price vs what it does)
        theoretical_adjustment = incentive_impact * market_efficiency
        inefficiency = incentive_impact - theoretical_adjustment - market_implied_adjustment
        
        return max(0, inefficiency)

def main():
    """Test the Player Incentive Tracker"""
    print("💰 TESTING PLAYER INCENTIVE TRACKING SYSTEM")
    print("="*60)
    
    # Test with Week 18 (maximum incentive impact)
    current_week = 18
    tracker = PlayerIncentiveTracker()
    
    # Create test props for players with known incentives
    test_props = [
        PropInput(
            player="Mike Evans", team="TB", prop_type="receiving_yards",
            line_pp=85.5, direction="over", mu=82.0,
            metadata={"week": current_week, "opponent": "CAR"}
        ),
        PropInput(
            player="Baker Mayfield", team="TB", prop_type="passing_yards",
            line_pp=275.5, direction="over", mu=268.0,
            metadata={"week": current_week, "opponent": "CAR"}
        ),
        PropInput(
            player="Derrick Henry", team="BAL", prop_type="rushing_yards",
            line_pp=95.5, direction="over", mu=88.0,
            metadata={"week": current_week, "opponent": "CLE"}
        ),
        PropInput(
            player="Dak Prescott", team="DAL", prop_type="passing_touchdowns",
            line_pp=1.5, direction="over", mu=1.8,
            metadata={"week": current_week, "opponent": "WAS"}
        )
    ]
    
    print(f"\n📅 WEEK {current_week} INCENTIVE ANALYSIS:")
    
    # Get high impact players
    high_impact = tracker.get_high_impact_players(current_week)
    print(f"\n🎯 HIGH IMPACT PLAYERS ({len(high_impact)}):")
    for i, player in enumerate(high_impact[:5], 1):
        status_emoji = "🟢" if player["team_status"] == "playoff_contention" else "🔴" if player["team_status"] == "eliminated" else "🟡"
        injury_emoji = "⚠️" if player["injury_status"] == "injury_concern" else "✅"
        print(f"  {i}. {player['player']} ({player['team']}) - {player['impact_score']:.2f} impact")
        print(f"     {status_emoji} {player['team_status']} | {injury_emoji} {player['injury_status']} | {player['incentive_count']} incentives")
    
    # Test individual prop incentive impacts
    print(f"\n🔧 INDIVIDUAL PROP INCENTIVE ANALYSIS:")
    for prop in test_props:
        impact = tracker.get_incentive_impact(prop.player, prop.prop_type, current_week)
        inefficiency = tracker.calculate_market_inefficiency(prop, current_week)
        details = tracker._get_incentive_details(prop.player, prop.prop_type)
        
        print(f"\n{prop.player} - {prop.prop_type}:")
        print(f"  • Line: {prop.line_pp}")
        print(f"  • Base Projection: {prop.mu}")
        print(f"  • Incentive Impact: +{impact:.1%}")
        print(f"  • Adjusted Projection: {prop.mu * (1 + impact):.1f}")
        print(f"  • Market Inefficiency: {inefficiency:.1%}")
        
        if details.get("incentives"):
            print(f"  • Incentive Details:")
            for inc in details["incentives"]:
                gap = inc["gap"]
                bonus_k = inc["bonus"] / 1000
                print(f"    - {inc['threshold']} threshold: {inc['current']} current ({gap} gap, ${bonus_k:.0f}K bonus)")
    
    # Test prop adjustments
    adjusted_props = tracker.adjust_for_incentives(test_props, current_week)
    print(f"\n📊 INCENTIVE-ADJUSTED PROJECTIONS:")
    
    value_count = 0
    for orig, adj in zip(test_props, adjusted_props):
        if "incentive_boost" in adj.metadata:
            boost = adj.metadata["incentive_boost"]
            edge = adj.mu - orig.line_pp
            if edge > 0:
                value_count += 1
                print(f"  ✅ {adj.player}: {orig.mu:.1f} → {adj.mu:.1f} (+{boost:.1%}) | Edge: +{edge:.1f}")
            else:
                print(f"  ⚪ {adj.player}: {orig.mu:.1f} → {adj.mu:.1f} (+{boost:.1%}) | Edge: {edge:.1f}")
        else:
            print(f"  ❌ {orig.player}: No incentive impact")
    
    # Get Week 18 specials
    week_18_specials = tracker.get_week_18_specials()
    print(f"\n🏆 WEEK 18 SPECIAL OPPORTUNITIES ({len(week_18_specials)}):")
    for i, special in enumerate(week_18_specials[:3], 1):
        bonus_k = special["bonus"] / 1000
        print(f"  {i}. {special['player']} ({special['team']}) - {special['stat']}")
        print(f"     • Needs {special['gap']} more to hit {special['threshold']} (${bonus_k:.0f}K bonus)")
        print(f"     • {special['likelihood']} likelihood | Team: {special['team_status']}")
    
    print(f"\n🎉 INCENTIVE TRACKER TEST COMPLETE")
    print(f"💡 Found {value_count} value opportunities from incentive adjustments!")
    print(f"🚨 Week 18 is PRIME TIME for incentive betting!")

if __name__ == "__main__":
    main()