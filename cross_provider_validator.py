"""
Cross-Provider Validator
Compares props from a primary source (e.g., SportsDataIO CSV) against a secondary provider (e.g., PrizePicks)
to identify line discrepancies and validate props.
"""

import pandas as pd
import logging
from providers.prizepicks_provider import PrizePicksProvider

class CrossProviderValidator:
    def __init__(self):
        """Initializes the validator and the secondary provider."""
        logging.info("Initializing Cross-Provider Validator...")
        try:
            # This assumes the PrizePicks provider can be initialized.
            # It might require environment variables or other config.
            self.secondary_provider = PrizePicksProvider()
            self.provider_name = "PrizePicks"
            logging.info("✅ Successfully initialized PrizePicks provider for cross-validation.")
        except Exception as e:
            self.secondary_provider = None
            self.provider_name = "None"
            logging.error(f"❌ Failed to initialize PrizePicks provider: {e}. Cross-validation will be skipped.")

    def _normalize_market_name(self, market: str) -> str:
        """Normalizes market names for consistent matching."""
        market = market.lower().replace(" ", "_")
        # Add more specific mappings if needed
        mappings = {
            "passing_yds": "pass_yards",
            "rushing_yds": "rush_yards",
            "receiving_yds": "rec_yards",
            "pass_tds": "pass_touchdowns",
            "rush_tds": "rush_touchdowns",
            "rec_tds": "rec_touchdowns",
        }
        return mappings.get(market, market)

    def validate_dataframe(self, primary_df: pd.DataFrame, league: str) -> pd.DataFrame:
        """
        Validates a DataFrame of props against the secondary provider.

        Args:
            primary_df: The DataFrame of props from the primary source.
            league: The league to validate (e.g., "NFL", "MLB").

        Returns:
            The DataFrame with added validation columns.
        """
        if not self.secondary_provider:
            logging.warning("Skipping cross-validation as secondary provider is not available.")
            primary_df['is_validated'] = False
            primary_df['line_discrepancy'] = 0.0
            return primary_df

        logging.info(f"Fetching props from {self.provider_name} for {league} validation...")
        try:
            # Fetch props for the specified league, explicitly asking for live data.
            secondary_props_raw = self.secondary_provider.fetch_props(league=league, use_live_data=True)
            if not secondary_props_raw:
                raise ValueError(f"Received no {league} data from PrizePicks provider.")
        except Exception as e:
            logging.error(f"❌ Could not fetch {league} data from {self.provider_name}: {e}")
            primary_df['is_validated'] = False
            primary_df['line_discrepancy'] = 0.0
            return primary_df

        # Convert list of dicts to a DataFrame for easier lookup
        secondary_df = pd.DataFrame(secondary_props_raw)
        secondary_df['normalized_market'] = secondary_df['market'].apply(self._normalize_market_name)
        secondary_df['player_lower'] = secondary_df['player'].str.lower()

        logging.info(f"✅ Fetched {len(secondary_df)} {league} props from {self.provider_name}. Starting validation...")

        primary_df['is_validated'] = False
        primary_df['line_discrepancy'] = 0.0

        validated_count = 0
        for index, row in primary_df.iterrows():
            player_name = row['player'].lower()
            market_name = self._normalize_market_name(row['market'])
            primary_line = row['line']

            # Find a match in the secondary provider's data
            match = secondary_df[
                (secondary_df['player_lower'] == player_name) &
                (secondary_df['normalized_market'] == market_name)
            ]

            if not match.empty:
                secondary_line = match.iloc[0]['line']
                discrepancy = primary_line - secondary_line

                primary_df.at[index, 'is_validated'] = True
                primary_df.at[index, 'line_discrepancy'] = discrepancy
                validated_count += 1

        logging.info(f"✅ Cross-validation complete for {league}. Validated {validated_count} / {len(primary_df)} props against {self.provider_name}.")
        return primary_df

if __name__ == '__main__':
    # Example usage and test
    logging.basicConfig(level=logging.INFO)

    # Create a dummy primary DataFrame
    primary_data = {
        'player': ['Patrick Mahomes', 'Christian McCaffrey', 'Tyreek Hill', 'Nonexistent Player'],
        'market': ['Passing Yards', 'Rushing Yards', 'Receiving Yards', 'Sacks'],
        'line': [285.5, 80.5, 95.5, 0.5]
    }
    primary_df = pd.DataFrame(primary_data)

    # The PrizePicks provider stub will return sample data
    validator = CrossProviderValidator()
    validated_df = validator.validate_dataframe(primary_df)

    print("\n--- Validation Results ---")
    print(validated_df)
