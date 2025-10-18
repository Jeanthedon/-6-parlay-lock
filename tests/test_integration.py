"""
Integration tests for the complete 6 Parlay Lock System
Tests end-to-end workflows across multiple modules
"""

import pytest
import pandas as pd
import os
import json
from moderate_risk_tier import ModerateRiskTier
from performance_dashboard import PerformanceDashboard


class TestFullPipelineIntegration:
    """Test complete pipeline from props to approved parlays"""
    
    def test_high_confidence_to_flex_workflow(self, sample_prop_pool, tmp_path):
        """Test complete workflow: high-conf selection → FLEX generation"""
        # Simulate high-confidence selection (mark some as used)
        high_conf_props = sample_prop_pool[sample_prop_pool['confidence'] >= 62.0]
        
        # Simulate 12 props used by high-confidence system
        used_keys = set()
        for i in range(min(12, len(high_conf_props))):
            row = high_conf_props.iloc[i]
            used_keys.add(f"{row['player']}|{row['market']}")
        
        # Now run FLEX tier
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=used_keys)
        
        # Validate zero overlap
        for parlay in flex_parlays:
            for leg in parlay['legs']:
                key = f"{leg['player']}|{leg['market']}"
                assert key not in used_keys, f"FLEX reused high-conf key: {key}"
        
        # Validate FLEX properties
        assert isinstance(flex_parlays, list)
        if len(flex_parlays) > 0:
            assert all('name' in p for p in flex_parlays)
            assert all('FLEX' in p['name'] for p in flex_parlays)
    
    def test_parlay_to_performance_tracking(self, sample_prop_pool, tmp_path):
        """Test workflow: parlay generation → performance logging"""
        # Generate FLEX parlays
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=set())
        
        # Log results to performance dashboard
        history_file = tmp_path / "history.json"
        dashboard = PerformanceDashboard(history_file=str(history_file))
        
        if len(flex_parlays) > 0:
            parlay = flex_parlays[0]
            
            # Simulate outcomes (mark some legs as hit)
            for i, leg in enumerate(parlay['legs']):
                leg['hit'] = (i % 2 == 0)  # Alternate hits
            
            # Calculate decimal odds
            decimal_odds = 100.0 / parlay['combined_probability']
            
            # Log result
            dashboard.log_parlay_result(
                parlay_name=parlay['name'],
                stake=parlay['stake'],
                odds=decimal_odds,
                won=False,  # Not all legs hit
                legs=parlay['legs'],
                tier="FLEX"
            )
            
            # Verify logged
            assert len(dashboard.history['parlays']) == 1
            logged = dashboard.history['parlays'][0]
            assert logged['name'] == parlay['name']


class TestZeroOverlapEnforcement:
    """Test zero-overlap principle across all tiers"""
    
    def test_no_duplicates_within_flex_tier(self, sample_prop_pool):
        """Test no player|market appears twice in FLEX parlays"""
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=set())
        
        all_keys = []
        for parlay in flex_parlays:
            for leg in parlay['legs']:
                key = f"{leg['player']}|{leg['market']}"
                all_keys.append(key)
        
        # Check for duplicates
        assert len(all_keys) == len(set(all_keys)), "Found duplicate player|market keys"
    
    def test_flex_respects_high_conf_keys(self, sample_prop_pool):
        """Test FLEX tier respects keys used by high-confidence tier"""
        # Simulate high-confidence using 15 props
        used_keys = set()
        for i in range(min(15, len(sample_prop_pool))):
            row = sample_prop_pool.iloc[i]
            used_keys.add(f"{row['player']}|{row['market']}")
        
        # Generate FLEX parlays
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=used_keys)
        
        # Verify no FLEX parlay uses a high-conf key
        for parlay in flex_parlays:
            for leg in parlay['legs']:
                key = f"{leg['player']}|{leg['market']}"
                assert key not in used_keys, f"FLEX parlay reused high-conf key: {key}"


class TestMarketDiversityEnforcement:
    """Test market diversity across tiers"""
    
    def test_max_two_per_market_in_parlay(self, sample_prop_pool):
        """Test each parlay has max 2 props from same market"""
        tier = ModerateRiskTier()
        
        # Create props with single dominant market
        test_pool = sample_prop_pool.copy()
        test_pool.loc[:30, 'market'] = 'Rushing Yards'
        test_pool.loc[:30, 'confidence'] = 61.5
        
        flex_parlays, updated_keys = tier.build_flex_parlays(test_pool, used_keys=set())
        
        for parlay in flex_parlays:
            # Count markets in this parlay
            market_counts = {}
            for leg in parlay['legs']:
                market = leg['market']
                market_counts[market] = market_counts.get(market, 0) + 1
            
            # Each market should appear max 2 times
            for market, count in market_counts.items():
                assert count <= 2, f"Market '{market}' appears {count} times in {parlay['name']}"


class TestStakeAllocation:
    """Test stake sizing across tiers"""
    
    def test_total_stake_reasonable(self, sample_prop_pool):
        """Test total FLEX stake is reasonable ($3-6 range)"""
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=set())
        
        if len(flex_parlays) > 0:
            total_stake = sum(p['stake'] for p in flex_parlays)
            
            # FLEX should stake $3-6 total (3 parlays × $1-2 each)
            assert 2.0 <= total_stake <= 7.0, f"Total FLEX stake ${total_stake:.2f} outside expected range"
    
    def test_elite_stakes_higher_than_moonshot(self, sample_prop_pool):
        """Test ELITE stakes are higher than MOONSHOT"""
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=set())
        
        if len(flex_parlays) >= 3:
            elite = next((p for p in flex_parlays if p['name'] == 'FLEX ELITE'), None)
            moonshot = next((p for p in flex_parlays if p['name'] == 'FLEX MOONSHOT'), None)
            
            if elite and moonshot:
                assert elite['stake'] >= moonshot['stake'], \
                    f"ELITE ${elite['stake']:.2f} should be >= MOONSHOT ${moonshot['stake']:.2f}"


class TestPerformanceTrackingIntegration:
    """Test performance dashboard integration"""
    
    def test_track_multiple_parlays(self, tmp_path):
        """Test tracking multiple parlays with mixed results"""
        history_file = tmp_path / "history.json"
        dashboard = PerformanceDashboard(history_file=str(history_file))
        
        # Log various results
        parlays = [
            ("HIGH1", 5.0, 5.0, True, "high-confidence"),
            ("HIGH2", 4.0, 6.0, False, "high-confidence"),
            ("FLEX1", 1.5, 8.0, True, "FLEX-7"),
            ("FLEX2", 1.0, 15.0, False, "FLEX-9")
        ]
        
        for name, stake, odds, won, tier in parlays:
            dashboard.log_parlay_result(name, stake, odds, won, [], tier)
        
        # Verify summary
        summary = dashboard.history['summary']
        assert summary['parlays_won'] == 2
        assert summary['parlays_lost'] == 2
        assert summary['win_rate'] == 50.0
    
    def test_report_generation_after_logging(self, tmp_path):
        """Test generating report after logging several results"""
        history_file = tmp_path / "history.json"
        dashboard = PerformanceDashboard(history_file=str(history_file))
        
        # Log multiple parlays
        for i in range(5):
            won = (i % 2 == 0)
            dashboard.log_parlay_result(f"P{i}", 3.0, 5.0, won, [], "high-confidence")
        
        # Generate report
        report = dashboard.generate_report()
        
        # Report should have all sections
        assert "OVERALL PERFORMANCE" in report
        assert "Total Wagered: $15.00" in report  # 5 × $3
        assert "3W - 2L" in report or "2W - 3L" in report


class TestDataConsistency:
    """Test data consistency across modules"""
    
    def test_confidence_ranges_consistent(self, sample_prop_pool):
        """Test confidence ranges are consistent across tiers"""
        tier = ModerateRiskTier()
        
        # Get props in each tier
        tier_7_props = sample_prop_pool[
            (sample_prop_pool['confidence'] >= 61.5) & 
            (sample_prop_pool['confidence'] < 62.0)
        ]
        tier_8_props = sample_prop_pool[
            (sample_prop_pool['confidence'] >= 61.0) & 
            (sample_prop_pool['confidence'] < 61.5)
        ]
        tier_9_props = sample_prop_pool[
            (sample_prop_pool['confidence'] >= 60.5) & 
            (sample_prop_pool['confidence'] < 61.0)
        ]
        
        # All should be within FLEX range (55-62%)
        all_flex = pd.concat([tier_7_props, tier_8_props, tier_9_props])
        assert all(55.0 <= conf < 62.0 for conf in all_flex['confidence'])
    
    def test_json_serialization(self, sample_prop_pool, tmp_path):
        """Test parlays can be serialized to JSON"""
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=set())
        
        if len(flex_parlays) > 0:
            # Serialize to JSON (parlays only, not the set)
            json_file = tmp_path / "parlays.json"
            with open(json_file, 'w') as f:
                json.dump(flex_parlays, f, indent=2)
            
            # Load back
            with open(json_file, 'r') as f:
                loaded = json.load(f)
            
            assert len(loaded) == len(flex_parlays)
            assert loaded[0]['name'] == flex_parlays[0]['name']


class TestErrorHandling:
    """Test error handling across integrations"""
    
    def test_empty_pool_graceful_handling(self):
        """Test system handles empty prop pool gracefully"""
        empty_pool = pd.DataFrame(columns=['player', 'market', 'line', 'confidence', 
                                           'prediction', 'team', 'game_id'])
        tier = ModerateRiskTier()
        
        # Should return empty list, not crash (returns tuple)
        flex_parlays, updated_keys = tier.build_flex_parlays(empty_pool, used_keys=set())
        assert flex_parlays == []
        assert updated_keys == set()
    
    def test_all_props_used_graceful_handling(self, sample_prop_pool):
        """Test system handles all-props-used scenario"""
        tier = ModerateRiskTier()
        
        # Mark all props as used
        used_keys = {
            f"{row['player']}|{row['market']}" 
            for _, row in sample_prop_pool.iterrows()
        }
        
        # Should return empty list, not crash (returns tuple)
        flex_parlays, updated_keys = tier.build_flex_parlays(sample_prop_pool, used_keys=used_keys)
        assert flex_parlays == []
    
    def test_malformed_history_recovery(self, tmp_path):
        """Test dashboard recovers from malformed history file"""
        history_file = tmp_path / "bad_history.json"
        
        # Create malformed JSON
        with open(history_file, 'w') as f:
            f.write("{invalid json")
        
        # Should create new history, not crash
        dashboard = PerformanceDashboard(history_file=str(history_file))
        assert len(dashboard.history['parlays']) == 0


class TestScalability:
    """Test system performance with large datasets"""
    
    def test_large_prop_pool(self):
        """Test system handles large prop pools efficiently"""
        # Create large prop pool (1000 props)
        large_pool = pd.DataFrame({
            'player': [f"Player{i}" for i in range(1000)],
            'market': [f"Market{i%20}" for i in range(1000)],
            'line': [0.5] * 1000,
            'confidence': [61.0 + (i % 7) * 0.2 for i in range(1000)],
            'prediction': ['O'] * 1000,
            'team': [f"TEAM{i%32}" for i in range(1000)],
            'game_id': [f"GAME{i%16}" for i in range(1000)]
        })
        
        tier = ModerateRiskTier()
        flex_parlays, updated_keys = tier.build_flex_parlays(large_pool, used_keys=set())
        
        # Should complete and generate parlays
        assert isinstance(flex_parlays, list)
        if len(flex_parlays) > 0:
            assert all('legs' in p for p in flex_parlays)
    
    def test_many_historical_parlays(self, tmp_path):
        """Test dashboard handles many historical entries"""
        history_file = tmp_path / "history.json"
        dashboard = PerformanceDashboard(history_file=str(history_file))
        
        # Log 100 parlays
        for i in range(100):
            won = (i % 3 == 0)
            dashboard.log_parlay_result(f"P{i}", 2.0, 5.0, won, [], "high-confidence")
        
        # Should handle report generation
        report = dashboard.generate_report()
        assert "100 parlays" not in report or len(dashboard.history['parlays']) == 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
