#!/usr/bin/env python3
"""
CONFIDENCE OVERRIDE ENGINE
Your instinct, coded. Catches what the models miss.

This is the layer that turns good picks into LOCKS and bad picks into skips.
Every flag is tuned to how YOU think, not just what the numbers say.
"""

from typing import Dict, List, Any, Optional
import json
import os

class ConfidenceOverrideEngine:
    """
    Override brain for confidence evaluation
    
    Returns:
    - "GREEN" = Send it (certified, low variance, good matchup)
    - "YELLOW" = Caution (flex only, watch the line)
    - "RED" = Skip (trap, bad environment, trust broken)
    """
    
    def __init__(self, 
                 weather_data: Dict = None,
                 player_history: Dict = None,
                 matchup_data: Dict = None,
                 sportsbook_lines: Dict = None,
                 prop_variance_db: Dict = None,
                 trust_list: Dict = None,
                 use_calibration: bool = True):
        """
        Initialize override engine with all data layers
        
        Args:
            weather_data: {game_id: {wind, condition, temp}}
            player_history: {player: {prop_type: [last_10_results]}}
            matchup_data: {player: {prop_type: "good/bad/neutral"}}
            sportsbook_lines: {player: {prop_type: line, juice, flags}}
            prop_variance_db: {prop_type: "high/medium/low"}
            trust_list: {prop_type: [certified_player_names]}
            use_calibration: Enable calibration based on real results
        """
        self.weather = weather_data or {}
        self.history = player_history or {}
        self.matchup = matchup_data or {}
        self.books = sportsbook_lines or {}
        self.variance = prop_variance_db or self._default_variance_db()
        self.trust = trust_list or {}
        self.use_calibration = use_calibration
        self.calibration_config = None
        
        # Load from files if available
        self._load_data_files()
        
        # Load calibration config
        if self.use_calibration:
            self._load_calibration_config()
    
    def _default_variance_db(self) -> Dict[str, str]:
        """Default variance ratings for common props"""
        return {
            # LOW VARIANCE (predictable)
            'strikeouts': 'low',
            'pitching_outs': 'low',
            'hits': 'medium',
            'total_bases': 'medium',
            
            # MEDIUM VARIANCE
            'rbi': 'medium',
            'runs': 'medium',
            'walks': 'medium',
            
            # HIGH VARIANCE (boom/bust)
            'home_runs': 'high',
            'stolen_bases': 'high',
            'doubles': 'high',
            'triples': 'high'
        }
    
    def _load_data_files(self):
        """Load override data from JSON files if they exist"""
        data_dir = "data/override"
        
        files = {
            'weather': 'weather_data.json',
            'history': 'player_history.json',
            'matchup': 'matchup_data.json',
            'books': 'sportsbook_lines.json',
            'trust': 'trust_list.json'
        }
        
        for key, filename in files.items():
            filepath = os.path.join(data_dir, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r') as f:
                        setattr(self, key, json.load(f))
                except Exception as e:
                    print(f"⚠️  Could not load {filename}: {e}")
    
    def _load_calibration_config(self):
        """Load calibration configuration from file"""
        config_path = "data/override/calibration_config.json"
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    self.calibration_config = json.load(f)
                print("✅ Loaded confidence calibration config")
            except Exception as e:
                print(f"⚠️  Could not load calibration config: {e}")
                self.calibration_config = None
        else:
            print("ℹ️  No calibration config found (run confidence_calibrator.py to generate)")
    
    def apply_calibration(self, base_confidence: float, market: str) -> float:
        """
        Apply results-based calibration to confidence score
        
        Args:
            base_confidence: Raw confidence score (0-100)
            market: Market type (e.g., 'Passing Yards')
        
        Returns:
            Calibrated confidence score
        """
        if not self.use_calibration or not self.calibration_config:
            return base_confidence
        
        if not self.calibration_config.get('enabled', False):
            return base_confidence
        
        calibrated = base_confidence
        
        # Step 1: Apply global multiplier (reduces overall overconfidence)
        global_mult = self.calibration_config.get('global_multiplier', 1.0)
        calibrated *= global_mult
        
        # Step 2: Apply confidence bucket adjustment
        conf_bucket = int(round(base_confidence / 5.0) * 5)
        conf_adjustments = self.calibration_config.get('confidence_adjustments', {})
        if str(conf_bucket) in conf_adjustments:
            adjustment = conf_adjustments[str(conf_bucket)].get('adjustment', 0)
            calibrated += adjustment
        
        # Step 3: Apply market-specific multiplier (case-insensitive)
        market_multipliers = self.calibration_config.get('market_multipliers', {})
        
        # Create case-insensitive lookup
        market_mult = 1.0
        market_variance = 'medium'
        for config_market, config_data in market_multipliers.items():
            if market.lower() == config_market.lower():
                market_mult = config_data.get('multiplier', 1.0)
                market_variance = config_data.get('variance', 'medium')
                break
        
        calibrated *= market_mult
        
        # Step 4: Apply variance penalty based on market
        variance_penalties = self.calibration_config.get('variance_penalties', {})
        penalty = variance_penalties.get(market_variance, 0)
        calibrated += penalty
        
        # Step 5: Clamp to floor/cap
        min_conf = self.calibration_config.get('min_confidence_floor', 50.0)
        max_conf = self.calibration_config.get('max_confidence_cap', 95.0)
        calibrated = max(min_conf, min(max_conf, calibrated))
        
        return round(calibrated, 1)
    
    def apply_context_adjustment(self, 
                                  base_confidence: float, 
                                  market: str, 
                                  weather: Optional[str] = None,
                                  location: Optional[str] = None) -> tuple:
        """
        Apply weather and location context adjustments to confidence
        
        Args:
            base_confidence: Confidence score after normal calibration
            market: Market type (e.g., 'Passing Yards')
            weather: Weather condition ('dome', 'clear', 'rain', 'snow', etc.)
            location: Player location ('home', 'away')
        
        Returns:
            tuple: (adjusted_confidence, context_notes)
        """
        # Load context multipliers if not already loaded
        if not hasattr(self, 'context_multipliers'):
            self._load_context_multipliers()
        
        if not self.context_multipliers:
            return base_confidence, []
        
        adjusted = base_confidence
        notes = []
        
        # Get market data (case-insensitive)
        market_data = None
        for m, data in self.context_multipliers.items():
            if m.lower() == market.lower():
                market_data = data
                break
        
        if not market_data:
            return base_confidence, ["No context data for market"]
        
        # Apply weather multiplier
        if weather:
            weather_data = market_data.get('weather', {})
            # Normalize weather (dome/indoor → dome, rain/wet → rain, etc.)
            weather_normalized = self._normalize_weather(weather)
            
            if weather_normalized in weather_data:
                w_info = weather_data[weather_normalized]
                mult = w_info.get('multiplier', 1.0)
                adjusted *= mult
                
                if mult < 0.5:
                    notes.append(f"⚠️ DANGER: {market} in {weather_normalized} ({w_info.get('accuracy', 0):.0f}% accuracy)")
                elif mult > 1.15:
                    notes.append(f"✅ BOOST: {market} in {weather_normalized} ({w_info.get('accuracy', 0):.0f}% accuracy)")
                else:
                    notes.append(f"Weather: {weather_normalized} ({mult:.2f}x)")
        
        # Apply location multiplier
        if location:
            location_data = market_data.get('location', {})
            if location in location_data:
                l_info = location_data[location]
                mult = l_info.get('multiplier', 1.0)
                adjusted *= mult
                
                if mult < 0.5:
                    notes.append(f"⚠️ DANGER: {market} at {location} ({l_info.get('accuracy', 0):.0f}% accuracy)")
                elif mult > 1.15:
                    notes.append(f"✅ BOOST: {market} at {location} ({l_info.get('accuracy', 0):.0f}% accuracy)")
                else:
                    notes.append(f"Location: {location} ({mult:.2f}x)")
        
        # Clamp adjusted confidence
        adjusted = max(30.0, min(95.0, adjusted))
        
        return round(adjusted, 1), notes
    
    def _normalize_weather(self, weather: str) -> str:
        """Normalize weather string to standard categories"""
        weather_lower = weather.lower()
        if 'dome' in weather_lower or 'indoor' in weather_lower or 'retractable' in weather_lower:
            return 'dome'
        elif 'rain' in weather_lower or 'wet' in weather_lower or 'shower' in weather_lower:
            return 'rain'
        elif 'snow' in weather_lower or 'sleet' in weather_lower:
            return 'snow'
        else:
            return 'clear'  # Default to clear for outdoor, sunny, cloudy, etc.
    
    def _load_context_multipliers(self):
        """Load context multipliers from file"""
        context_path = "data/override/context_multipliers_manual.json"
        self.context_multipliers = {}
        
        if os.path.exists(context_path):
            try:
                with open(context_path, 'r') as f:
                    data = json.load(f)
                    self.context_multipliers = data.get('context_multipliers', {})
                print("✅ Loaded context multipliers (weather + location)")
            except Exception as e:
                print(f"⚠️ Could not load context multipliers: {e}")
        else:
            print("ℹ️ No context multipliers found (generate via historical_calibrator.py)")
    
    def evaluate(self, 
                 player: Dict[str, Any],
                 prop_type: str,
                 line: float,
                 model_projection: float,
                 venice_confidence: float) -> str:
        """
        Main evaluation - returns GREEN/YELLOW/RED
        
        Args:
            player: {name, team, game_id, stadium}
            prop_type: hits, strikeouts, home_runs, etc.
            line: The betting line (e.g., 0.5 for hits O/U)
            model_projection: What your model says (e.g., 1.2 hits expected)
            venice_confidence: Venice's confidence % (e.g., 75.0)
        
        Returns:
            "GREEN" | "YELLOW" | "RED"
        """
        flags = []
        
        # LAYER 1: Game Environment
        if self._bad_weather(player):
            flags.append("RED")
        
        if self._elevated_park(player):
            flags.append("YELLOW")  # Coors = chaos
        
        # LAYER 2: Momentum
        streak_tag = self._momentum_flag(player, prop_type)
        if streak_tag:
            flags.append(streak_tag)
        
        # LAYER 3: Matchup Logic
        if self._bad_matchup(player, prop_type):
            flags.append("YELLOW")
        
        # LAYER 4: Trap Detection
        if self._trap_line(player, prop_type, line, model_projection):
            flags.append("RED")
        
        # LAYER 5: Variance Tag
        variance_tag = self._variance_flag(prop_type)
        if variance_tag:
            flags.append(variance_tag)
        
        # LAYER 6: Trust Tag
        if self._is_certified(player['name'], prop_type):
            flags.append("GREEN")
        else:
            # Not certified AND low confidence = yellow flag
            if venice_confidence < 70:
                flags.append("YELLOW")
        
        # FINAL DECISION
        if "RED" in flags:
            return "RED"
        elif "YELLOW" in flags:
            return "YELLOW"
        else:
            return "GREEN"
    
    def evaluate_with_details(self,
                              player: Dict[str, Any],
                              prop_type: str,
                              line: float,
                              model_projection: float,
                              venice_confidence: float) -> Dict[str, Any]:
        """
        Evaluate with detailed flag breakdown
        
        Returns: {
            'override': 'GREEN/YELLOW/RED',
            'flags': ['flag1', 'flag2', ...],
            'reasons': ['reason1', 'reason2', ...]
        }
        """
        flags = []
        reasons = []
        
        # LAYER 1: Game Environment
        if self._bad_weather(player):
            flags.append("RED")
            reasons.append("Bad weather conditions")
        
        if self._elevated_park(player):
            flags.append("YELLOW")
            reasons.append("Coors Field (high variance)")
        
        # LAYER 2: Momentum
        streak_tag = self._momentum_flag(player, prop_type)
        if streak_tag:
            flags.append(streak_tag)
            if streak_tag == "GREEN":
                reasons.append("Hot streak (3+ overs)")
            else:
                reasons.append("Cold streak (3+ unders)")
        
        # LAYER 3: Matchup
        if self._bad_matchup(player, prop_type):
            flags.append("YELLOW")
            reasons.append("Bad matchup historically")
        
        # LAYER 4: Trap Detection
        if self._trap_line(player, prop_type, line, model_projection):
            flags.append("RED")
            reasons.append("TRAP LINE DETECTED")
        
        # LAYER 5: Variance
        variance_tag = self._variance_flag(prop_type)
        if variance_tag:
            flags.append(variance_tag)
            variance_level = self.variance.get(prop_type, 'unknown')
            reasons.append(f"{variance_level.upper()} variance prop")
        
        # LAYER 6: Trust
        if self._is_certified(player['name'], prop_type):
            flags.append("GREEN")
            reasons.append("CERTIFIED PLAYER")
        else:
            if venice_confidence < 70:
                flags.append("YELLOW")
                reasons.append(f"Low confidence ({venice_confidence}%)")
        
        # Final decision
        if "RED" in flags:
            override = "RED"
        elif "YELLOW" in flags:
            override = "YELLOW"
        else:
            override = "GREEN"
        
        return {
            'override': override,
            'flags': flags,
            'reasons': reasons
        }
    
    # ========================================================================
    # LAYER LOGIC - The brain's decision trees
    # ========================================================================
    
    def _bad_weather(self, player: Dict) -> bool:
        """Check if weather conditions are bad"""
        # Handle both dict and list formats for weather data
        if isinstance(self.weather, dict):
            game = self.weather.get(player.get('game_id', ''), {})
        elif isinstance(self.weather, list):
            # If list, try to find matching game
            game_id = player.get('game_id', '')
            game = next((g for g in self.weather if g.get('game_id') == game_id), {})
        else:
            game = {}
        
        wind = game.get('wind', 0)
        condition = game.get('condition', 'clear')
        
        # Wind > 15mph or rain/snow = bad
        return wind > 15 or condition in ['rain', 'snow', 'heavy_wind']
    
    def _elevated_park(self, player: Dict) -> bool:
        """Check if playing in Coors Field (chaos zone)"""
        stadium = player.get('stadium', '')
        return stadium in ['Coors Field', 'COL']
    
    def _momentum_flag(self, player: Dict, prop_type: str) -> Optional[str]:
        """Check player momentum/streaks"""
        player_name = player.get('name', '')
        history = self.history.get(player_name, {}).get(prop_type, [])
        
        if len(history) < 3:
            return None  # Not enough data
        
        last_3 = history[-3:]
        
        # Hot streak: 3+ overs = GREEN
        if all(h == "OVER" for h in last_3):
            return "GREEN"
        
        # Cold streak: 3+ unders = YELLOW
        elif all(h == "UNDER" for h in last_3):
            return "YELLOW"
        
        return None
    
    def _bad_matchup(self, player: Dict, prop_type: str) -> bool:
        """Check if matchup is bad historically"""
        player_name = player.get('name', '')
        
        # Handle both dict and list formats
        if isinstance(self.matchup, dict):
            matchup = self.matchup.get(player_name, {}).get(prop_type)
        elif isinstance(self.matchup, list):
            # If list, search for matching player
            player_matchup = next((m for m in self.matchup if m.get('name') == player_name), {})
            matchup = player_matchup.get(prop_type) if isinstance(player_matchup, dict) else None
        else:
            matchup = None
            
        return matchup == "bad"
    
    def _trap_line(self, 
                   player: Dict,
                   prop_type: str,
                   line: float,
                   model_projection: float) -> bool:
        """
        TRAP DETECTION
        
        A line is a trap if:
        1. Line way different from Vegas consensus (>1.5 difference)
        2. Vegas line < model but heavy juice on UNDER (trap overs)
        """
        player_name = player.get('name', '')
        
        # Handle both dict and list formats
        if isinstance(self.books, dict):
            vegas_data = self.books.get(player_name, {}).get(prop_type)
        elif isinstance(self.books, list):
            # If list, search for matching player
            player_books = next((b for b in self.books if b.get('name') == player_name), {})
            vegas_data = player_books.get(prop_type) if isinstance(player_books, dict) else None
        else:
            vegas_data = None
        
        if not vegas_data:
            return False  # No Vegas data, can't detect trap
        
        vegas_line = vegas_data if isinstance(vegas_data, (int, float)) else vegas_data.get('line')
        
        # Trap 1: Line way off from Vegas
        if abs(line - vegas_line) > 1.5:
            return True
        
        # Trap 2: Model says over but Vegas juicing under
        if isinstance(vegas_data, dict):
            flags = vegas_data.get('flags', [])
            if vegas_line < model_projection and "under_juice" in flags:
                return True
        
        return False
    
    def _variance_flag(self, prop_type: str) -> Optional[str]:
        """Tag prop by variance level"""
        variance = self.variance.get(prop_type)
        
        if variance == "high":
            return "YELLOW"
        elif variance == "low":
            return "GREEN"
        
        return None  # Medium variance = neutral
    
    def _is_certified(self, player_name: str, prop_type: str) -> bool:
        """Check if player is certified/trusted for this prop"""
        certified_players = self.trust.get(prop_type, [])
        return player_name in certified_players


# ============================================================================
# INTEGRATION HELPERS
# ============================================================================

def apply_override_to_pick(pick: Dict, override_result: str, engine: Optional['ConfidenceOverrideEngine'] = None) -> Dict:
    """
    Apply override tag to a pick with optional calibration
    
    Args:
        pick: {player, market, line, confidence, ...}
        override_result: "GREEN" | "YELLOW" | "RED"
        engine: ConfidenceOverrideEngine instance (for calibration)
    
    Returns:
        pick with override tag and adjusted confidence
    """
    pick['override'] = override_result
    
    # Adjust confidence based on override
    original_conf = float(str(pick.get('confidence', 70)).strip('%'))
    
    # Apply calibration first if available
    if engine and engine.use_calibration and engine.calibration_config:
        calibrated_conf = engine.apply_calibration(original_conf, pick.get('market', ''))
    else:
        calibrated_conf = original_conf
    
    # Then apply override adjustments (smaller adjustments since we're already calibrated)
    if override_result == "GREEN":
        # Boost confidence by 3% (reduced from 5% since calibration is active)
        pick['adjusted_confidence'] = min(95, calibrated_conf + 3)
        pick['pool'] = 'POWER'
    
    elif override_result == "YELLOW":
        # Slight penalty, mark as flex only
        pick['adjusted_confidence'] = max(60, calibrated_conf - 2)
        pick['pool'] = 'FLEX'
    
    else:  # RED
        # Heavy penalty, skip this pick
        pick['adjusted_confidence'] = max(50, calibrated_conf - 8)
        pick['pool'] = 'SKIP'
    
    return pick


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Example: Load engine
    engine = ConfidenceOverrideEngine()
    
    # Example pick
    player = {
        'name': 'Shohei Ohtani',
        'team': 'LAD',
        'game_id': 'LAD_vs_SD_20251012',
        'stadium': 'Dodger Stadium'
    }
    
    # Evaluate
    result = engine.evaluate_with_details(
        player=player,
        prop_type='strikeouts',
        line=7.5,
        model_projection=8.2,
        venice_confidence=85.0
    )
    
    print(f"\n🎯 OVERRIDE RESULT: {result['override']}")
    print(f"📋 Flags: {result['flags']}")
    print(f"💭 Reasons:")
    for reason in result['reasons']:
        print(f"   - {reason}")
