import os
import logging
import json
from typing import List, Dict, Any

# Use a direct import, as the main script's path is the root
from real_prizepicks_scraper_v2 import RealPrizePicksScraper
from .provider_base import PropsProviderBase

class PrizePicksProvider(PropsProviderBase):
    def __init__(self, sample_data_path: str = "data/prizepicks_sample_data.json"):
        self.enabled = True
        self.sample_data_path = sample_data_path
        self.scraper = RealPrizePicksScraper()

    def fetch_props(self, league: str, use_live_data: bool = True) -> List[Dict[str, Any]]:
        """
        Fetches props for a given league.
        
        Args:
            league (str): The league to fetch props for (e.g., "NFL").
            use_live_data (bool): If True, attempts to fetch live data. 
                                  If False or if live fetch fails, falls back to sample data.
        """
        if use_live_data and league.upper() == 'NFL':
            logging.info(f"Attempting to fetch LIVE props from PrizePicks for {league}...")
            try:
                live_props_df = self.scraper.fetch_nfl_props()
                if not live_props_df.empty:
                    logging.info(f"✅ Successfully fetched {len(live_props_df)} live props from PrizePicks.")
                    # Convert DataFrame to the expected List[Dict] format
                    return live_props_df.to_dict('records')
                else:
                    logging.warning("Live fetch returned no props. Falling back to sample data.")
            except Exception as e:
                logging.error(f"Error fetching live PrizePicks data: {e}. Falling back to sample data.")
        
        # Fallback to stubbed/sample data
        logging.info(f"Fetching STUBBED props from PrizePicks for {league} from {self.sample_data_path}...")
        if os.path.exists(self.sample_data_path):
            try:
                with open(self.sample_data_path, 'r') as f:
                    data: List[Dict[str, Any]] = json.load(f)
                    return data
            except Exception as e:
                logging.error(f"Error loading sample data from {self.sample_data_path}: {e}")
                return []
        else:
            logging.warning(f"Sample data file not found: {self.sample_data_path}")
            return []
