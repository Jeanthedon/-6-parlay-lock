# 6 Parlay Lock System - API Documentation

**Version:** 2.0  
**Last Updated:** October 18, 2025

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Core Classes](#core-classes)
3. [Data Models](#data-models)
4. [Conversational Interface](#conversational-interface)
5. [Configuration](#configuration)
6. [Advanced Features](#advanced-features)
7. [Examples](#examples)

---

## Quick Start

### Installation

```bash
# Install dependencies
pip install pandas numpy python-dotenv fastapi uvicorn pydantic

# Verify installation
python3 definitive_health_check.py
```

### Basic Usage

```python
from optimized_6_parlay_system import OptimizedSixParlaySystem

# Initialize system
system = OptimizedSixParlaySystem()

# Load NFL data and generate parlays
df = system.load_and_prepare_data(use_live_data=False, league="NFL")
parlays, final_df = system.run_system(df, league="NFL")

# Display results
system.display_and_save_results(parlays, final_df)
```

### CLI Usage

```bash
# Generate 6 parlays for NFL
python3 optimized_6_parlay_system.py

# Use conversational interface
python3 talk_to_system.py

# Run automated tests
python3 run_tests.py
```

---

## Core Classes

### `OptimizedSixParlaySystem`

The main orchestrator for generating 6 strategically-weighted parlays with zero overlap.

#### Constructor

```python
OptimizedSixParlaySystem(
    legs_per_parlay: int = 4,
    use_advanced_risk: bool = True,
    use_bias_tracker: bool = True,
    use_mandatory_checks: bool = True
)
```

**Parameters:**
- `legs_per_parlay` (int): Number of legs per parlay (default: 4)
- `use_advanced_risk` (bool): Enable advanced risk management (default: True)
- `use_bias_tracker` (bool): Enable bias detection and balancing (default: True)
- `use_mandatory_checks` (bool): Enable data validation checks (default: True)

**Attributes:**
- `stake_distribution` (List[float]): Fixed stakes [5.00, 4.00, 3.50, 3.00, 2.50, 2.00]
- `confidence_tiers` (Dict[int, float]): Minimum confidence thresholds per tier
- `TIER_CONFIG` (Dict): Configuration for each parlay tier

#### Key Methods

##### `load_data(csv_file: str) -> pd.DataFrame`

Load betting data from CSV with automatic trap filters.

**Parameters:**
- `csv_file` (str): Path to CSV file

**Returns:**
- `pd.DataFrame`: Loaded and filtered data

**Example:**
```python
df = system.load_data("data/nfl_props.csv")
```

##### `run_system(df: pd.DataFrame, league: str) -> Tuple[List[Dict], pd.DataFrame]`

Execute the complete parlay generation pipeline.

**Parameters:**
- `df` (pd.DataFrame): Input data
- `league` (str): League identifier ("NFL", "MLB", etc.)

**Returns:**
- Tuple of (parlays list, processed DataFrame)

**Example:**
```python
parlays, final_df = system.run_system(df, league="NFL")
```

##### `build_six_parlays(df: pd.DataFrame) -> List[Dict[str, Any]]`

Build 6 parlays based on confidence tiers with zero overlap.

**Parameters:**
- `df` (pd.DataFrame): Processed data with adjusted confidences

**Returns:**
- List of parlay dictionaries

**Parlay Structure:**
```python
{
    "parlay_name": "THE FORTRESS",
    "stake": 5.0,
    "legs": [
        {
            "player_name": "Josh Allen",
            "market": "Passing Yards",
            "prediction": "OVER",
            "line": 250.5,
            "confidence": 82.3
        },
        # ... more legs
    ],
    "total_probability": 45.2,
    "average_confidence": 80.1
}
```

##### `kelly_stake_sizing(parlay_confidence: float, tier: int, parlay_odds: float = 3.0) -> float`

Calculate optimal stake using Kelly Criterion.

**Parameters:**
- `parlay_confidence` (float): Combined parlay confidence (0-100)
- `tier` (int): Parlay tier (1-6)
- `parlay_odds` (float): Expected parlay odds

**Returns:**
- float: Recommended stake amount

---

## Data Models

### `Leg` (NamedTuple)

Represents a single prop bet within a parlay.

```python
from models.parlay import Leg

leg = Leg(
    player="Josh Allen",
    team="BUF",
    game_id="BUF@MIA",
    prop_type="passing_yards",
    side="OVER",
    line=250.5,
    venice_conf=75.0,
    model_projection=265.3,
    edge=0.15,
    book_diff=-0.5,
    override="GREEN",
    variance="low",
    trust_tier="CERTIFIED",
    flags=(),
    stadium="Hard Rock Stadium",
    opponent="MIA"
)
```

**Fields:**
- `player` (str): Player name
- `team` (str): Player's team code
- `game_id` (str): Game identifier
- `prop_type` (str): Type of prop (e.g., "receptions", "rushing_yards")
- `side` (str): "OVER" or "UNDER"
- `line` (float): Betting line value
- `venice_conf` (float): Confidence from Venice AI
- `model_projection` (float): Model's projected value
- `edge` (float): Calculated edge (0-1)
- `book_diff` (float): Difference from book lines
- `override` (str): Override signal ("GREEN", "YELLOW", "RED")
- `variance` (str): Variance level ("low", "medium", "high")
- `trust_tier` (str): Trust classification ("CERTIFIED", "PROVEN", "EMERGING")
- `flags` (Tuple): Alert flags
- `stadium` (str): Game venue
- `opponent` (str): Opponent team code

---

## Conversational Interface

### Intent Parsing

The system supports natural language commands via `core_nlp.py`.

#### Available Commands

| Command | Intent | Description |
|---------|--------|-------------|
| `bankroll` | `bankroll` | Show current bankroll status |
| `quit` / `exit` | `quit` | Exit the interface |
| `help` | `help` | Show available commands |
| `what's hittin today nfl` | `generate_parlays` | Generate 6 parlays for NFL |
| `build nfl parlays` | `build_nfl_parlays` | Build EV-optimized parlays |
| `log win 250` | `log_win` | Record a winning bet |
| `log loss 50` | `log_loss` | Record a losing bet |
| `kelly on` | `toggle_kelly` | Enable Kelly sizing |
| `kelly off` | `toggle_kelly` | Disable Kelly sizing |

### Usage Example

```python
from core_nlp import parse_intent

# Parse user input
intent, slots = parse_intent("what's hittin today nfl")

# Result:
# intent = "generate_parlays"
# slots = {"league": "NFL"}
```

### Memory System

State is persisted via `core_memory.py`.

```python
from core_memory import load_memory, save_memory, log_result

# Load current state
memory = load_memory()
# Returns: {'bankroll': 1500.0, 'total_wins': 0, 'total_losses': 0}

# Update bankroll
log_result("win", 250.0)  # Record a $250 win

# Save custom state
save_memory({'bankroll': 2000.0, 'total_wins': 1, 'total_losses': 0})
```

---

## Configuration

### Tier Configuration

```python
TIER_CONFIG = {
    "Tier 1": {"min_confidence": 80, "max_confidence": 101, "stake": 5.0, "name": "THE FORTRESS"},
    "Tier 2": {"min_confidence": 75, "max_confidence": 80, "stake": 4.0, "name": "THE CRUSHER"},
    "Tier 3": {"min_confidence": 70, "max_confidence": 75, "stake": 3.5, "name": "MIXED EXCELLENCE"},
    "Tier 4": {"min_confidence": 65, "max_confidence": 70, "stake": 3.0, "name": "THE PRODUCER"},
    "Tier 5": {"min_confidence": 60, "max_confidence": 65, "stake": 2.5, "name": "VALUE STACK"},
    "Tier 6": {"min_confidence": 55, "max_confidence": 60, "stake": 2.0, "name": "SNEAKY CORNERS"}
}
```

### Override Engine Configuration

Located in `data/override/calibration_config.json`:

```json
{
  "global_multiplier": 0.98,
  "confidence_adjustments": {
    "weather_penalty": -5.0,
    "momentum_boost": 3.0,
    "trap_penalty": -10.0
  },
  "thresholds": {
    "green_threshold": 0.7,
    "yellow_threshold": 0.55,
    "red_threshold": 0.45
  }
}
```

---

## Advanced Features

### Cross-Provider Validation

Validates props against PrizePicks for line discrepancies.

```python
from cross_provider_validator import CrossProviderValidator

validator = CrossProviderValidator()
validated_df = validator.validate_dataframe(df, league="NFL")

# Adds columns:
# - is_validated: bool
# - line_discrepancy: float
# - prizepicks_line: float
```

### Bias Tracking

Prevents systematic over/under bias.

```python
from bias_tracker import BiasTracker

tracker = BiasTracker(threshold=0.60)
balanced_df = tracker.auto_balance_predictions(df)

# Automatically adjusts predictions if bias > 60%
```

### Mandatory Checks

Validates props against 5 data sources.

```python
from mandatory_checks_integration import MandatoryChecks

checks = MandatoryChecks()
validated_df, results = checks.validate_props(df, verbose=True)

# Checks:
# 1. Recent Performance
# 2. Home/Away Splits
# 3. H2H Matchups
# 4. Injury Status
# 5. Weather Conditions
```

---

## Examples

### Example 1: Generate Parlays with Custom Configuration

```python
from optimized_6_parlay_system import OptimizedSixParlaySystem

# Initialize with custom settings
system = OptimizedSixParlaySystem(
    legs_per_parlay=3,  # 3-leg parlays
    use_advanced_risk=True,
    use_bias_tracker=True,
    use_mandatory_checks=True
)

# Enable Kelly sizing
system.use_kelly_sizing = True
system.total_bankroll = 5000.0

# Load and process data
df = system.load_data("data/nfl_props.csv")
parlays, final_df = system.run_system(df, league="NFL")

# Save results
system.display_and_save_results(parlays, final_df)
```

### Example 2: Conversational Interface

```python
from talk_to_system import main

# Start interactive session
main()

# User inputs:
# > what's hittin today nfl
# > bankroll
# > log win 250
# > quit
```

### Example 3: Testing a Single Component

```python
import unittest
from tests.test_core_system import TestOptimizedSixParlaySystem

# Run specific test
suite = unittest.TestLoader().loadTestsFromTestCase(TestOptimizedSixParlaySystem)
runner = unittest.TextTestRunner(verbosity=2)
result = runner.run(suite)
```

### Example 4: Custom Data Processing

```python
import pandas as pd
from optimized_6_parlay_system import OptimizedSixParlaySystem

# Load custom data
df = pd.read_csv("my_props.csv")

# Initialize system
system = OptimizedSixParlaySystem(use_advanced_risk=False)

# Calculate adjusted confidences
df = system.calculate_all_adjusted_confidences(df)

# Select plays for specific tier
selected_plays, remaining = system.select_plays_for_tier(
    tier_name="Tier 1",
    min_conf=80.0,
    max_conf=100.0,
    num_plays=4,
    available_plays_df=df
)

# Build custom parlay
from parlay_builder import ParlayBuilder
builder = ParlayBuilder()
parlay = builder.build_parlay(selected_plays, stake=10.0, name="Custom Parlay")
```

---

## Error Handling

### Common Errors and Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `ImportError: Leg not found` | Models not imported correctly | Use `from models.parlay import Leg` |
| `FileNotFoundError: nfl_props.csv` | Data file missing | Verify file path or create sample data |
| `TypeError: total_bankroll` | Incorrect initialization | Use `use_advanced_risk=False` |
| `ValueError: insufficient plays` | Not enough data for tier | Lower confidence threshold or add more props |

### Logging

The system uses Python's built-in `logging` module:

```python
import logging

# Set logging level
logging.basicConfig(level=logging.DEBUG)

# Run system with detailed logs
system = OptimizedSixParlaySystem()
```

---

## Testing

### Run All Tests

```bash
python3 run_tests.py
```

### Run Specific Test Suite

```bash
# Core system tests only
python3 tests/test_core_system.py

# Conversational interface tests only
python3 tests/test_conversational_interface.py
```

### Test Coverage

Current test coverage:
- **Core Parlay System:** 100%
- **Data Models:** 100%
- **Conversational Interface:** 85%
- **Data Loading:** 100%

---

## Performance Considerations

### Optimization Tips

1. **Disable unused features** for faster execution:
   ```python
   system = OptimizedSixParlaySystem(
       use_advanced_risk=False,
       use_bias_tracker=False,
       use_mandatory_checks=False
   )
   ```

2. **Limit data size**:
   ```python
   df = df.head(500)  # Test with smaller dataset
   ```

3. **Cache results**:
   ```python
   parlays, final_df = system.run_system(df, league="NFL")
   final_df.to_pickle("cached_results.pkl")  # Save processed data
   ```

---

## Support & Contributing

### Getting Help

1. Check the [SYSTEM_GRADE_REPORT.md](SYSTEM_GRADE_REPORT.md) for system status
2. Review [copilot-instructions.md](.github/copilot-instructions.md) for architecture details
3. Run `python3 definitive_health_check.py` to diagnose issues

### Reporting Issues

When reporting issues, include:
- Python version (`python3 --version`)
- Error message and stack trace
- Minimal reproducible example
- Output of `definitive_health_check.py`

---

**Last Updated:** October 18, 2025  
**Version:** 2.0  
**Status:** Production Ready ✅
