"""
PIX6 Parlay Builder - Anchor-Skill-Trigger Logic
=================================================

Builds a single 6-leg parlay using strategic tag-based selection:
- matchup: Strong favorable matchup data
- line_discrepancy: Line value vs projection
- momentum: Hot streak/recent performance
- reversal: Contrarian/bounce-back play
- trend: Long-term statistical trend
- instinct: Gut feel/trap avoidance

Each tag gets exactly ONE pick = 6-leg parlay with strategic diversity
"""

import random
from typing import List, Dict, Any, Optional


def build_pix6_parlay(validated_props: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Build a 6-leg parlay using Anchor-Skill-Trigger logic.
    
    Args:
        validated_props: List of prop dicts with keys:
            - player (str): Player name
            - market (str): Prop type (receptions, rush yards, etc.)
            - line (float): Betting line
            - prediction (str): OVER or UNDER
            - confidence (float): Confidence percentage (0-100)
            - tags (list): Strategic tags for this prop
            - team (str, optional): Player's team
            - game_id (str, optional): Game identifier
    
    Returns:
        Dict with:
            - parlay (list): 6 selected props with 'reason' added
            - total_confidence (float): Average confidence across all legs
            - tags_used (list): Tags used in selection
            - investment (float): Suggested stake (Kelly-lite)
            - expected_value (float): Expected profit if all hit
    
    Example:
        >>> props = [
        ...     {"player": "John Bates", "market": "receptions", "line": 1.5,
        ...      "prediction": "OVER", "confidence": 87.7, 
        ...      "tags": ["matchup", "line_discrepancy"]},
        ...     # ... more props
        ... ]
        >>> result = build_pix6_parlay(props)
        >>> print(result['total_confidence'])
        78.3
    """
    tags = ["matchup", "line_discrepancy", "momentum", "reversal", "trend", "instinct"]
    parlay = []
    used_tags = set()
    used_players = set()  # Prevent duplicate players

    for tag in tags:
        # Find props with this tag that don't use already-selected players
        tagged_props = [
            p for p in validated_props 
            if tag in p.get('tags', []) and p['player'] not in used_players
        ]
        
        if tagged_props:
            # Select highest confidence prop with this tag
            chosen = max(tagged_props, key=lambda p: p.get('confidence', 0))
            chosen['reason'] = tag
            parlay.append(chosen)
            used_tags.add(tag)
            used_players.add(chosen['player'])
        else:
            # Fallback: Use any remaining prop if tag not found
            remaining_props = [
                p for p in validated_props 
                if p['player'] not in used_players
            ]
            if remaining_props:
                chosen = max(remaining_props, key=lambda p: p.get('confidence', 0))
                chosen['reason'] = f"{tag} (fallback)"
                parlay.append(chosen)
                used_tags.add(f"{tag}_fallback")
                used_players.add(chosen['player'])

    if not parlay or len(parlay) < 6:
        return {
            "error": f"Insufficient props for Pix6 construction. Found {len(parlay)}/6 legs.",
            "parlay": parlay,
            "total_confidence": 0.0,
            "tags_used": list(used_tags)
        }

    # Calculate metrics
    total_confidence = sum(p.get('confidence', 0) for p in parlay) / len(parlay)
    
    # Calculate expected parlay odds (assuming -110 per leg)
    parlay_odds = 2 ** len(parlay)  # Simplified: 6 legs ≈ 64x payout
    
    # Kelly-lite sizing: Risk 2-5% based on confidence
    if total_confidence >= 75:
        investment = 5.00
    elif total_confidence >= 70:
        investment = 4.00
    elif total_confidence >= 65:
        investment = 3.00
    else:
        investment = 2.00
    
    expected_value = investment * (parlay_odds - 1) * (total_confidence / 100)

    return {
        "parlay": parlay,
        "total_confidence": round(total_confidence, 2),
        "tags_used": list(used_tags),
        "investment": investment,
        "expected_value": round(expected_value, 2),
        "parlay_odds": parlay_odds,
        "num_legs": len(parlay)
    }


def add_tags_to_props(props: List[Dict[str, Any]], 
                      override_engine=None,
                      bias_report: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """
    Add strategic tags to props based on available data.
    
    Args:
        props: List of prop dicts
        override_engine: Optional ConfidenceOverrideEngine instance
        bias_report: Optional bias report from bias_tracker
    
    Returns:
        Props with 'tags' list added to each
    """
    for prop in props:
        tags = []
        
        # Tag 1: Matchup (if override engine available)
        if override_engine:
            eval_result = override_engine.evaluate(
                player={'name': prop.get('player', ''), 'team': prop.get('team', ''), 
                        'game_id': prop.get('game_id', ''), 'stadium': ''},
                prop_type=prop.get('market', ''),
                line=float(prop.get('line', 0)),
                model_projection=float(prop.get('line', 0)) * 1.1,  # Estimate
                venice_confidence=float(prop.get('confidence', 70))
            )
            if eval_result == "GREEN":
                tags.append("matchup")
        
        # Tag 2: Line discrepancy (low lines are easier)
        line_val = float(prop.get('line', 0))
        if line_val <= 2.5:
            tags.append("line_discrepancy")
        
        # Tag 3: Momentum (high confidence = momentum)
        confidence = float(prop.get('confidence', 0))
        if confidence >= 80:
            tags.append("momentum")
        
        # Tag 4: Reversal (UNDER picks in OVER-heavy slate)
        prediction = prop.get('prediction', 'OVER').upper()
        if prediction == "UNDER":
            tags.append("reversal")
        
        # Tag 5: Trend (specific markets with proven reliability)
        market = prop.get('market', '').lower()
        reliable_markets = ['receptions', 'receiving yards', 'rush yards', 'pass yards']
        if any(rm in market for rm in reliable_markets):
            tags.append("trend")
        
        # Tag 6: Instinct (medium confidence 65-75% = nuanced read)
        if 65 <= confidence <= 75:
            tags.append("instinct")
        
        prop['tags'] = tags
    
    return props


def format_pix6_output(result: Dict[str, Any]) -> str:
    """
    Format pix6 result as readable text.
    
    Args:
        result: Output from build_pix6_parlay()
    
    Returns:
        Formatted string for display
    """
    if 'error' in result:
        return f"❌ {result['error']}"
    
    output = []
    output.append("="*80)
    output.append("🎯 PIX6 PARLAY - ANCHOR-SKILL-TRIGGER STRATEGY")
    output.append("="*80)
    output.append(f"Total Confidence: {result['total_confidence']}%")
    output.append(f"Investment: ${result['investment']:.2f}")
    output.append(f"Expected Value: ${result['expected_value']:.2f}")
    output.append(f"Parlay Odds: {result['parlay_odds']}x")
    output.append("-"*80)
    
    for i, leg in enumerate(result['parlay'], 1):
        pred = leg.get('prediction', 'OVER').upper()
        pred_symbol = "O" if pred == "OVER" else "U"
        market_display = leg.get('market', '').replace('_', ' ').title()
        confidence = leg.get('confidence', 0)
        reason = leg.get('reason', 'unknown')
        
        output.append(
            f"{i}. [{reason.upper():20}] "
            f"{leg['player']:<24} {market_display:<20} "
            f"{pred_symbol}{leg['line']:<6} ({confidence:.1f}%)"
        )
    
    output.append("-"*80)
    output.append(f"Tags Used: {', '.join(result['tags_used'])}")
    output.append("="*80)
    
    return "\n".join(output)


# Example usage
if __name__ == "__main__":
    # Sample NFL props with tags
    sample_props = [
        {"player": "John Bates", "market": "receptions", "line": 1.5, 
         "prediction": "OVER", "confidence": 87.7, "team": "WAS",
         "tags": ["matchup", "line_discrepancy", "momentum"]},
        
        {"player": "Keon Coleman", "market": "receptions", "line": 2.5,
         "prediction": "OVER", "confidence": 85.5, "team": "BUF",
         "tags": ["matchup", "trend"]},
        
        {"player": "D.J. Moore", "market": "rush yards", "line": 24.5,
         "prediction": "OVER", "confidence": 64.7, "team": "CHI",
         "tags": ["instinct"]},
        
        {"player": "Kyle Pitts", "market": "receiving yards", "line": 19.5,
         "prediction": "UNDER", "confidence": 70.0, "team": "ATL",
         "tags": ["reversal", "trend"]},
        
        {"player": "Jayden Daniels", "market": "rush attempts", "line": 5.5,
         "prediction": "OVER", "confidence": 64.7, "team": "WAS",
         "tags": ["line_discrepancy", "instinct"]},
        
        {"player": "D'Andre Swift", "market": "receptions", "line": 3.0,
         "prediction": "OVER", "confidence": 85.5, "team": "CHI",
         "tags": ["matchup", "momentum"]},
    ]
    
    result = build_pix6_parlay(sample_props)
    print(format_pix6_output(result))
    
    # Show JSON output
    print("\n\nJSON Output:")
    import json
    print(json.dumps(result, indent=2, default=str))
