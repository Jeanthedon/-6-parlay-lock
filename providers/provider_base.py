from typing import List, Dict

class PropsProviderBase:
    def fetch_props(self, league: str) -> List[Dict]:
        raise NotImplementedError
