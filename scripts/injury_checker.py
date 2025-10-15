#!/usr/bin/env python3
"""
ESPN Injury Report - Fetch current NFL injury status
"""

import requests
from typing import Dict, Set

class InjuryChecker:
    """Check player injury status from ESPN"""
    
    def __init__(self):
        self.base_url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl"
    
    def get_injuries(self, team_abbr: str = None) -> Dict[str, str]:
        """
        Get injury report for all teams or specific team
        Returns: {player_name: status} where status is like 'Out', 'Doubtful', 'Questionable', 'IR'
        """
        injuries = {}
        
        try:
            # Get current scoreboard which includes injury data
            url = f"{self.base_url}/scoreboard"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            events = data.get('events', [])
            
            for event in events:
                competitions = event.get('competitions', [])
                for comp in competitions:
                    competitors = comp.get('competitors', [])
                    
                    for team in competitors:
                        team_abb = team.get('team', {}).get('abbreviation', '')
                        
                        # Skip if we're filtering by team
                        if team_abbr and team_abb != team_abbr:
                            continue
                        
                        # Get injuries for this team
                        team_injuries = team.get('injuries', [])
                        
                        for injury in team_injuries:
                            athlete = injury.get('athlete', {})
                            player_name = athlete.get('displayName', '')
                            status = injury.get('status', {}).get('type', 'Unknown')
                            
                            injuries[player_name] = status
            
            return injuries
            
        except Exception as e:
            print(f"❌ Error fetching injuries: {e}")
            return {}
    
    def get_all_unavailable_players(self) -> Set[str]:
        """
        Get set of all players who are OUT, IR, or otherwise unavailable
        """
        injuries = self.get_injuries()
        
        unavailable_statuses = {'Out', 'IR', 'Suspended', 'PUP', 'NFI'}
        unavailable = set()
        
        for player, status in injuries.items():
            if status in unavailable_statuses:
                unavailable.add(player)
        
        return unavailable
    
    def is_player_available(self, player_name: str) -> bool:
        """Check if a specific player is available to play"""
        injuries = self.get_injuries()
        
        if player_name not in injuries:
            return True  # Not on injury report
        
        status = injuries[player_name]
        unavailable_statuses = {'Out', 'IR', 'Suspended', 'PUP', 'NFI'}
        
        return status not in unavailable_statuses


def check_current_injuries():
    """Check current NFL injury report"""
    checker = InjuryChecker()
    
    print("\n🏥 NFL INJURY REPORT")
    print("=" * 80)
    
    injuries = checker.get_injuries()
    
    if not injuries:
        print("❌ No injury data available")
        return
    
    # Group by status
    by_status = {}
    for player, status in injuries.items():
        if status not in by_status:
            by_status[status] = []
        by_status[status].append(player)
    
    # Show by severity
    priority_order = ['Out', 'IR', 'Doubtful', 'Questionable', 'Probable']
    
    for status in priority_order:
        if status in by_status:
            players = by_status[status]
            print(f"\n🚨 {status.upper()} ({len(players)} players):")
            for player in sorted(players):
                print(f"   {player}")
    
    # Check our specific players
    print("\n" + "=" * 80)
    print("🔍 CHECKING OUR PARLAY PLAYERS:")
    print("=" * 80)
    
    our_players = [
        "Tyreek Hill", "Christian McCaffrey", "Cooper Kupp",
        "Travis Kelce", "Patrick Mahomes", "Josh Allen",
        "Amon-Ra St. Brown", "CeeDee Lamb"
    ]
    
    for player in our_players:
        if player in injuries:
            status = injuries[player]
            if status in ['Out', 'IR']:
                print(f"❌ {player:25s} {status:15s} - REMOVE FROM PROPS")
            else:
                print(f"⚠️  {player:25s} {status:15s} - USE WITH CAUTION")
        else:
            print(f"✅ {player:25s} {'Healthy':15s} - OK TO USE")


if __name__ == "__main__":
    check_current_injuries()
