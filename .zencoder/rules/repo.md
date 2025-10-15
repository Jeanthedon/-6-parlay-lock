---
description: Repository Information Overview
alwaysApply: true
---

# 6-Parlay Lock System Information

## Summary
A sports betting optimization system that generates exactly 6 non-overlapping parlays with confidence-weighted stakes. The system implements a zero-overlap strategy to prevent cascade failures and uses graduated betting based on confidence levels. It includes a conversational betting assistant (Sports Dukes Talk System) that provides natural language interaction with the betting system.

## Structure
- **Python Scripts**: Main betting system implementation files (optimized_6_parlay_system.py, etc.)
- **sports_dukes_talk_system/**: Conversational betting assistant with FastAPI backend
- **scripts/**: Utility scripts for data fetching and processing
- **data/**: Configuration and override data storage
- **deployment_results/**: Generated parlays and betting recommendations
- **logs/**: System logs and Kelly criterion visualizations

## Language & Runtime
**Language**: Python
**Version**: 3.13.5
**Package Manager**: pip
**Virtual Environment**: .venv

## Dependencies
**Main Dependencies**:
- pandas, numpy: Data manipulation and numerical operations
- fastapi, uvicorn: API server for the Sports Dukes Talk System
- pydantic: Data validation and settings management
- python-dotenv: Environment variable management

**Project Components**:
- **Optimized 6-Parlay System**: Core betting strategy implementation
- **Confidence Override Engine**: Evaluates picks through multiple validation layers
- **Game Script Analyzer**: Analyzes game context for better predictions
- **Sports Dukes Talk System**: Conversational interface to the betting system

## Build & Installation
```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies for Sports Dukes Talk System
pip install -r sports_dukes_talk_system/requirements.txt

# Run the main betting system
python3 optimized_6_parlay_system.py

# Run the Sports Dukes Talk CLI
python3 sports_dukes_talk_system/app/main.py

# Run the Sports Dukes Talk API server
cd sports_dukes_talk_system
uvicorn app.api.server:app --host 0.0.0.0 --port 8000 --reload
```

## Testing
**Test Files**:
- test_safeguards_integration.py: Tests for betting safeguards
- test_intelligence_scoring.py: Tests for intelligence scoring system

**Run Command**:
```bash
python3 test_safeguards_integration.py
python3 test_intelligence_scoring.py
```

## Usage
The system takes CSV input with player props and confidence levels, then generates 6 optimized parlays with graduated stakes:

1. **Input**: CSV with player, market, line, prediction, confidence, team
2. **Processing**: Applies trap filters, sorts by confidence, builds non-overlapping parlays
3. **Output**: Generates betting sheets and detailed reports in deployment_results/

The Sports Dukes Talk System provides a conversational interface with commands like:
- "what's hittin today nfl" - returns precision 2-3 leg parlays
- "build a 3-leg for nfl" - forces 3-leg parlays
- "bankroll" - shows bankroll information
- "log win/loss" - records betting results