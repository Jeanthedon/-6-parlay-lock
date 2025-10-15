import os
from typing import List, Dict

from .provider_base import PropsProviderBase

class VeniceProvider(PropsProviderBase):
    def __init__(self):
        self.api_key = os.getenv("VENICE_API_KEY")

    def fetch_props(self, league: str) -> List[Dict]:
        # TODO: Implement real Venice call if self.api_key is set.
        # For now, return empty to allow fallback to sample.
        return []
