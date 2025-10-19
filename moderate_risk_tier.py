#!/usr/bin/env python3
"""
MODERATE-RISK TIER SYSTEM - Task 4
Extends optimized_6_parlay_system.py with 50-60% confidence support

Key Features:
- Tier 7-9: 50-60% confidence props (calculated risks)
- Variable leg count: 3-6 legs (more legs = higher odds, riskier)
- Lower stake sizing: $1-2 (vs $2-5 for high-confidence)
- Maintains zero-overlap principle
- Integrates with THE BEST V2 enforcer

Philosophy: "FLEX" plays - calculated shots with proper bankroll management
"""

from typing import Dict, List, Any, Set, Tuple, Optional
import pandas as pd
import numpy as np
from collections import Counter


class ModerateRiskTier:
    """
    Moderate-Risk Tier Manager
    Builds 3-6 leg parlays from 50-60% confidence props
    """

    def __init__(
        self,
        min_confidence: float = 55.0,  # ADJUSTED: Real data starts at 60%
        max_confidence: float = 62.0,  # ADJUSTED: Below median (62%) = moderate risk
        min_legs: int = 3,
        max_legs: int = 6,
        base_stake: float = 1.0,
        max_stake: float = 2.0
    ):
        """
        Initialize moderate-risk tier

        Args:
            min_confidence: Minimum confidence for FLEX tier (55%, adjusted for real data)
            max_confidence: Maximum confidence for FLEX tier (62%, below median)
            min_legs: Minimum legs per parlay (3)
            max_legs: Maximum legs per parlay (6)
            base_stake: Base stake for riskiest parlays (1.0)
            max_stake: Max stake for best FLEX parlays (2.0)

        Note: Adjusted for real sportsbook data (60-68% confidence range)
        FLEX tier uses props BELOW median confidence (62%) but still viable
        """
        self.min_confidence = min_confidence
        self.max_confidence = max_confidence
        self.min_legs = min_legs
        self.max_legs = max_legs
        self.base_stake = base_stake
        self.max_stake = max_stake

        # Tier 7-9 structure (adjusted for real data distribution)
        self.flex_tiers = {
            7: 61.5,  # Tier 7: 61.5-62% confidence (just below median)
            8: 61.0,  # Tier 8: 61-61.5% confidence (lower quartile)
            9: 60.5   # Tier 9: 60.5-61% confidence (bottom quartile, max variance)
        }

        print(f"\n💪 MODERATE-RISK TIER SYSTEM")
        print(f"{'='*60}")
        print(f"✅ Confidence Range: {self.min_confidence}%-{self.max_confidence}%")
        print(f"✅ Leg Count: {self.min_legs}-{self.max_legs} legs")
        print(f"✅ Stake Range: ${self.base_stake:.2f}-${self.max_stake:.2f}")
        print(f"✅ Philosophy: Calculated risks with proper sizing")
        print(f"{'='*60}\n")

    def create_unique_key(self, player: str, market: str) -> str:
        """Create unique key (player + market only, no line)"""
        return f"{player}|{market}"

    def calculate_combined_probability(self, legs: List[Dict[str, Any]]) -> float:
        """Calculate combined parlay probability"""
        probabilities = [leg.get('confidence', 50.0) / 100.0 for leg in legs]
        combined = np.prod(probabilities) * 100.0
        return round(float(combined), 2)

    def calculate_stake(self, legs: List[Dict[str, Any]], combined_prob: float) -> float:
        """
        Calculate stake based on parlay quality
        Higher combined probability = higher stake (more confident)
        More legs = lower stake (more variance)
        """
        # Base adjustment: Combined probability (0-10% range typical for 3-6 legs)
        prob_factor = min(combined_prob / 5.0, 1.5)  # Cap at 1.5x for 7.5%+ combined

        # Leg count penalty: More legs = higher variance
        leg_penalty = 1.0 - ((len(legs) - self.min_legs) * 0.1)  # -10% per leg above min
        leg_penalty = max(leg_penalty, 0.5)  # Floor at 50%

        # Calculate stake
        stake = self.base_stake * prob_factor * leg_penalty

        # Clamp to range
        stake = max(self.base_stake, min(stake, self.max_stake))

        return round(stake, 2)

    def select_flex_plays(
        self,
        available_plays: pd.DataFrame,
        tier: int,
        num_plays: int,
        used_keys: Set[str]
    ) -> Tuple[List[Dict[str, Any]], Set[str]]:
        """
        Select plays for a specific FLEX tier

        Args:
            available_plays: DataFrame of all available props
            tier: Tier number (7, 8, or 9)
            num_plays: Number of plays to select
            used_keys: Set of already-used player|market keys

        Returns:
            (selected_plays, updated_used_keys)
        """
        min_conf = self.flex_tiers[tier]

        # Filter by tier confidence range (adjusted for real data: 60-68% distribution)
        if tier == 7:
            eligible = available_plays[
                (available_plays['confidence'] >= 61.5) &
                (available_plays['confidence'] < 62.0)
            ].copy()
        elif tier == 8:
            eligible = available_plays[
                (available_plays['confidence'] >= 61.0) &
                (available_plays['confidence'] < 61.5)
            ].copy()
        else:  # tier == 9
            eligible = available_plays[
                (available_plays['confidence'] >= 60.5) &
                (available_plays['confidence'] < 61.0)
            ].copy()

        # Sort by confidence (highest first)
        eligible = eligible.sort_values('confidence', ascending=False)

        # Market diversity tracking
        used_markets: Dict[str, int] = {}
        MAX_SAME_MARKET = 2

        # Prediction diversity tracking (OVER/UNDER balance)
        prediction_counts = {'OVER': 0, 'UNDER': 0}

        selected: List[Dict[str, Any]] = []
        new_used_keys = set(used_keys)

        print(f"🔍 Tier {tier} selection: {len(eligible)} eligible plays at {min_conf}%+")

        for _, play in eligible.iterrows():
            if len(selected) >= num_plays:
                break

            # Create unique key
            play_key = self.create_unique_key(play['player'], play['market'])

            # Skip if already used globally
            if play_key in new_used_keys:
                continue

            # Market diversity: Max 2 of same market
            market = play['market']
            if used_markets.get(market, 0) >= MAX_SAME_MARKET:
                continue

            # Add to selection
            play_dict = play.to_dict()
            selected.append(play_dict)
            new_used_keys.add(play_key)
            used_markets[market] = used_markets.get(market, 0) + 1

            # Track prediction
            pred = str(play.get('prediction', '')).upper()
            if pred in prediction_counts:
                prediction_counts[pred] += 1

        # Ensure at least 1 UNDER for diversity (if available)
        if len(selected) >= 3 and prediction_counts['UNDER'] == 0:
            # Try to swap lowest-confidence OVER for an UNDER
            unders = eligible[
                (eligible['prediction'].str.upper() == 'UNDER') &
                (~eligible.apply(lambda x: self.create_unique_key(x['player'], x['market']) in new_used_keys, axis=1))
            ]
            if len(unders) > 0:
                under_play = unders.iloc[0]
                under_key = self.create_unique_key(under_play['player'], under_play['market'])

                # Find lowest confidence OVER to replace
                overs_in_selected = [p for p in selected if str(p.get('prediction', '')).upper() == 'OVER']
                if overs_in_selected:
                    worst_over = min(overs_in_selected, key=lambda x: x.get('confidence', 100))
                    worst_over_key = self.create_unique_key(worst_over['player'], worst_over['market'])

                    # Swap
                    selected = [p for p in selected if self.create_unique_key(p['player'], p['market']) != worst_over_key]
                    selected.append(under_play.to_dict())
                    new_used_keys.discard(worst_over_key)
                    new_used_keys.add(under_key)
                    print(f"   🔄 Swapped OVER for UNDER to ensure diversity")

        print(f"   ✅ Selected {len(selected)} plays (Market diversity: {dict(used_markets)})")

        return selected, new_used_keys

    def build_flex_parlays(
        self,
        available_plays: pd.DataFrame,
        used_keys: Set[str],
        max_parlays: int = 3
    ) -> Tuple[List[Dict[str, Any]], Set[str]]:
        """
        Build FLEX parlays from moderate-risk tier

        Args:
            available_plays: DataFrame of all available props
            used_keys: Set of already-used player|market keys (from high-confidence parlays)
            max_parlays: Maximum FLEX parlays to build (default 3)

        Returns:
            (flex_parlays, updated_used_keys)
        """
        print(f"\n{'='*60}")
        print(f"💪 BUILDING FLEX PARLAYS (Moderate-Risk Tier)")
        print(f"{'='*60}")

        # Filter to FLEX range (below median = moderate risk)
        flex_pool = available_plays[
            (available_plays['confidence'] >= self.min_confidence) &
            (available_plays['confidence'] < self.max_confidence)
        ].copy()

        print(f"📊 FLEX Pool: {len(flex_pool)} props ({self.min_confidence}%-{self.max_confidence}% confidence)")

        if len(flex_pool) < self.min_legs:
            print(f"❌ Insufficient props for FLEX tier (need {self.min_legs}+, have {len(flex_pool)})")
            return [], used_keys

        flex_parlays: List[Dict[str, Any]] = []
        current_used_keys = set(used_keys)

        # Build strategy: Variable legs based on available quality
        # Tier 7 (58-60%) → 3-4 legs (safer)
        # Tier 8 (55-58%) → 4-5 legs (balanced)
        # Tier 9 (50-55%) → 5-6 legs (moonshot)

        parlay_configs = [
            {'tier': 7, 'name': 'FLEX ELITE', 'legs': 4, 'desc': '61.5-62% confidence'},
            {'tier': 8, 'name': 'FLEX STANDARD', 'legs': 5, 'desc': '61-61.5% confidence'},
            {'tier': 9, 'name': 'FLEX MOONSHOT', 'legs': 6, 'desc': '60.5-61% confidence'}
        ]

        for config in parlay_configs[:max_parlays]:
            tier = config['tier']
            num_legs = config['legs']
            name = config['name']

            print(f"\n🔨 Building {name} ({config['desc']}, {num_legs} legs)...")

            # Select plays for this tier
            plays, current_used_keys = self.select_flex_plays(
                flex_pool,
                tier,
                num_legs,
                current_used_keys
            )

            if len(plays) < self.min_legs:
                print(f"   ❌ Insufficient unique plays (got {len(plays)}, need {self.min_legs}+)")
                continue

            # Trim to exact leg count
            plays = plays[:num_legs]

            # Calculate combined probability
            combined_prob = self.calculate_combined_probability(plays)

            # Calculate stake
            stake = self.calculate_stake(plays, combined_prob)

            # Build parlay
            parlay = {
                'name': name,
                'tier': f'FLEX-{tier}',
                'legs': plays,
                'num_legs': len(plays),
                'combined_probability': combined_prob,
                'stake': stake,
                'type': 'FLEX'
            }

            flex_parlays.append(parlay)

            print(f"   ✅ {name}: {len(plays)} legs, {combined_prob}% combined, ${stake:.2f} stake")

        print(f"\n✅ Built {len(flex_parlays)} FLEX parlays")
        print(f"{'='*60}\n")

        return flex_parlays, current_used_keys

    def format_flex_summary(self, flex_parlays: List[Dict[str, Any]]) -> str:
        """Generate human-readable summary of FLEX parlays"""
        if not flex_parlays:
            return "No FLEX parlays generated"

        summary = "\n" + "="*60 + "\n"
        summary += "💪 FLEX PARLAYS (MODERATE-RISK TIER)\n"
        summary += "="*60 + "\n"

        total_stake = 0.0

        for idx, parlay in enumerate(flex_parlays, 1):
            summary += f"\n🔒 FLEX {idx}: {parlay['name']}\n"
            summary += f"   Stake: ${parlay['stake']:.2f} | Combined: {parlay['combined_probability']}% | Legs: {parlay['num_legs']}\n"

            for leg_idx, leg in enumerate(parlay['legs'], 1):
                player = leg.get('player', 'Unknown')[:20].ljust(20)
                market = leg.get('market', 'Unknown').title()[:20].ljust(20)
                pred = leg.get('prediction', 'O').upper()[0]
                line = leg.get('line', 0)
                conf = leg.get('confidence', 0)

                summary += f"      {leg_idx}. {player} {market} {pred}{line:<5} ({conf:.1f}%)\n"

            total_stake += parlay['stake']

        summary += f"\n💰 TOTAL FLEX INVESTMENT: ${total_stake:.2f}\n"
        summary += "="*60 + "\n"

        return summary


def integrate_with_main_system(
    high_confidence_parlays: List[Dict[str, Any]],
    all_props: pd.DataFrame,
    used_keys: Set[str],
    max_flex_parlays: int = 3
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Integration function: Build FLEX parlays after high-confidence parlays

    Args:
        high_confidence_parlays: Approved parlays from main system (60%+ confidence)
        all_props: DataFrame of all available props
        used_keys: Set of player|market keys already used in high-confidence parlays
        max_flex_parlays: Maximum FLEX parlays to build (default 3)

    Returns:
        (all_parlays_combined, flex_parlays_only)
    """
    print(f"\n{'='*60}")
    print(f"🔗 INTEGRATING MODERATE-RISK TIER")
    print(f"{'='*60}")
    print(f"High-confidence parlays: {len(high_confidence_parlays)}")
    print(f"Props already used: {len(used_keys)}")

    # Initialize moderate-risk tier (adjusted for real data distribution)
    flex_system = ModerateRiskTier(
        min_confidence=55.0,  # Below median, but still viable
        max_confidence=62.0,  # Median confidence cutoff
        min_legs=3,
        max_legs=6,
        base_stake=1.0,
        max_stake=2.0
    )

    # Build FLEX parlays
    flex_parlays, final_used_keys = flex_system.build_flex_parlays(
        all_props,
        used_keys,
        max_flex_parlays
    )

    # Combine with high-confidence parlays
    all_parlays = high_confidence_parlays + flex_parlays

    print(f"\n✅ FINAL SLATE: {len(high_confidence_parlays)} high-confidence + {len(flex_parlays)} FLEX = {len(all_parlays)} total")
    print(f"✅ Zero-overlap maintained: {len(final_used_keys)} unique props used")

    return all_parlays, flex_parlays


# Standalone test
if __name__ == "__main__":
    print("Testing Moderate-Risk Tier System...")

    # Load data
    import os
    data_path = "data/nfl_props.csv"

    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        exit(1)

    df = pd.read_csv(data_path)
    print(f"✅ Loaded {len(df)} props from {data_path}")

    # Simulate used keys (assume high-confidence system used 12 props)
    simulated_used = set()
    high_conf_props = df[df['confidence'] >= 60].head(12)
    for _, prop in high_conf_props.iterrows():
        key = f"{prop['player']}|{prop['market']}"
        simulated_used.add(key)

    print(f"✅ Simulating {len(simulated_used)} props already used by high-confidence system")

    # Build FLEX parlays
    flex_system = ModerateRiskTier()
    flex_parlays, final_keys = flex_system.build_flex_parlays(df, simulated_used, max_parlays=3)

    # Print summary
    print(flex_system.format_flex_summary(flex_parlays))

    print(f"\n✅ Test complete!")
    print(f"   High-confidence props used: {len(simulated_used)}")
    print(f"   FLEX props used: {len(final_keys) - len(simulated_used)}")
    print(f"   Total unique props: {len(final_keys)}")
