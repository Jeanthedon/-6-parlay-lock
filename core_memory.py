#!/usr/bin/env python3
"""
Memory Manager - Track wins/losses and bankroll
"""

import json
import os
from typing import Dict, Any

MEMORY_FILE = "app_memory.json"

def load_memory() -> Dict[str, Any]:
    """Load memory from JSON file"""
    if not os.path.exists(MEMORY_FILE):
        return {
            'bankroll': 1500.0,
            'total_wins': 0,
            'total_losses': 0,
            'win_amount': 0.0,
            'loss_amount': 0.0,
            'history': []
        }
    
    try:
        with open(MEMORY_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return {
            'bankroll': 1500.0,
            'total_wins': 0,
            'total_losses': 0,
            'win_amount': 0.0,
            'loss_amount': 0.0,
            'history': []
        }

def save_memory(memory: Dict[str, Any]):
    """Save memory to JSON file"""
    with open(MEMORY_FILE, 'w') as f:
        json.dump(memory, f, indent=2)

def log_result(result_type: str, amount: float):
    """Log a win or loss"""
    memory = load_memory()
    
    if result_type == "win":
        memory['total_wins'] += 1
        memory['win_amount'] += amount
        memory['bankroll'] += amount
    elif result_type == "loss":
        memory['total_losses'] += 1
        memory['loss_amount'] += amount
        memory['bankroll'] -= amount
    
    memory['history'].append({
        'type': result_type,
        'amount': amount,
        'timestamp': str(__import__('datetime').datetime.now())
    })
    
    save_memory(memory)
