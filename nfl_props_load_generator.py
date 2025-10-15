#!/usr/bin/env python3
"""
NFL Props Load Generator
Generates realistic NFL prop bet loads for pressure testing
"""

import asyncio
import random
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
import json


@dataclass
class PropRequest:
    """Represents a single NFL prop bet request"""
    prop_type: str
    game_id: str
    player_id: str
    player_name: str
    line: float
    prediction: str  # "over" or "under"
    confidence: float
    team: str
    market: str
    timestamp: str
    request_id: str


class NFLPropsLoadGenerator:
    """Generates realistic NFL prop betting loads for pressure testing"""
    
    def __init__(self, max_concurrent: int = 1000):
        self.max_concurrent = max_concurrent
        self.semaphore = asyncio.Semaphore(max_concurrent)
        
        # NFL realistic data pools
        self.prop_types = [
            "receptions", "receiving yards", "rush yards", "pass yards",
            "pass+rush yds", "longest reception", "fantasy score",
            "kicking points", "tackles+ast", "sacks", "field goals made",
            "pass attempts", "completions", "pass TDs", "rush attempts"
        ]
        
        self.player_names = [
            "Patrick Mahomes", "Josh Allen", "Joe Burrow", "Justin Jefferson",
            "Christian McCaffrey", "Travis Kelce", "Tyreek Hill", "CeeDee Lamb",
            "Saquon Barkley", "Lamar Jackson", "Stefon Diggs", "Davante Adams",
            "Cooper Kupp", "Derrick Henry", "Nick Chubb", "George Kittle",
            "Mark Andrews", "Ja'Marr Chase", "A.J. Brown", "Justin Tucker"
        ]
        
        self.teams = [
            "KC", "BUF", "CIN", "PHI", "SF", "DAL", "MIA", "BAL",
            "DET", "SEA", "LAC", "JAX", "MIN", "CLE", "TB", "NO"
        ]
        
        self.request_counter = 0
    
    async def generate_single_request(self) -> PropRequest:
        """Generate a single realistic NFL prop request"""
        async with self.semaphore:
            self.request_counter += 1
            
            prop_type = random.choice(self.prop_types)
            player_name = random.choice(self.player_names)
            team = random.choice(self.teams)
            
            # Generate realistic line based on prop type
            line = self._generate_realistic_line(prop_type)
            
            # Generate confidence (weighted toward 60-80% range)
            confidence = round(random.triangular(55, 95, 70), 1)
            
            return PropRequest(
                prop_type=prop_type,
                game_id=f"NFL-{datetime.now().strftime('%Y%m%d')}",
                player_id=f"PLAYER_{random.randint(1000, 9999)}",
                player_name=player_name,
                line=line,
                prediction=random.choice(["over", "under"]),
                confidence=confidence,
                team=team,
                market=prop_type,
                timestamp=datetime.utcnow().isoformat(),
                request_id=f"REQ_{self.request_counter:08d}"
            )
    
    def _generate_realistic_line(self, prop_type: str) -> float:
        """Generate realistic betting lines based on prop type"""
        line_ranges = {
            "receptions": (2.5, 8.5),
            "receiving yards": (35.5, 95.5),
            "rush yards": (45.5, 125.5),
            "pass yards": (225.5, 325.5),
            "pass+rush yds": (250.5, 350.5),
            "longest reception": (15.5, 35.5),
            "fantasy score": (15.5, 30.5),
            "kicking points": (6.5, 11.5),
            "tackles+ast": (5.5, 10.5),
            "sacks": (0.5, 2.5),
            "field goals made": (1.5, 3.5),
            "pass attempts": (30.5, 45.5),
            "completions": (20.5, 32.5),
            "pass TDs": (1.5, 3.5),
            "rush attempts": (12.5, 22.5)
        }
        
        min_line, max_line = line_ranges.get(prop_type, (1.5, 10.5))
        return round(random.uniform(min_line, max_line), 1)
    
    async def generate_burst(
        self, 
        count: int, 
        duration_seconds: float = 1.0
    ) -> List[PropRequest]:
        """Generate a burst of requests over a time period"""
        tasks = []
        delay = duration_seconds / count if count > 0 else 0
        
        for _ in range(count):
            tasks.append(self.generate_single_request())
            if delay > 0:
                await asyncio.sleep(delay)
        
        return await asyncio.gather(*tasks)
    
    async def generate_sustained_load(
        self,
        requests_per_second: int,
        duration_seconds: int
    ) -> List[PropRequest]:
        """Generate sustained load at specified RPS"""
        print(f"  ⚡ Generating {requests_per_second} RPS for {duration_seconds}s...")
        
        all_requests = []
        start_time = time.time()
        
        while time.time() - start_time < duration_seconds:
            batch_start = time.time()
            
            # Generate one second worth of requests
            batch = await self.generate_burst(requests_per_second, 1.0)
            all_requests.extend(batch)
            
            # Adjust timing to maintain RPS
            elapsed = time.time() - batch_start
            if elapsed < 1.0:
                await asyncio.sleep(1.0 - elapsed)
        
        return all_requests
    
    async def sunday_kickoff_pattern(self) -> List[PropRequest]:
        """Simulate Sunday 1PM ET kickoff surge"""
        print("  🏈 Sunday kickoff pattern:")
        all_requests = []
        
        patterns = [
            (1000, 60, "Pre-game warmup"),
            (5000, 30, "15 minutes before kickoff"),
            (15000, 10, "Kickoff spike!"),
            (8000, 120, "First quarter sustained"),
            (3000, 60, "Settling down")
        ]
        
        for rps, duration, phase in patterns:
            print(f"    Phase: {phase} ({rps} RPS)")
            batch = await self.generate_sustained_load(rps, duration)
            all_requests.extend(batch)
        
        return all_requests
    
    async def super_bowl_pattern(self) -> List[PropRequest]:
        """Simulate Super Bowl prop betting chaos"""
        print("  🏆 Super Bowl pattern:")
        all_requests = []
        
        patterns = [
            (2000, 300, "Pre-game buildup (5min)"),
            (20000, 60, "Kickoff explosion (1min)"),
            (10000, 900, "First half sustained (15min)"),
            (15000, 120, "Halftime surge (2min)"),
            (8000, 900, "Second half sustained (15min)"),
            (12000, 180, "Fourth quarter intensity (3min)"),
            (25000, 30, "Final drive chaos (30s)")
        ]
        
        for rps, duration, phase in patterns:
            print(f"    Phase: {phase} ({rps} RPS)")
            batch = await self.generate_sustained_load(rps, duration)
            all_requests.extend(batch)
        
        return all_requests
    
    async def injury_news_spike(self) -> List[PropRequest]:
        """Simulate spike when star player injury news breaks"""
        print("  🚨 Injury news spike pattern:")
        all_requests = []
        
        # Instant spike
        print("    Breaking news instant spike (25k RPS)")
        batch = await self.generate_sustained_load(25000, 30)
        all_requests.extend(batch)
        
        # Gradual decline
        for rps in [15000, 10000, 5000, 2000]:
            print(f"    Cooling down ({rps} RPS)")
            batch = await self.generate_sustained_load(rps, 60)
            all_requests.extend(batch)
        
        return all_requests
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current generation statistics"""
        return {
            "total_requests_generated": self.request_counter,
            "timestamp": datetime.utcnow().isoformat()
        }


class PropRequestBatch:
    """Manages batches of prop requests for testing"""
    
    def __init__(self, requests: List[PropRequest]):
        self.requests = requests
        self.created_at = datetime.utcnow()
    
    def to_csv_format(self) -> List[Dict[str, Any]]:
        """Convert to CSV format compatible with optimized_6_parlay_system.py"""
        return [
            {
                "player": req.player_name,
                "market": req.market,
                "line": req.line,
                "confidence": req.confidence,
                "team": req.team,
                "game_id": req.game_id,
                "prediction": req.prediction
            }
            for req in self.requests
        ]
    
    def to_json(self) -> str:
        """Export batch as JSON"""
        return json.dumps([asdict(req) for req in self.requests], indent=2)
    
    def save_to_file(self, filename: str):
        """Save batch to file"""
        with open(filename, 'w') as f:
            f.write(self.to_json())


if __name__ == "__main__":
    # Quick test
    async def test_generator():
        print("🧪 Testing NFL Props Load Generator\n")
        
        generator = NFLPropsLoadGenerator(max_concurrent=100)
        
        # Test single request
        print("1. Generating single request:")
        req = await generator.generate_single_request()
        print(f"   Player: {req.player_name}")
        print(f"   Market: {req.market}")
        print(f"   Line: {req.prediction.upper()}{req.line}")
        print(f"   Confidence: {req.confidence}%\n")
        
        # Test burst
        print("2. Generating burst (10 requests in 1 second):")
        burst = await generator.generate_burst(10, 1.0)
        print(f"   Generated {len(burst)} requests\n")
        
        # Test sustained load (small scale)
        print("3. Generating sustained load (50 RPS for 5 seconds):")
        sustained = await generator.generate_sustained_load(50, 5)
        print(f"   Generated {len(sustained)} requests")
        print(f"   Expected: ~250 requests")
        
        print(f"\n✅ Total requests generated: {generator.request_counter}")
    
    asyncio.run(test_generator())
