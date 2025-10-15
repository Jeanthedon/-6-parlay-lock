#!/usr/bin/env python3
"""
LIVE DATA COLLECTOR - Real PrizePicks Props with Big-3 Filtering
Gets actual live props from PrizePicks API (no mocks)
Enhanced with robust included relationships parsing and MLB/NFL/NBA filtering
"""

import requests
import json
import pandas as pd
from datetime import datetime
import time
import re
from typing import List, Dict, Any, Optional

class LiveDataCollector:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Referer': 'https://app.prizepicks.com/'
        })
        
        # Big-3 filtering patterns (your improved rules)
        self._setup_big3_filters()
    
    def _setup_big3_filters(self):
        """Setup Big-3 league classification patterns"""
        neg_kw = [
            'fouls','cards','tackles','offsides','shots on target','shots on ta','shots on go','shots on goal','shots',
            'goal + assist','goals','goalie saves','saves','map','season','league','corners','penalties',
            'break points','aces','double faults','frames','sets','games','takedowns','total rounds','submission','knockdowns'
        ]
        mlb_kw = [
            'pitcher strikeouts','strikeouts','pitching outs','outs recorded','hits allowed','earned runs','walks allowed',
            'pitches thrown','pitch count','total bases','home runs','rbis','rbi','runs','singles','doubles','triples',
            'h+r+rbi','hits+runs+rbi','hits'
        ]
        nfl_kw = [
            'pass yards','passing yards','rush yards','rushing yards','rec yards','receiving yards','receptions','pass tds',
            'pass touchdowns','rush tds','rec tds','rush+rec td','longest rush','longest reception','rush attempts',
            'pass attempts','completions','interceptions','sacks','field goals made','fg made','pat made','kicking points'
        ]
        nba_strong_kw = [
            '3pt made','3-pt made','3pt','three pointers made','free throws made','ft made','blocks','steals','turnovers',
            'pts+rebs+ast','points+rebounds+assists','pts+rebs','points+rebounds','pts+ast','points+assists','rebs+ast',
            'rebounds+assists','double double','triple double'
        ]
        nba_weak_kw = ['points','assists','rebounds']
        
        def _compile(patterns):
            return re.compile('|'.join([re.escape(k) for k in patterns]), re.I)
        
        self.pat_neg = _compile(neg_kw)
        self.pat_mlb = _compile(mlb_kw)
        self.pat_nfl = _compile(nfl_kw)
        self.pat_nba_strong = _compile(nba_strong_kw)
        self.pat_nba_weak = _compile(nba_weak_kw)
        self.nba_weak_kw = nba_weak_kw
    
    def _classify_big3(self, prop_type: str, league_hint: Optional[str] = None) -> Optional[str]:
        """Classify prop as MLB/NFL/NBA or None"""
        t = (prop_type or '').lower()
        if not t or self.pat_neg.search(t):
            return None
        
        # Trust explicit league hint if clearly Big-3
        if league_hint:
            lh = league_hint.strip().upper()
            if lh in ("MLB", "NFL", "NBA"):
                return lh
        
        if self.pat_mlb.search(t):
            return 'MLB'
        if self.pat_nfl.search(t):
            return 'NFL'
        if self.pat_nba_strong.search(t):
            return 'NBA'
        
        # Allow NBA weak terms only if at least two present (e.g., points+assists)
        weak_matches = sum([1 for w in self.nba_weak_kw if w in t])
        if weak_matches >= 2:
            return 'NBA'
        
        return None
    
    def get_live_props(self, sport='MLB', big3_only=True, per_page=1000):
        """Get real live props from PrizePicks API with robust parsing and Big-3 filtering"""
        try:
            # Real PrizePicks API endpoint
            url = "https://api.prizepicks.com/projections"
            params = {
                'per_page': per_page,
                'single_stat': 'true'
            }
            
            print(f"🔥 FETCHING LIVE PROPS FROM PRIZEPICKS...")
            response = self.session.get(url, params=params, timeout=12)
            response.raise_for_status()
            
            data = response.json()
            props = []
            
            # Build included relationships maps for robust parsing
            included = data.get('included', []) or []
            by_type = {}
            for obj in included:
                obj_type = obj.get('type')
                if not obj_type:
                    continue
                by_type.setdefault(obj_type, {})[str(obj.get('id'))] = obj.get('attributes', {})
            
            players = by_type.get('new_player', {}) or by_type.get('players', {})
            proj_types = by_type.get('projection_types', {})
            leagues = by_type.get('leagues', {})
            
            # Build lookup maps
            teams_by_player = {}
            names_by_player = {}
            for pid, attrs in players.items():
                names_by_player[pid] = attrs.get('name') or attrs.get('display_name') or 'Unknown'
                teams_by_player[pid] = attrs.get('team') or attrs.get('team_name') or attrs.get('college') or 'N/A'
            
            # Process projections
            for item in data.get('data', []):
                attrs = item.get('attributes', {})
                rel = item.get('relationships', {})
                
                # Map player via relationships (more reliable)
                player_rel = rel.get('new_player') or rel.get('player') or {}
                player_id = None
                if isinstance(player_rel, dict):
                    d = player_rel.get('data')
                    if isinstance(d, dict):
                        player_id = str(d.get('id'))
                
                player_name = names_by_player.get(player_id, attrs.get('description') or 'Unknown')
                team = teams_by_player.get(player_id, 'N/A')
                
                # Map league hint
                league_name = None
                league_rel = rel.get('league') or {}
                if isinstance(league_rel, dict):
                    d = league_rel.get('data')
                    if isinstance(d, dict):
                        lid = str(d.get('id'))
                        league_name = (leagues.get(lid, {}) or {}).get('name')
                
                # Map prop type with projection type enhancement
                prop_type = attrs.get('stat_type') or attrs.get('stat_category') or ''
                pt_rel = rel.get('projection_type') or {}
                if isinstance(pt_rel, dict):
                    d = pt_rel.get('data')
                    if isinstance(d, dict):
                        ptid = str(d.get('id'))
                        pt_attr = (proj_types.get(ptid, {}) or {})
                        # Prefer human-readable labels
                        prop_type = pt_attr.get('display_name') or pt_attr.get('short_name') or prop_type
                
                line_score = attrs.get('line_score')
                if line_score is None:
                    continue
                
                # Skip team totals for now
                if player_name.lower() in ['team', 'game']:
                    continue
                
                prop = {
                    'player': player_name,
                    'team': team,
                    'prop_type': str(prop_type).strip(),
                    'line': float(line_score),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Apply Big-3 filtering if requested
                if big3_only:
                    big3_league = self._classify_big3(prop['prop_type'], league_hint=league_name)
                    if not big3_league:
                        continue
                    prop['league'] = big3_league
                else:
                    if league_name:
                        prop['league'] = league_name
                
                props.append(prop)
            
            if big3_only:
                print(f"✅ COLLECTED {len(props)} BIG-3 PROPS (MLB/NFL/NBA)")
            else:
                print(f"✅ COLLECTED {len(props)} LIVE PROPS")
            return props
            
        except requests.exceptions.RequestException as e:
            print(f"❌ API ERROR: {e}")
            return []
    
    def save_props_csv(self, props, filename=None):
        """Save props to CSV file"""
        if not props:
            print("❌ No props to save")
            return None
            
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"live_props_{timestamp}.csv"
        
        df = pd.DataFrame(props)
        df.to_csv(filename, index=False)
        print(f"�� SAVED {len(props)} props to {filename}")
        return filename

def main():
    """Run live data collection"""
    collector = LiveDataCollector()
    
    # Get live MLB props
    props = collector.get_live_props('MLB')
    
    if props:
        # Save to CSV
        filename = collector.save_props_csv(props)
        
        # Show sample
        print("\n🎯 SAMPLE LIVE PROPS:")
        print("-" * 50)
        for i, prop in enumerate(props[:10]):
            print(f"{i+1:2d}. {prop['player']:20} {prop['prop_type']:15} {prop['line']}")
        
        if len(props) > 10:
            print(f"    ... and {len(props)-10} more props")
            
        return filename
    else:
        print("❌ No live props collected")
        return None

if __name__ == "__main__":
    main()
