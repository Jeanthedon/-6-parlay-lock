"""
Unit tests for performance_dashboard.py
Tests ROI tracking, hit rate analysis, and visualization generation
"""

import pytest
import pandas as pd
import json
import os
from performance_dashboard import PerformanceDashboard


class TestDashboardInitialization:
    """Test PerformanceDashboard initialization"""
    
    def test_initialization_new_history(self, temp_performance_history):
        """Test initialization with new history file"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        assert dashboard.history_file == temp_performance_history
        assert 'parlays' in dashboard.history
        assert 'summary' in dashboard.history
        assert len(dashboard.history['parlays']) == 0
    
    def test_initialization_nonexistent_file(self, tmp_path):
        """Test initialization creates file if not exists"""
        new_file = tmp_path / "new_history.json"
        dashboard = PerformanceDashboard(history_file=str(new_file))
        
        # File created on first save, not __init__
        dashboard.log_parlay_result("TEST", 1.0, 5.0, True, [], "test")
        assert os.path.exists(new_file)
        assert len(dashboard.history['parlays']) == 1


class TestLoggingParlayResults:
    """Test logging parlay outcomes"""
    
    def test_log_winning_parlay(self, temp_performance_history, sample_parlay_legs):
        """Test logging a winning parlay"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        dashboard.log_parlay_result(
            parlay_name="THE FORTRESS",
            stake=5.0,
            odds=6.5,
            won=True,
            legs=sample_parlay_legs,
            tier="high-confidence"
        )
        
        assert len(dashboard.history['parlays']) == 1
        
        parlay = dashboard.history['parlays'][0]
        assert parlay['name'] == "THE FORTRESS"
        assert parlay['stake'] == 5.0
        assert parlay['odds'] == 6.5
        assert parlay['won'] is True
        assert parlay['payout'] == 32.5  # 5.0 * 6.5
        assert parlay['profit'] == 27.5  # 32.5 - 5.0
    
    def test_log_losing_parlay(self, temp_performance_history, sample_parlay_legs):
        """Test logging a losing parlay"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        dashboard.log_parlay_result(
            parlay_name="FLEX MOONSHOT",
            stake=1.0,
            odds=19.6,
            won=False,
            legs=sample_parlay_legs,
            tier="FLEX-9"
        )
        
        parlay = dashboard.history['parlays'][0]
        assert parlay['won'] is False
        assert parlay['payout'] == 0.0
        assert parlay['profit'] == -1.0
    
    def test_leg_hit_rate_calculation(self, temp_performance_history):
        """Test leg hit rate is calculated correctly"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        legs = [
            {'player': 'P1', 'market': 'M1', 'confidence': 60.0, 'hit': True},
            {'player': 'P2', 'market': 'M2', 'confidence': 60.0, 'hit': True},
            {'player': 'P3', 'market': 'M3', 'confidence': 60.0, 'hit': False},
            {'player': 'P4', 'market': 'M4', 'confidence': 60.0, 'hit': True}
        ]
        
        dashboard.log_parlay_result(
            parlay_name="TEST",
            stake=5.0,
            odds=5.0,
            won=False,  # Parlay lost (not all legs hit)
            legs=legs,
            tier="high-confidence"
        )
        
        parlay = dashboard.history['parlays'][0]
        assert parlay['legs_hit'] == 3
        assert parlay['legs_total'] == 4
        assert parlay['leg_hit_rate'] == 75.0


class TestSummaryCalculations:
    """Test summary statistics calculations"""
    
    def test_summary_single_winning_parlay(self, temp_performance_history):
        """Test summary after single winning parlay"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        dashboard.log_parlay_result(
            parlay_name="WIN",
            stake=10.0,
            odds=5.0,
            won=True,
            legs=[],
            tier="high-confidence"
        )
        
        summary = dashboard.history['summary']
        assert summary['total_wagered'] == 10.0
        assert summary['total_won'] == 50.0
        assert summary['net_profit'] == 40.0
        assert summary['roi_percentage'] == 400.0
        assert summary['parlays_won'] == 1
        assert summary['parlays_lost'] == 0
        assert summary['win_rate'] == 100.0
    
    def test_summary_single_losing_parlay(self, temp_performance_history):
        """Test summary after single losing parlay"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        dashboard.log_parlay_result(
            parlay_name="LOSS",
            stake=10.0,
            odds=5.0,
            won=False,
            legs=[],
            tier="high-confidence"
        )
        
        summary = dashboard.history['summary']
        assert summary['total_wagered'] == 10.0
        assert summary['total_won'] == 0.0
        assert summary['net_profit'] == -10.0
        assert summary['roi_percentage'] == -100.0
        assert summary['parlays_won'] == 0
        assert summary['parlays_lost'] == 1
        assert summary['win_rate'] == 0.0
    
    def test_summary_mixed_results(self, temp_performance_history):
        """Test summary with mixed wins and losses"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log 2 wins and 2 losses
        dashboard.log_parlay_result("W1", 5.0, 5.0, True, [], "high-confidence")
        dashboard.log_parlay_result("W2", 3.0, 6.0, True, [], "FLEX")
        dashboard.log_parlay_result("L1", 4.0, 5.0, False, [], "high-confidence")
        dashboard.log_parlay_result("L2", 2.0, 10.0, False, [], "FLEX")
        
        summary = dashboard.history['summary']
        assert summary['total_wagered'] == 14.0  # 5+3+4+2
        assert summary['total_won'] == 43.0  # 25+18
        assert summary['net_profit'] == 29.0  # 43-14
        assert abs(summary['roi_percentage'] - 207.14) < 0.1
        assert summary['parlays_won'] == 2
        assert summary['parlays_lost'] == 2
        assert summary['win_rate'] == 50.0


class TestReportGeneration:
    """Test report generation"""
    
    def test_report_no_data(self, temp_performance_history):
        """Test report with no parlays logged"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        report = dashboard.generate_report()
        assert "No parlays logged yet" in report
    
    def test_report_with_data(self, temp_performance_history, sample_parlay_legs):
        """Test report with logged parlays"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log some parlays
        dashboard.log_parlay_result("P1", 5.0, 5.0, True, sample_parlay_legs, "high-confidence")
        dashboard.log_parlay_result("P2", 1.0, 10.0, False, sample_parlay_legs, "FLEX")
        
        report = dashboard.generate_report()
        
        # Check report contains key sections
        assert "PERFORMANCE DASHBOARD" in report
        assert "OVERALL PERFORMANCE" in report
        assert "LEG PERFORMANCE" in report
        assert "HIGH-CONFIDENCE TIER" in report
        assert "FLEX TIER" in report
    
    def test_report_time_filtering(self, temp_performance_history):
        """Test report filtering by days"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log parlays (dates will be current)
        dashboard.log_parlay_result("P1", 5.0, 5.0, True, [], "high-confidence")
        dashboard.log_parlay_result("P2", 3.0, 6.0, True, [], "FLEX")
        
        # Report should include both parlays (0 days old)
        report = dashboard.generate_report(days=7)
        assert "Total Wagered: $8.00" in report


class TestConfidenceCalibration:
    """Test confidence calibration analysis"""
    
    def test_calibration_buckets(self, temp_performance_history):
        """Test confidence calibration bucketing"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log parlays with different confidence levels
        legs_58 = [{'player': 'P1', 'market': 'M1', 'confidence': 59.0, 'hit': True}]
        legs_61 = [{'player': 'P2', 'market': 'M2', 'confidence': 61.0, 'hit': True}]
        legs_63 = [{'player': 'P3', 'market': 'M3', 'confidence': 63.0, 'hit': False}]
        legs_66 = [{'player': 'P4', 'market': 'M4', 'confidence': 66.0, 'hit': True}]
        
        dashboard.log_parlay_result("P1", 1.0, 5.0, True, legs_58, "FLEX")
        dashboard.log_parlay_result("P2", 1.0, 5.0, True, legs_61, "high-confidence")
        dashboard.log_parlay_result("P3", 1.0, 5.0, False, legs_63, "high-confidence")
        dashboard.log_parlay_result("P4", 1.0, 5.0, True, legs_66, "high-confidence")
        
        report = dashboard.generate_report()
        
        # Report should have calibration section with buckets
        assert "CONFIDENCE CALIBRATION" in report
        assert "58-60%" in report or "60-62%" in report


class TestMarketAnalysis:
    """Test market performance analysis"""
    
    def test_market_breakdown(self, temp_performance_history):
        """Test market performance tracking"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log parlays with different markets
        legs = [
            {'player': 'P1', 'market': 'Rushing Yards', 'confidence': 60.0, 'hit': True},
            {'player': 'P2', 'market': 'Rushing Yards', 'confidence': 60.0, 'hit': True},
            {'player': 'P3', 'market': 'Receiving Yards', 'confidence': 60.0, 'hit': False},
            {'player': 'P4', 'market': 'Receptions', 'confidence': 60.0, 'hit': True}
        ]
        
        dashboard.log_parlay_result("P1", 5.0, 5.0, False, legs, "high-confidence")
        
        report = dashboard.generate_report()
        
        # Report should have market analysis
        assert "TOP MARKETS" in report
        assert "Rushing Yards" in report


class TestDataPersistence:
    """Test data saving and loading"""
    
    def test_save_to_disk(self, temp_performance_history):
        """Test that data is saved to disk"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        dashboard.log_parlay_result("P1", 5.0, 5.0, True, [], "high-confidence")
        
        # Verify file was updated
        with open(temp_performance_history, 'r') as f:
            data = json.load(f)
        
        assert len(data['parlays']) == 1
        assert data['parlays'][0]['name'] == "P1"
    
    def test_load_existing_data(self, temp_performance_history):
        """Test loading existing history"""
        # Create dashboard and log data
        dashboard1 = PerformanceDashboard(history_file=temp_performance_history)
        dashboard1.log_parlay_result("P1", 5.0, 5.0, True, [], "high-confidence")
        
        # Create new dashboard instance - should load existing data
        dashboard2 = PerformanceDashboard(history_file=temp_performance_history)
        
        assert len(dashboard2.history['parlays']) == 1
        assert dashboard2.history['parlays'][0]['name'] == "P1"


class TestVisualizationGeneration:
    """Test chart generation (without matplotlib)"""
    
    def test_visualizations_without_matplotlib(self, temp_performance_history, tmp_path):
        """Test visualization generation gracefully handles missing matplotlib"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log some data
        dashboard.log_parlay_result("P1", 5.0, 5.0, True, [], "high-confidence")
        
        # This should not crash even if matplotlib not installed
        output_dir = tmp_path / "charts"
        dashboard.create_visualizations(output_dir=str(output_dir))
        
        # If matplotlib available, charts should be created
        # If not available, should print warning but not crash


class TestCSVExport:
    """Test CSV export functionality"""
    
    def test_export_to_csv(self, temp_performance_history, tmp_path):
        """Test CSV export"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log some parlays
        dashboard.log_parlay_result("P1", 5.0, 5.0, True, [], "high-confidence")
        dashboard.log_parlay_result("P2", 1.0, 10.0, False, [], "FLEX")
        
        # Export to CSV
        csv_file = tmp_path / "export.csv"
        dashboard.export_to_csv(output_file=str(csv_file))
        
        # Verify file exists and contains data
        assert os.path.exists(csv_file)
        
        df = pd.read_csv(csv_file)
        assert len(df) == 2
        assert 'name' in df.columns
        assert 'stake' in df.columns
        assert 'profit' in df.columns
    
    def test_export_empty_data(self, temp_performance_history, tmp_path):
        """Test CSV export with no data"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        csv_file = tmp_path / "export.csv"
        dashboard.export_to_csv(output_file=str(csv_file))
        
        # Should print warning but not crash
        # File should not be created if no data


class TestTierSeparation:
    """Test tier-specific analytics"""
    
    def test_separate_tier_tracking(self, temp_performance_history):
        """Test that tiers are tracked separately"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Log high-confidence parlays
        dashboard.log_parlay_result("HC1", 5.0, 5.0, True, [], "high-confidence")
        dashboard.log_parlay_result("HC2", 4.0, 6.0, False, [], "high-confidence")
        
        # Log FLEX parlays
        dashboard.log_parlay_result("F1", 1.0, 10.0, True, [], "FLEX-7")
        dashboard.log_parlay_result("F2", 1.0, 15.0, False, [], "FLEX-9")
        
        report = dashboard.generate_report()
        
        # Both tiers should appear in report
        assert "HIGH-CONFIDENCE TIER" in report
        assert "FLEX TIER" in report
        
        # Get all parlays
        hc_parlays = [p for p in dashboard.history['parlays'] if p['tier'] == 'high-confidence']
        flex_parlays = [p for p in dashboard.history['parlays'] if 'FLEX' in p['tier']]
        
        assert len(hc_parlays) == 2
        assert len(flex_parlays) == 2


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_zero_stake_parlay(self, temp_performance_history):
        """Test parlay with zero stake"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        # Should not crash with zero stake
        dashboard.log_parlay_result("P1", 0.0, 5.0, True, [], "high-confidence")
        
        summary = dashboard.history['summary']
        assert summary['total_wagered'] == 0.0
    
    def test_very_high_odds(self, temp_performance_history):
        """Test parlay with extremely high odds"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        dashboard.log_parlay_result("MOONSHOT", 1.0, 1000.0, True, [], "FLEX")
        
        parlay = dashboard.history['parlays'][0]
        assert parlay['payout'] == 1000.0
        assert parlay['profit'] == 999.0
    
    def test_empty_legs_list(self, temp_performance_history):
        """Test parlay with no legs"""
        dashboard = PerformanceDashboard(history_file=temp_performance_history)
        
        dashboard.log_parlay_result("P1", 5.0, 5.0, True, [], "high-confidence")
        
        parlay = dashboard.history['parlays'][0]
        assert parlay['legs_hit'] == 0
        assert parlay['legs_total'] == 0
        assert parlay['leg_hit_rate'] == 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
