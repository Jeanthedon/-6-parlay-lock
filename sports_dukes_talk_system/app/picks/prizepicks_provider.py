import os
from typing import List, Dict

from .provider_base import PropsProviderBase

class PrizePicksProvider(PropsProviderBase):
    def __init__(self):
        # In future: Oxylabs / Playwright flow can be placed here.
        self.enabled = True

    def fetch_props(self, league: str) -> List[Dict]:
        # TODO: Implement real PrizePicks scraping here.
        return []
