"""
Unit tests for moderate_risk_tier.py
Tests FLEX parlay generation, stake sizing, and tier selection
"""

import pytest
import pandas as pd
import numpy as np
from moderate_risk_tier import ModerateRiskTier


class TestModerateRiskTierInitialization:
    """Test class initialization and configuration"""
    
    def test_default_initialization(self):
        """Test default parameter values"""
        tier = ModerateRiskTier()

        assert tier.min_confidence == 55.0
        assert tier.max_confidence == 62.0
        assert tier.min_legs == 3
        assert tier.max_legs == 6
        assert tier.base_stake == 1.0  # Default base stake (actual default is 1.0)
        assert tier.max_stake == 2.0
    
    def test_custom_initialization(self):
        """Test custom parameter values"""
        tier = ModerateRiskTier(
            min_confidence=58.0,
            max_confidence=65.0,
            min_legs=4,
            max_legs=7,
            base_stake=0.5,
            max_stake=3.0
        )

        assert tier.min_confidence == 58.0
        assert tier.max_confidence == 65.0
        assert tier.min_legs == 4
        assert tier.max_legs == 7
        assert tier.base_stake == 0.5
        assert tier.max_stake == 3.0
    
    def test_flex_tiers_configuration(self):
        """Test tier threshold configuration"""
        tier = ModerateRiskTier()
        
        assert tier.flex_tiers[7] == 61.5
        assert tier.flex_tiers[8] == 61.0
        assert tier.flex_tiers[9] == 60.5
        
        # Tiers should be in descending order
        assert tier.flex_tiers[7] > tier.flex_tiers[8]
        assert tier.flex_tiers[8] > tier.flex_tiers[9]


class TestStakeCalculation:
    """Test dynamic stake sizing algorithm"""
    
    def test_stake_for_elite_parlay(self):
        """Test stake for high-quality parlay (high probability, few legs)"""
        tier = ModerateRiskTier()

        # 15% combined prob, 3 legs = highest quality
        # calculate_stake expects (legs: List[Dict], combined_prob: float)
        mock_legs = [
            {'player': 'P1', 'market': 'M1', 'confidence': 70.0},
            {'player': 'P2', 'market': 'M2', 'confidence': 68.0},
            {'player': 'P3', 'market': 'M3', 'confidence': 72.0}
        ]
        stake = tier.calculate_stake(mock_legs, 15.0)

        # Should be near max stake ($2.00)
        assert stake >= 1.5
        assert stake <= 2.0
    
    def test_stake_for_moonshot_parlay(self):
        """Test stake for low-quality parlay (low probability, many legs)"""
        tier = ModerateRiskTier()

        # 5% combined prob, 6 legs = lowest quality
        mock_legs = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 60.0}
            for i in range(6)
        ]
        stake = tier.calculate_stake(mock_legs, 5.0)

        # Should be near base stake
        assert stake >= 1.0
        assert stake <= 1.5
    
    def test_stake_boundaries(self):
        """Test stake clamping to min/max bounds"""
        tier = ModerateRiskTier()

        # Extreme high quality (should approach max but may not reach 2.0)
        mock_legs_3 = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 70.0}
            for i in range(3)
        ]
        stake_high = tier.calculate_stake(mock_legs_3, 25.0)
        assert stake_high >= tier.base_stake
        assert stake_high <= tier.max_stake

        # Extreme low quality (should clamp to base_stake)
        mock_legs_6 = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 60.0}
            for i in range(6)
        ]
        stake_low = tier.calculate_stake(mock_legs_6, 1.0)
        assert stake_low >= tier.base_stake
    
    def test_stake_increases_with_probability(self):
        """Test that stake increases as probability increases"""
        tier = ModerateRiskTier()

        mock_legs = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 65.0}
            for i in range(4)
        ]
        
        stake_5 = tier.calculate_stake(mock_legs, 5.0)
        stake_10 = tier.calculate_stake(mock_legs, 10.0)
        stake_15 = tier.calculate_stake(mock_legs, 15.0)

        # Higher probability = higher or equal stake (may be clamped)
        assert stake_5 <= stake_10 <= stake_15
    
    def test_stake_decreases_with_leg_count(self):
        """Test that stake decreases as leg count increases"""
        tier = ModerateRiskTier()

        mock_legs_3 = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 65.0}
            for i in range(3)
        ]
        mock_legs_4 = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 65.0}
            for i in range(4)
        ]
        mock_legs_5 = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 65.0}
            for i in range(5)
        ]
        mock_legs_6 = [
            {'player': f'P{i}', 'market': f'M{i}', 'confidence': 65.0}
            for i in range(6)
        ]
        
        stake_3 = tier.calculate_stake(mock_legs_3, 10.0)
        stake_4 = tier.calculate_stake(mock_legs_4, 10.0)
        stake_5 = tier.calculate_stake(mock_legs_5, 10.0)
        stake_6 = tier.calculate_stake(mock_legs_6, 10.0)

        # More legs = lower stake (higher variance)
        assert stake_3 > stake_4 > stake_5 > stake_6


class TestTierSelection:
    """Test prop selection by tier"""
    
    def test_tier_7_selection(self, flex_props):
        """Test Tier 7 (61.5-62%) selection"""
        tier = ModerateRiskTier()
        
        # Set all props to 61.5-62% range
        flex_props['confidence'] = 61.7
        
        # select_flex_plays returns tuple: (plays, updated_keys)
        tier_7_plays, updated_keys = tier.select_flex_plays(
            flex_props, 
            tier=7, 
            num_plays=4, 
            used_keys=set()
        )
        
        assert len(tier_7_plays) > 0
        assert all(61.5 <= p['confidence'] < 62.0 for p in tier_7_plays)
    
    def test_tier_8_selection(self, flex_props):
        """Test Tier 8 (61-61.5%) selection"""
        tier = ModerateRiskTier()
        
        # Set props to 61-61.5% range
        flex_props['confidence'] = 61.2
        
        tier_8_plays, updated_keys = tier.select_flex_plays(
            flex_props, 
            tier=8, 
            num_plays=5, 
            used_keys=set()
        )
        
        assert len(tier_8_plays) > 0
        assert all(61.0 <= p['confidence'] < 61.5 for p in tier_8_plays)
    
    def test_tier_9_selection(self, flex_props):
        """Test Tier 9 (60.5-61%) selection"""
        tier = ModerateRiskTier()
        
        # Set props to 60.5-61% range
        flex_props['confidence'] = 60.7
        
        tier_9_plays, updated_keys = tier.select_flex_plays(
            flex_props, 
            tier=9, 
            num_plays=6, 
            used_keys=set()
        )
        
        assert len(tier_9_plays) > 0
        assert all(60.5 <= p['confidence'] < 61.0 for p in tier_9_plays)
    
    def test_used_keys_filtering(self, flex_props):
        """Test that used keys are properly excluded"""
        tier = ModerateRiskTier()
        
        # Mark some props as already used
        used_keys = {
            f"{flex_props.iloc[0]['player']}|{flex_props.iloc[0]['market']}",
            f"{flex_props.iloc[1]['player']}|{flex_props.iloc[1]['market']}"
        }
        
        plays, updated_keys = tier.select_flex_plays(
            flex_props, 
            tier=7, 
            num_plays=4, 
            used_keys=used_keys
        )
        
        # Verify no play uses a key from used_keys
        for play in plays:
            key = f"{play['player']}|{play['market']}"
            assert key not in used_keys
    
    def test_market_diversity(self, flex_props):
        """Test market diversity enforcement (max 2 per market)"""
        tier = ModerateRiskTier()
        
        # Set all props to same market for testing
        flex_props['market'] = 'Rushing Yards'
        flex_props['confidence'] = 61.7
        
        plays, updated_keys = tier.select_flex_plays(
            flex_props, 
            tier=7, 
            num_plays=10, 
            used_keys=set()
        )
        
        # Count markets in selected plays
        market_counts = {}
        for play in plays:
            market = play['market']
            market_counts[market] = market_counts.get(market, 0) + 1
        
        # Each market should appear max 2 times
        for market, count in market_counts.items():
            assert count <= 2, f"Market '{market}' appears {count} times (max is 2)"


class TestParlayBuilding:
    """Test parlay construction and validation"""
    
    def test_basic_parlay_generation(self, flex_props):
        """Test basic FLEX parlay generation"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        # build_flex_parlays returns tuple: (parlays, updated_keys)
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=set())
        
        assert isinstance(flex_parlays, list)
        assert len(flex_parlays) >= 1
        assert len(flex_parlays) <= 3  # Max 3 FLEX parlays
    
    def test_parlay_leg_counts(self, flex_props):
        """Test that parlays have correct leg counts"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=set())
        
        for parlay in flex_parlays:
            leg_count = len(parlay['legs'])
            assert tier.min_legs <= leg_count <= tier.max_legs
    
    def test_parlay_names(self, flex_props):
        """Test that parlays have correct naming convention"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=set())
        
        expected_names = ['FLEX ELITE', 'FLEX STANDARD', 'FLEX MOONSHOT']
        for i, parlay in enumerate(flex_parlays):
            if i < len(expected_names):
                assert parlay['name'] == expected_names[i]
    
    def test_zero_overlap_enforcement(self, flex_props):
        """Test that no player|market appears twice"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=set())
        
        # Collect all unique keys used
        all_keys = []
        for parlay in flex_parlays:
            for leg in parlay['legs']:
                key = f"{leg['player']}|{leg['market']}"
                all_keys.append(key)
        
        # Check for duplicates
        assert len(all_keys) == len(set(all_keys)), "Found duplicate player|market keys"
    
    def test_respects_existing_used_keys(self, flex_props, sample_used_keys):
        """Test that previously used keys are not reused"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        flex_parlays, updated_keys = tier.build_flex_parlays(
            flex_props, 
            used_keys=sample_used_keys
        )
        
        # Check that no parlay leg uses a key from sample_used_keys
        for parlay in flex_parlays:
            for leg in parlay['legs']:
                key = f"{leg['player']}|{leg['market']}"
                assert key not in sample_used_keys, f"Reused key: {key}"
    
    def test_insufficient_props_handling(self):
        """Test handling when insufficient props available"""
        tier = ModerateRiskTier()
        
        # Create very small prop pool
        small_pool = pd.DataFrame([
            {'player': 'Player1', 'market': 'Market1', 'line': 0.5,
             'confidence': 61.5, 'prediction': 'O', 'team': 'TEAM1', 'game_id': 'GAME1'}
        ])
        
        flex_parlays, updated_keys = tier.build_flex_parlays(small_pool, used_keys=set())
        
        # Should return empty list if insufficient props
        assert isinstance(flex_parlays, list)
        assert len(flex_parlays) == 0  # Can't build 3+ leg parlays with 1 prop


class TestParlayProperties:
    """Test parlay metadata and calculations"""
    
    def test_combined_probability(self, flex_props):
        """Test that combined probability is calculated correctly"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=set())
        
        for parlay in flex_parlays:
            # Calculate expected probability
            expected_prob = 1.0
            for leg in parlay['legs']:
                expected_prob *= (leg['confidence'] / 100.0)
            expected_prob *= 100.0
            
            # Allow small floating point difference
            assert abs(parlay['combined_probability'] - expected_prob) < 0.1
    
    def test_stake_assignment(self, flex_props):
        """Test that stakes are assigned correctly"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=set())
        
        for parlay in flex_parlays:
            stake = parlay['stake']
            
            # Stake should be within configured range
            assert tier.base_stake <= stake <= tier.max_stake
    
    def test_quality_gradient(self, flex_props):
        """Test that parlay quality follows expected gradient"""
        tier = ModerateRiskTier()
        
        flex_props.loc[:, 'confidence'] = 61.5
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=set())
        
        if len(flex_parlays) >= 3:
            # ELITE should have higher or equal probability than STANDARD
            assert flex_parlays[0]['combined_probability'] >= flex_parlays[1]['combined_probability']
            
            # STANDARD should have higher or equal probability than MOONSHOT
            assert flex_parlays[1]['combined_probability'] >= flex_parlays[2]['combined_probability']


class TestIntegrationFunction:
    """Test main integration helper"""
    
    def test_integrate_with_main_system(self, sample_prop_pool, sample_used_keys):
        """Test integration helper function"""
        from moderate_risk_tier import integrate_with_main_system
        
        # Create mock high-confidence parlays
        high_conf_parlays = [
            {'name': 'HIGH1', 'legs': [], 'stake': 5.0},
            {'name': 'HIGH2', 'legs': [], 'stake': 4.0}
        ]
        
        result = integrate_with_main_system(
            high_conf_parlays, 
            sample_prop_pool, 
            sample_used_keys
        )
        
        # Returns tuple: (all_parlays, flex_parlays)
        assert isinstance(result, tuple)
        assert len(result) == 2
        
        all_parlays, flex_parlays = result
        
        # all_parlays should include original + FLEX
        assert len(all_parlays) >= 2  # At least original 2
        assert all_parlays[0]['name'] == 'HIGH1'
        assert all_parlays[1]['name'] == 'HIGH2'
        
        # flex_parlays should be the FLEX parlays only
        assert isinstance(flex_parlays, list)


class TestEdgeCases:
    """Test error handling and edge cases"""
    
    def test_empty_prop_pool(self):
        """Test handling of empty prop pool"""
        tier = ModerateRiskTier()
        empty_pool = pd.DataFrame(columns=['player', 'market', 'line', 'confidence', 
                                           'prediction', 'team', 'game_id'])
        
        flex_parlays, updated_keys = tier.build_flex_parlays(empty_pool, used_keys=set())
        
        assert flex_parlays == []
        assert updated_keys == set()
    
    def test_all_props_used(self, flex_props):
        """Test when all props are already used"""
        tier = ModerateRiskTier()
        
        # Mark all props as used
        used_keys = {
            f"{row['player']}|{row['market']}"
            for _, row in flex_props.iterrows()
        }
        
        flex_parlays, updated_keys = tier.build_flex_parlays(flex_props, used_keys=used_keys)
        
        # Should return empty list when all props are used
        assert flex_parlays == []
    
    def test_confidence_exactly_at_boundaries(self):
        """Test props with confidence exactly at tier boundaries"""
        tier = ModerateRiskTier()
        
        # Create props at exact boundaries
        boundary_pool = pd.DataFrame([
            {'player': 'P1', 'market': 'M1', 'line': 0.5,
             'confidence': 61.5, 'prediction': 'O', 'team': 'T1', 'game_id': 'G1'},
            {'player': 'P2', 'market': 'M2', 'line': 0.5,
             'confidence': 61.0, 'prediction': 'O', 'team': 'T2', 'game_id': 'G2'},
            {'player': 'P3', 'market': 'M3', 'line': 0.5,
             'confidence': 60.5, 'prediction': 'O', 'team': 'T3', 'game_id': 'G3'}
        ])
        
        # Should not crash and should categorize correctly
        tier_7, _ = tier.select_flex_plays(boundary_pool, tier=7, num_plays=1, used_keys=set())
        tier_8, _ = tier.select_flex_plays(boundary_pool, tier=8, num_plays=1, used_keys=set())
        tier_9, _ = tier.select_flex_plays(boundary_pool, tier=9, num_plays=1, used_keys=set())
        
        # At least one tier should have selected the boundary props
        total_selected = len(tier_7) + len(tier_8) + len(tier_9)
        assert total_selected >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
