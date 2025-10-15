#!/usr/bin/env python3
"""
PARLAY CONSTRUCTION SAFEGUARDS
- Prevents common parlay construction errors
- Enforces scientific discipline in combination selection
- Integrates with Venice Core confidence scoring
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class VarianceClass(Enum):
    LOW_VAR = "LOW_VAR"      # attempts/receptions/completions/outs/snaps
    MID_VAR = "MID_VAR"      # counting stats (yards, total bases)
    HIGH_VAR = "HIGH_VAR"    # single-play/explosive (longest rec, HR)
    ULTRA_VAR = "ULTRA_VAR"  # first TD/first inning/first drive

class ParlaySafeguards:
    """Enforces scientific discipline in parlay construction"""
    
    # Maximum same-game legs by parlay size
    SAME_GAME_LIMITS = {
        2: 2,  # Allow 2 same-game legs in 2-leg parlays (full SGP)
        3: 2,  # Max 2 from same game in 3-leg parlays  
        4: 2,
        5: 2
    }
    
    # Minimum confidence differential thresholds
    CONFIDENCE_DIFF_THRESHOLD = 25.0  # percentage points
    
    # Negative correlation pairs (NFL)
    NEGATIVE_CORRELATIONS = [
        ("PASSING_YARDS", "RUSHING_YARDS"),  # QB passing vs RB rushing in same game
        ("PASSING_TOUCHDOWNS", "RUSHING_TOUCHDOWNS"),
        ("RECEIVING_YARDS", "RUSHING_YARDS"),
        ("TOTAL_POINTS", "TEAM_TOTALS_UNDER")  # Team points vs under on team total
    ]
    
    # High variance restrictions
    HIGH_VAR_RESTRICTIONS = {
        2: 1,  # Max 1 HIGH_VAR in 2-leg parlays (was 0 - too strict)
        3: 1,  # Max 1 HIGH_VAR in 3-leg parlays
        4: 1,  # Max 1 HIGH_VAR in 4-leg parlays
        5: 2   # Max 2 HIGH_VAR in 5-leg parlays
    }

    def __init__(self, venice_core: Any = None):
        self.venice = venice_core
        logger.info("Parlay Safeguards initialized with Venice Core integration")

    def validate_parlay(self, legs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate a potential parlay against scientific safeguards
        Returns: {
            "valid": bool,
            "reasons": list of validation failures,
            "warnings": list of potential concerns
        }
        """
        results = {
            "valid": True,
            "reasons": [],
            "warnings": []
        }
        
        # 1. Check minimum legs
        if len(legs) < 2:
            results["valid"] = False
            results["reasons"].append("Minimum 2 legs required for parlays")
            return results
            
        # 2. Check same-game limits
        same_game_check = self._check_same_game_legs(legs)
        if not same_game_check["valid"]:
            results["valid"] = False
            results["reasons"].extend(same_game_check["reasons"])
            
        # 3. Check negative correlations
        correlation_check = self._check_negative_correlations(legs)
        if not correlation_check["valid"]:
            results["valid"] = False
            results["reasons"].extend(correlation_check["reasons"])
            
        # 4. Check variance class restrictions
        variance_check = self._check_variance_classes(legs)
        if not variance_check["valid"]:
            results["valid"] = False
            results["reasons"].extend(variance_check["reasons"])
            
        # 5. Check confidence differential
        confidence_check = self._check_confidence_differential(legs)
        results["warnings"].extend(confidence_check.get("warnings", []))
            
        # 6. Check narrative timing conflicts
        narrative_check = self._check_narrative_timing(legs)
        results["warnings"].extend(narrative_check.get("warnings", []))
            
        return results

    def _check_same_game_legs(self, legs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Ensure parlay doesn't violate same-game leg limits"""
        results = {"valid": True, "reasons": []}
        
        # Count legs per game
        game_legs = {}
        for leg in legs:
            game_id = leg.get("game_id", "unknown")
            game_legs[game_id] = game_legs.get(game_id, 0) + 1
            
        max_legs_per_game = max(game_legs.values()) if game_legs else 0
        allowed_max = self.SAME_GAME_LIMITS.get(len(legs), 1)
        
        if max_legs_per_game > allowed_max:
            results["valid"] = False
            results["reasons"].append(
                f"Too many legs from same game ({max_legs_per_game} > {allowed_max} max)"
            )
            
        return results

    def _check_negative_correlations(self, legs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Block known negative correlation pairs"""
        results = {"valid": True, "reasons": []}
        
        # Check all leg pairs
        for i in range(len(legs)):
            for j in range(i+1, len(legs)):
                leg1, leg2 = legs[i], legs[j]
                
                # Skip if same player
                if leg1.get("player_id") == leg2.get("player_id"):
                    continue
                    
                # Skip if different games (generally safe)
                if leg1.get("game_id") != leg2.get("game_id"):
                    continue
                    
                # Check for negative correlation patterns
                stat1 = leg1.get("prop_type", "").split()[0].upper()
                stat2 = leg2.get("prop_type", "").split()[0].upper()
                
                if (stat1, stat2) in self.NEGATIVE_CORRELATIONS or \
                   (stat2, stat1) in self.NEGATIVE_CORRELATIONS:
                    results["valid"] = False
                    results["reasons"].append(
                        f"Negative correlation detected: {stat1} vs {stat2} in same game"
                    )
                    
        return results

    def _check_variance_classes(self, legs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Enforce variance class restrictions based on parlay size"""
        results = {"valid": True, "reasons": []}
        
        # Count high variance legs
        high_var_count = 0
        ultra_var_present = False
        
        for leg in legs:
            variance = leg.get("variance_class", "MID_VAR")
            if variance in [VarianceClass.HIGH_VAR.value, VarianceClass.HIGH_VAR.name]:
                high_var_count += 1
            elif variance in [VarianceClass.ULTRA_VAR.value, VarianceClass.ULTRA_VAR.name]:
                high_var_count += 1
                ultra_var_present = True
                
        # Check against restrictions
        max_allowed = self.HIGH_VAR_RESTRICTIONS.get(len(legs), 0)
        if high_var_count > max_allowed:
            results["valid"] = False
            results["reasons"].append(
                f"Too many high-variance legs ({high_var_count} > {max_allowed} max)"
            )
            
        # Special rule: no ULTRA_VAR in parlays with >2 legs
        if ultra_var_present and len(legs) > 2:
            results["valid"] = False
            results["reasons"].append(
                "ULTRA_VAR legs not allowed in parlays with more than 2 legs"
            )
            
        return results

    def _check_confidence_differential(self, legs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Warn if confidence scores vary too widely"""
        results = {"valid": True, "warnings": []}
        
        confidences = [leg.get("confidence", 0) for leg in legs]
        
        if not confidences or len(confidences) < 2:
            return results
            
        confidence_range = max(confidences) - min(confidences)
        
        if confidence_range > self.CONFIDENCE_DIFF_THRESHOLD:
            results["warnings"].append(
                f"High confidence range ({confidence_range:.1f}%) may reduce parlay reliability"
            )
            
        return results

    def _check_narrative_timing(self, legs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check for narrative timing conflicts (international games, etc.)"""
        results = {"valid": True, "warnings": []}
        
        if not self.venice:
            return results
        
        # Get current narrative context from Venice Core
        try:
            narrative_context = self.venice.get_narrative_context()
            
            # Check each leg for timing issues
            for leg in legs:
                game_date = leg.get("game_date", "")
                narrative_impact = narrative_context.get("impact", 0.0)
                
                if narrative_impact > 0.5:  # Significant narrative inflation
                    results["warnings"].append(
                        f"Leg may be affected by narrative inflation ({narrative_context.get('type', 'unknown')} narrative)"
                    )
        except:
            pass
                
        return results

    def determine_variance_class(self, prop_type: str) -> str:
        """Determine variance class based on prop type"""
        prop_upper = prop_type.upper().replace(" ", "_")
        
        # Ultra variance props (check first - most restrictive)
        ultra_var_props = ["FIRST_TOUCHDOWN", "FIRST_INNING_RUNS", 
                          "LONGEST_RECEPTION", "ANYTIME_TOUCHDOWN", "FIRST_TD", "FIRST"]
        
        # High variance props (touchdowns, home runs)
        high_var_props = ["TOUCHDOWN", "TOUCHDOWNS", "HOME_RUNS", "_TDS", "_TD",
                         "RUSH+REC_TD", "RUSH_REC_TD"]
        
        # Low variance props (attempts/completions)
        low_var_props = ["PASS_ATTEMPTS", "RECEPTIONS", "SNAPS_PLAYED", 
                        "PITCHING_OUTS", "HITS", "COMPLETIONS", "PASS_COMPLETION",
                        "ATTEMPTS"]
        
        # Mid variance props (yards, counting stats)
        mid_var_props = ["PASSING_YARDS", "RUSHING_YARDS", "RECEIVING_YARDS",
                        "TOTAL_BASES", "RUNS", "RUSH_YARDS", "REC_YARDS", "YARDS"]
        
        # Check in order of specificity
        for ultra_var in ultra_var_props:
            if ultra_var in prop_upper:
                return VarianceClass.ULTRA_VAR.value
                
        for high_var in high_var_props:
            if high_var in prop_upper:
                return VarianceClass.HIGH_VAR.value
                
        for low_var in low_var_props:
            if low_var in prop_upper:
                return VarianceClass.LOW_VAR.value
                
        for mid_var in mid_var_props:
            if mid_var in prop_upper:
                return VarianceClass.MID_VAR.value
        
        # Default to MID_VAR
        return VarianceClass.MID_VAR.value
