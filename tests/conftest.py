"""
Pytest configuration and shared fixtures
"""

import pytest
import pandas as pd
import numpy as np
import os
import json
import tempfile
from typing import Dict, Any, List


@pytest.fixture
def sample_prop_pool() -> pd.DataFrame:
    """
    Generate sample prop pool for testing
    Mimics structure of data/nfl_props.csv
    """
    np.random.seed(42)
    
    players = [
        "Tez Johnson", "Geno Smith", "Troy Franklin", "Joe Flacco",
        "Deebo Samuel", "Jakobi Meyers", "Kendre Miller", "Jeremy McNichols",
        "Van Jefferson", "Kyren Williams", "Bam Knight", "Cameron Ward",
        "Rachaad White", "C.J. Stroud", "Courtland Sutton", "Tua Tagovailoa",
        "Kyle Pitts", "Keenan Allen", "Jayden Daniels", "Kenneth Gainwell"
    ]
    
    markets = [
        "Rushing Yards", "Receiving Yards", "Receptions", "Passing Yards",
        "Passing Interceptions", "Fantasy Points", "Total Yards", "Rushing Attempts",
        "Passing Completions", "Pass Attempts"
    ]
    
    data = []
    for i in range(100):
        player = np.random.choice(players)
        market = np.random.choice(markets)
        
        # Confidence in 60-68% range (realistic sportsbook distribution)
        confidence = np.random.uniform(60.0, 68.0)
        
        # Line value depends on market
        if "Yards" in market:
            line = np.random.choice([0.5, 1.5, 2.5, 3.5, 4.5, 10.5, 20.5, 30.5, 40.5, 50.5])
        elif "Attempts" in market or "Completions" in market:
            line = np.random.choice([0.5, 1.5, 2.5, 3.5, 4.5, 10.5, 15.5, 20.5])
        elif "Receptions" in market:
            line = np.random.choice([0.5, 1.5, 2.5, 3.5, 4.5, 5.5])
        elif "Interceptions" in market:
            line = np.random.choice([0.5, 1.5])
        else:
            line = np.random.choice([0.5, 5.5, 10.5, 15.5, 20.5])
        
        # Prediction (60% over, 40% under for slight bias)
        prediction = "O" if np.random.random() < 0.6 else "U"
        
        data.append({
            'player': player,
            'market': market,
            'line': line,
            'confidence': confidence,
            'prediction': prediction,
            'team': f"TEAM{i % 10}",
            'game_id': f"NFL-202510{13 + (i % 7)}"
        })
    
    return pd.DataFrame(data)


@pytest.fixture
def high_confidence_props(sample_prop_pool: pd.DataFrame) -> pd.DataFrame:
    """Props with 62%+ confidence for high-confidence tier testing"""
    return sample_prop_pool[sample_prop_pool['confidence'] >= 62.0].copy()


@pytest.fixture
def flex_props(sample_prop_pool: pd.DataFrame) -> pd.DataFrame:
    """Props with 55-62% confidence for FLEX tier testing"""
    return sample_prop_pool[
        (sample_prop_pool['confidence'] >= 55.0) & 
        (sample_prop_pool['confidence'] < 62.0)
    ].copy()


@pytest.fixture
def temp_performance_history(tmp_path):
    """Create temporary performance history file"""
    history_file = tmp_path / "performance_history.json"
    
    initial_data = {
        'created': '2025-10-01T00:00:00',
        'last_updated': '2025-10-01T00:00:00',
        'parlays': [],
        'summary': {
            'total_wagered': 0.0,
            'total_won': 0.0,
            'net_profit': 0.0,
            'roi_percentage': 0.0,
            'parlays_won': 0,
            'parlays_lost': 0,
            'win_rate': 0.0
        }
    }
    
    with open(history_file, 'w') as f:
        json.dump(initial_data, f, indent=2)
    
    return str(history_file)


@pytest.fixture
def sample_parlay_legs() -> List[Dict[str, Any]]:
    """Generate sample parlay legs for testing"""
    return [
        {
            'player': 'Tez Johnson',
            'market': 'Rushing Yards',
            'line': 0.5,
            'prediction': 'O',
            'confidence': 60.5,
            'hit': True
        },
        {
            'player': 'Geno Smith',
            'market': 'Passing Interceptions',
            'line': 0.5,
            'prediction': 'O',
            'confidence': 65.0,
            'hit': True
        },
        {
            'player': 'Troy Franklin',
            'market': 'Rushing Yards',
            'line': 0.5,
            'prediction': 'O',
            'confidence': 60.5,
            'hit': False
        },
        {
            'player': 'Joe Flacco',
            'market': 'Passing Interceptions',
            'line': 0.5,
            'prediction': 'O',
            'confidence': 65.0,
            'hit': True
        }
    ]


@pytest.fixture
def sample_used_keys() -> set:
    """Sample set of used player|market keys"""
    return {
        'Tez Johnson|Rushing Yards',
        'Geno Smith|Passing Interceptions',
        'Troy Franklin|Rushing Yards',
        'Joe Flacco|Passing Interceptions'
    }


@pytest.fixture
def mock_result_file(tmp_path) -> str:
    """Create mock THE_BEST_approved result file"""
    result_file = tmp_path / "THE_BEST_approved_20251017_120000.json"
    
    data = {
        'date': '2025-10-17T12:00:00',
        'high_confidence_count': 3,
        'flex_count': 3,
        'total_approved': 6,
        'rejected_count': 0,
        'total_stake': 15.05,
        'parlays': [
            {
                'name': 'THE FORTRESS',
                'stake': 5.0,
                'combined_probability': 15.46455625,
                'legs': [
                    {'player': 'Tez Johnson', 'market': 'Rushing Yards', 
                     'line': 0.5, 'prediction': 'O', 'confidence': 60.5},
                    {'player': 'Geno Smith', 'market': 'Passing Interceptions', 
                     'line': 0.5, 'prediction': 'O', 'confidence': 65.0},
                    {'player': 'Troy Franklin', 'market': 'Rushing Yards', 
                     'line': 0.5, 'prediction': 'O', 'confidence': 60.5},
                    {'player': 'Joe Flacco', 'market': 'Passing Interceptions', 
                     'line': 0.5, 'prediction': 'O', 'confidence': 65.0}
                ]
            },
            {
                'name': 'FLEX ELITE',
                'stake': 1.35,
                'combined_probability': 14.75,
                'legs': [
                    {'player': 'Van Jefferson', 'market': 'Total Yards', 
                     'line': 20.5, 'prediction': 'O', 'confidence': 62.0},
                    {'player': 'Kyren Williams', 'market': 'Fantasy Points', 
                     'line': 10.5, 'prediction': 'O', 'confidence': 62.0},
                    {'player': 'Bam Knight', 'market': 'Receiving Yards', 
                     'line': 5.5, 'prediction': 'O', 'confidence': 62.0},
                    {'player': 'Cameron Ward', 'market': 'Rushing Yards', 
                     'line': 0.5, 'prediction': 'U', 'confidence': 62.0}
                ]
            }
        ]
    }
    
    with open(result_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    return str(result_file)
