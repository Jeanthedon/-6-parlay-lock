import pandas as pd
from typing import Dict, Any

class AdvancedConfidenceBooster:
    """
    Applies advanced, non-linear confidence boosts to props that meet
    a combination of strong positive indicators.
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initializes the booster with a configuration for what constitutes a "strong signal."
        
        Args:
            config (Dict[str, Any]): Configuration for boost triggers.
        """
        self.config = config or {
            "mandatory_checks_threshold": 0.6,  # Lowered from 0.8
            "override_engine_signal": "GREEN",
            "game_script_threshold": 1.0,       # Lowered from 2.0
            "base_confidence_threshold": 65.0,
            "combo_boost_amount": 7.5
        }

    def boost_confidence(self, prop_data: pd.Series) -> float:
        """
        Determines if a prop qualifies for a significant boost and returns the boost amount.

        Args:
            prop_data (pd.Series): A row from the props DataFrame containing all necessary data.

        Returns:
            float: The boost amount to be added to the confidence score.
        """
        
        # Extract data from the series
        mandatory_pass_rate = prop_data.get('mandatory_checks_pass_rate', 0.0)
        override_signal = prop_data.get('override_signal', 'NEUTRAL')
        game_script_adjustment = prop_data.get('game_script_adjustment', 0.0)
        base_confidence = prop_data.get('confidence', 0.0)

        # Check if all conditions for the combo boost are met
        passes_mandatory = mandatory_pass_rate >= self.config["mandatory_checks_threshold"]
        is_green_signal = override_signal == self.config["override_engine_signal"]
        has_strong_script = game_script_adjustment >= self.config["game_script_threshold"]
        is_high_base_conf = base_confidence >= self.config["base_confidence_threshold"]

        if passes_mandatory and is_green_signal and has_strong_script and is_high_base_conf:
            return self.config["combo_boost_amount"]
        
        return 0.0
