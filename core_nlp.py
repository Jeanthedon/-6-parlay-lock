#!/usr/bin/env python3
"""
NLP Intent Parser - Simple pattern matching for betting commands
"""

import re
from typing import Tuple, Dict

def parse_intent(query: str) -> Tuple[str, Dict[str, str]]:
    """
    Parse natural language query into intent + slots
    
    Returns: (intent_name, {slot: value})
    """
    q = query.lower().strip()
    slots: Dict[str, str] = {}
    
    # Quit
    if q in ['quit', 'exit', 'bye', 'q']:
        return ("quit", {})
    
    # Help
    if q in ['help', '?', 'commands']:
        return ("help", {})
    
    # Bankroll
    if 'bankroll' in q or 'balance' in q or 'money' in q:
        return ("bankroll", {})
    
    # Log win/loss
    if 'log' in q and ('win' in q or 'won' in q):
        amount_match = re.search(r'(\d+(?:\.\d+)?)', q)
        if amount_match:
            slots['amount'] = amount_match.group(1)
        return ("log_win", slots)
    
    if 'log' in q and ('loss' in q or 'lost' in q or 'lose' in q):
        amount_match = re.search(r'(\d+(?:\.\d+)?)', q)
        if amount_match:
            slots['amount'] = amount_match.group(1)
        return ("log_loss", slots)
    
    # Extract league
    for league in ['mlb', 'nfl', 'nba', 'nhl', 'baseball', 'football', 'basketball', 'hockey']:
        if league in q:
            slots['league'] = league
            break
    
    # Specific: Build PIX6 parlay (6-leg Anchor-Skill-Trigger)
    if any(word in q for word in ['pix6', 'pix 6', 'anchor', 'trigger']):
        return ("build_pix6", slots)
    
    # Specific: Build NFL EV parlays (more specific than generic generate)
    if ('nfl' in q) and (('parlay' in q) or ('parlays' in q)) and any(w in q for w in ['build', 'generate', 'show', "what's", 'whats']):
        return ("build_nfl_parlays", slots)

    # Generate parlays
    if any(word in q for word in ['hittin', 'locks', 'plays', 'build', 'show', 'generate', 'parlay']):
        return ("generate_parlays", slots)
    
    # Default
    return ("unknown", slots)
