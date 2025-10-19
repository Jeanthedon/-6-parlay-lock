#!/usr/bin/env python3
"""
OPTIMIZED 6-PARLAY LOCK SYSTEM
Zero-Overlap, Confidence-Weighted Betting Strategy

CORE PRINCIPLES:
1. Generate exactly 6 parlays
2. Zero overlap - no player/market appears in multiple parlays
3. Confidence-weighted stakes (highest confidence = highest stake)
4. Graduated betting: $5, $4, $3.50, $3, $2.50, $2 (total $20)
5. Combined probability calculated for each parlay
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Set, cast, Optional
import json
import os
import logging
import csv

# Import override engine
from confidence_override_engine import ConfidenceOverrideEngine

# Phase 3 Integration: Import specialist models and enhanced features
try:
    from specialist_model_system import SpecialistModelSystem
    from enhanced_feature_engineering import EnhancedFeatureEngineer
    SPECIALISTS_AVAILABLE = True
    print("✅ Phase 3: Specialist models loaded")
except ImportError as e:
    SPECIALISTS_AVAILABLE = False
    print(f"⚠️  Specialist models not available: {e}")

# Helper to parse confidence values safely for pandas apply
def _to_float_conf(x: Any) -> float:
    """
    Safely convert a given value to a float representing a confidence value (0-100%).

    If the value is a string, it will be stripped and checked for a trailing '%'.
    If the value is not a string, it will be converted to a float directly.

    If any error occurs during conversion (e.g. value is not a number), 0.0 is returned.
    """
    try:
        if isinstance(x, str):
            s = x.strip()
            if s.endswith('%'):
                s = s[:-1]
            return float(s)
        return float(x)
    except Exception:
        return 0.0

# ============================================================================
# ENTERPRISE SUITE UTILITY FUNCTIONS
# ============================================================================

def decide_over_under(
    player_name: str,
    stat_type: str,
    line: float,
    projection: float,
    min_edge: float = 0.05
) -> Tuple[str, float]:
    """
    Bias-protected over/under decision.

    Args:
        player_name: Name of the player
        stat_type: Type of stat (e.g., 'receiving_yards')
        line: Betting line value
        projection: Projected stat value
        min_edge: Minimum edge threshold (default 5%)

    Returns:
        Tuple of (decision, confidence) where:
        - decision: "Over", "Under", or "No Pick"
        - confidence: Edge percentage as a fraction (0-1)
    """
    if projection is None or line is None or line == 0:
        return "No Pick", 0.0

    diff = projection - line
    percent_diff = diff / line

    if abs(percent_diff) < min_edge:
        return "No Pick", 0.0

    if percent_diff > 0:
        return "Over", round(percent_diff, 4)
    else:
        return "Under", round(abs(percent_diff), 4)


def validate_props_basic(raw_props: List[Dict], min_edge: float = 0.05) -> List[Dict]:
    """
    Validate and score props using over/under decision logic.
    Adds 'pick' and 'confidence' (as percentage) to each prop.

    Args:
        raw_props: List of prop dictionaries with keys:
                   player, stat_type, line, projection
        min_edge: Minimum edge threshold (default 5%)

    Returns:
        List of validated props with 'pick' and 'confidence' added
    """
    validated = []
    for prop in raw_props:
        player = prop.get('player')
        stat_type = prop.get('stat_type')
        line = prop.get('line')
        projection = prop.get('projection')

        pick, confidence = decide_over_under(player, stat_type, line, projection, min_edge)

        if pick != "No Pick":
            validated.append({
                "player": player,
                "stat_type": stat_type,
                "line": line,
                "projection": projection,
                "pick": pick,
                "confidence": round(confidence * 100, 2)  # Convert to percentage
            })

    return validated


from game_script_analyzer import GameScriptAnalyzer

# ============================================================================
# RISK MANAGEMENT CLASSES
# ============================================================================

class BankrollManager:
    """Manages bankroll tracking, stop-loss, and risk limits"""

    def __init__(self, bankroll_file: str = "data/bankroll.json", default_bankroll: float = 10000.0):
        """
        Initializes the BankrollManager instance.

        Parameters:
        bankroll_file (str): JSON file containing the current bankroll value.
        default_bankroll (float): Default bankroll value to use if the file does not exist.

        The risk configuration parameters are set to the following default values:
        max_daily_risk_pct (float): 5% of the bankroll.
        max_prop_risk_pct (float): 2% of the bankroll.
        daily_stop_loss_pct (float): 10% of the bankroll.
        weekly_stop_loss_pct (float): 20% of the bankroll.
        consecutive_loss_limit (int): 5 consecutive losses before stopping.

        These values can be overridden by modifying the instance variables directly.
        """
        self.bankroll_file = bankroll_file
        self.default_bankroll = default_bankroll
        self.bankroll = self._load_bankroll()
        self.performance_history = self._load_performance_history()

        # Risk configuration
        self.max_daily_risk_pct = 0.05  # 5% max daily risk
        self.max_prop_risk_pct = 0.02   # 2% max per prop
        self.daily_stop_loss_pct = 0.10  # 10% daily stop loss
        self.weekly_stop_loss_pct = 0.20  # 20% weekly stop loss
        self.consecutive_loss_limit = 5

    def _load_bankroll(self) -> float:
        """Load current bankroll from file"""
        if os.path.exists(self.bankroll_file):
            try:
                with open(self.bankroll_file, 'r') as f:
                    data = json.load(f)
                    return float(data.get("current", self.default_bankroll))
            except Exception as e:
                print(f"⚠️  Error loading bankroll: {e}, using default")

        # Initialize with default
        self._save_bankroll(self.default_bankroll)
        return self.default_bankroll

    def _save_bankroll(self, amount: float) -> None:
        """Save bankroll to file"""
        os.makedirs(os.path.dirname(self.bankroll_file) if os.path.dirname(self.bankroll_file) else ".", exist_ok=True)
        data = {
            "initial": self.default_bankroll,
            "current": float(amount),
            "last_updated": datetime.now().isoformat()
        }
        with open(self.bankroll_file, 'w') as f:
            json.dump(data, f, indent=2)

    def _load_performance_history(self) -> pd.DataFrame:
        """Load performance history for stop-loss calculations"""
        perf_file = "data/performance_history.csv"
        if os.path.exists(perf_file):
            try:
                return pd.read_csv(perf_file)
            except Exception:
                pass
        return pd.DataFrame(columns=["date", "result", "bankroll"])

    def check_stop_loss(self) -> Dict[str, bool]:
        """Check if any stop-loss conditions are triggered"""
        stop_loss = {
            "daily": False,
            "weekly": False,
            "consecutive_losses": False
        }

        if self.performance_history.empty:
            return stop_loss

        # Daily stop loss
        today = datetime.now().strftime("%Y-%m-%d")
        today_results = self.performance_history[self.performance_history["date"] == today]
        if not today_results.empty:
            daily_result = today_results["result"].sum()
            if daily_result < 0 and abs(daily_result) / self.bankroll >= self.daily_stop_loss_pct:
                stop_loss["daily"] = True

        # Weekly stop loss
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        weekly_results = self.performance_history[self.performance_history["date"] >= week_ago]
        if not weekly_results.empty:
            weekly_result = weekly_results["result"].sum()
            if weekly_result < 0 and abs(weekly_result) / self.bankroll >= self.weekly_stop_loss_pct:
                stop_loss["weekly"] = True

        # Consecutive losses
        if len(self.performance_history) >= self.consecutive_loss_limit:
            recent = self.performance_history.tail(self.consecutive_loss_limit)
            if (recent["result"] < 0).all():
                stop_loss["consecutive_losses"] = True

        return stop_loss

    def get_bankroll(self) -> float:
        """Get current bankroll amount"""
        return self.bankroll

    def get_risk_limits(self) -> Dict[str, float]:
        """Get current risk limits in dollar amounts"""
        return {
            "daily_max": self.bankroll * self.max_daily_risk_pct,
            "prop_max": self.bankroll * self.max_prop_risk_pct,
            "daily_stop_loss": self.bankroll * self.daily_stop_loss_pct,
            "weekly_stop_loss": self.bankroll * self.weekly_stop_loss_pct
        }

    def update_bankroll(self, result: float) -> float:
        """Update bankroll after bet result"""
        self.bankroll += result
        self._save_bankroll(self.bankroll)

        # Update performance history
        perf_file = "data/performance_history.csv"
        new_record = pd.DataFrame([{
            "date": datetime.now().strftime("%Y-%m-%d"),
            "result": result,
            "bankroll": self.bankroll
        }])

        if os.path.exists(perf_file):
            self.performance_history = pd.concat([self.performance_history, new_record], ignore_index=True)
        else:
            self.performance_history = new_record

        os.makedirs("data", exist_ok=True)
        self.performance_history.to_csv(perf_file, index=False)

        return self.bankroll


class RiskAnalyzer:
    """Analyzes portfolio risk and applies correlation adjustments"""

    def __init__(self):
        """
        Initializes RiskAnalyzer with default correlation adjustments

        Correlation adjustments are applied to reduce exposure to correlated
        props. The adjustments are as follows:

        - same_player: 0.0 (zero out same player props)
        - same_game: 0.70 (30% reduction for same game)
        - same_team: 0.85 (15% reduction for same team)
        """
        self.correlation_adjustments = {
            "same_player": 0.0,   # Zero out same player props
            "same_game": 0.70,    # 30% reduction for same game
            "same_team": 0.85     # 15% reduction for same team
        }

    def calculate_hhi(self, stakes: List[float]) -> int:
        """Calculate Herfindahl-Hirschman Index for concentration"""
        if not stakes or sum(stakes) == 0:
            return 0

        total = sum(stakes)
        market_shares = [s / total for s in stakes]
        hhi = sum(share ** 2 for share in market_shares) * 10000
        return int(hhi)

    def interpret_hhi(self, hhi: int) -> str:
        """Interpret HHI concentration level"""
        if hhi < 1500:
            return "Low concentration - well diversified"
        elif hhi < 2500:
            return "Moderate concentration - acceptable"
        else:
            return "High concentration - needs diversification"

    def detect_correlations(self, props: List[Dict[str, Any]]) -> Dict[str, List[Tuple[int, int]]]:
        """Detect correlations between props"""
        correlations = {
            "same_player": [],
            "same_game": [],
            "same_team": []
        }

        for i in range(len(props)):
            for j in range(i + 1, len(props)):
                prop1, prop2 = props[i], props[j]

                # Same player
                if prop1.get("player") == prop2.get("player"):
                    correlations["same_player"].append((i, j))

                # Same game
                if prop1.get("game_id") == prop2.get("game_id"):
                    correlations["same_game"].append((i, j))

                # Same team
                if prop1.get("team") == prop2.get("team"):
                    correlations["same_team"].append((i, j))

        return correlations

    def apply_correlation_adjustments(self, props: List[Dict[str, Any]], stakes: List[float]) -> List[float]:
        """Apply stake reductions for correlated props"""
        adjusted_stakes = stakes.copy()
        correlations = self.detect_correlations(props)

        # Same player: keep only highest EV prop
        for i, j in correlations["same_player"]:
            ev_i = props[i].get("ev", 0) if "ev" in props[i] else props[i].get("confidence", 0)
            ev_j = props[j].get("ev", 0) if "ev" in props[j] else props[j].get("confidence", 0)
            if ev_i < ev_j:
                adjusted_stakes[i] = 0
            else:
                adjusted_stakes[j] = 0

        # Same game: reduce lower EV prop
        for i, j in correlations["same_game"]:
            if adjusted_stakes[i] > 0 and adjusted_stakes[j] > 0:
                ev_i = props[i].get("ev", 0) if "ev" in props[i] else props[i].get("confidence", 0)
                ev_j = props[j].get("ev", 0) if "ev" in props[j] else props[j].get("confidence", 0)
                if ev_i < ev_j:
                    adjusted_stakes[i] *= self.correlation_adjustments["same_game"]
                else:
                    adjusted_stakes[j] *= self.correlation_adjustments["same_game"]

        # Same team: reduce lower EV prop
        for i, j in correlations["same_team"]:
            if adjusted_stakes[i] > 0 and adjusted_stakes[j] > 0:
                ev_i = props[i].get("ev", 0) if "ev" in props[i] else props[i].get("confidence", 0)
                ev_j = props[j].get("ev", 0) if "ev" in props[j] else props[j].get("confidence", 0)
                if ev_i < ev_j:
                    adjusted_stakes[i] *= self.correlation_adjustments["same_team"]
                else:
                    adjusted_stakes[j] *= self.correlation_adjustments["same_team"]

        return adjusted_stakes


class PerformanceAnalyzer:
    """
    Integrated performance analytics for the betting system.
    Tracks metrics, calculates ROI, Sharpe ratio, CLV, and generates reports.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize performance analyzer with optional custom config"""
        self.config = config or {
            "data_dir": "data",
            "report_dir": "reports/performance",
            "performance_history": "data/performance_history.csv",
            "bankroll_file": "data/bankroll.json",
            "min_samples_for_metrics": 5,
            "critical_metrics": {
                "hit_rate": {"threshold": 0.52, "direction": "above"},
                "roi": {"threshold": 0.05, "direction": "above"},
                "clv": {"threshold": 0.02, "direction": "above"},
                "max_drawdown": {"threshold": 0.15, "direction": "below"}
            }
        }
        os.makedirs(self.config["report_dir"], exist_ok=True)

    def calculate_metrics(self, period: str = "all") -> Dict[str, Any]:
        """
        Calculate comprehensive performance metrics.

        Args:
            period: Time period for analysis ("all", "daily", "weekly", "monthly")

        Returns:
            Dictionary containing calculated metrics
        """
        perf_file = self.config["performance_history"]
        if not os.path.exists(perf_file):
            return {"error": "No performance history found"}

        df = pd.read_csv(perf_file)

        if df.empty:
            return {"error": "Empty performance history"}

        # Filter by period if needed
        if period != "all" and "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])
            days_map = {"daily": 1, "weekly": 7, "monthly": 30}
            if period in days_map:
                cutoff = datetime.now() - timedelta(days=days_map[period])
                df = df[df["date"] >= cutoff]

        # Calculate metrics
        metrics = {
            "total_bets": len(df),
            "period": period
        }

        # Hit rate
        if "result" in df.columns:
            results = pd.to_numeric(df["result"], errors="coerce").dropna()
            if len(results) > 0:
                metrics["hit_rate"] = (results > 0).sum() / len(results)
                metrics["total_profit"] = results.sum()

        # ROI
        if "stake" in df.columns and "profit" in df.columns:
            total_staked = pd.to_numeric(df["stake"], errors="coerce").sum()
            total_profit = pd.to_numeric(df["profit"], errors="coerce").sum()
            if total_staked > 0:
                metrics["roi"] = total_profit / total_staked

        # Average confidence
        if "confidence" in df.columns:
            metrics["avg_confidence"] = pd.to_numeric(df["confidence"], errors="coerce").mean()

        # Max drawdown
        if "bankroll" in df.columns:
            bankroll = pd.to_numeric(df["bankroll"], errors="coerce").dropna()
            if len(bankroll) > 0:
                running_max = bankroll.cummax()
                drawdown = (running_max - bankroll) / running_max
                metrics["max_drawdown"] = drawdown.max()

        # CLV (Closing Line Value)
        if "opening_edge" in df.columns and "closing_edge" in df.columns:
            opening = pd.to_numeric(df["opening_edge"], errors="coerce").mean()
            closing = pd.to_numeric(df["closing_edge"], errors="coerce").mean()
            if opening and closing:
                metrics["clv"] = (closing - opening) / abs(opening) if opening != 0 else 0

        return metrics

    def generate_performance_report(self, output_path: Optional[str] = None) -> str:
        """
        Generate a comprehensive performance report.

        Args:
            output_path: Optional custom output path

        Returns:
            Path to the generated report file
        """
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"{self.config['report_dir']}/performance_report_{timestamp}.txt"

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Calculate metrics for different periods
        all_metrics = self.calculate_metrics("all")
        daily_metrics = self.calculate_metrics("daily")
        weekly_metrics = self.calculate_metrics("weekly")
        monthly_metrics = self.calculate_metrics("monthly")

        # Generate report
        with open(output_path, "w") as f:
            f.write("="*60 + "\n")
            f.write("PERFORMANCE ANALYTICS REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*60 + "\n\n")

            for period_name, metrics in [
                ("ALL TIME", all_metrics),
                ("LAST 24 HOURS", daily_metrics),
                ("LAST 7 DAYS", weekly_metrics),
                ("LAST 30 DAYS", monthly_metrics)
            ]:
                f.write(f"\n{period_name}\n")
                f.write("-"*40 + "\n")

                if "error" in metrics:
                    f.write(f"  {metrics['error']}\n")
                    continue

                f.write(f"  Total Bets: {metrics.get('total_bets', 0)}\n")

                if "hit_rate" in metrics:
                    f.write(f"  Hit Rate: {metrics['hit_rate']:.2%}\n")

                if "roi" in metrics:
                    f.write(f"  ROI: {metrics['roi']:.2%}\n")

                if "total_profit" in metrics:
                    f.write(f"  Total Profit: ${metrics['total_profit']:.2f}\n")

                if "max_drawdown" in metrics:
                    f.write(f"  Max Drawdown: {metrics['max_drawdown']:.2%}\n")

                if "clv" in metrics:
                    f.write(f"  CLV: {metrics['clv']:.2%}\n")

                if "avg_confidence" in metrics:
                    f.write(f"  Avg Confidence: {metrics['avg_confidence']:.1f}%\n")

            f.write("\n" + "="*60 + "\n")

        return output_path


# ============================================================================
# TRAP FILTERS - Prevent bad bets from entering the system
# ============================================================================

def filter_bad_props(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """
    Apply trap filters to remove problematic props

    Returns: (filtered_dataframe, list_of_filter_notes)
    """
    notes: List[str] = []
    original_count = len(df)

    # Filter 1: Remove pitcher batting props (hits, home_runs, RBI, runs, total_bases)
    batting_markets = ['hits', 'home_runs', 'rbi', 'runs', 'total_bases']
    pitching_markets = ['strikeouts', 'pitching_outs', 'earned_runs']

    # Identify pitchers (players with pitching_outs in any row)
    pitcher_names: Set[str] = set()
    if 'market' in df.columns:
        pitcher_names = set(df[df['market'].isin(pitching_markets)]['player'].unique())  # type: ignore

    # Remove batting props for pitchers
    if pitcher_names:
        mask = ~((df['player'].isin(pitcher_names)) & (df['market'].isin(batting_markets)))  # type: ignore
        removed = len(df) - mask.sum()
        if removed > 0:
            notes.append(f"🚫 Removed {removed} pitcher batting props")
            df = df[mask].copy()

    # Filter 2: Remove extremely high variance props with low confidence
    if 'confidence' in df.columns:
        # Convert confidence to float if string
        df['confidence_float'] = df['confidence'].apply(_to_float_conf)  # type: ignore

        # Example: home_runs with confidence < 70% are traps
        high_variance_markets = ['home_runs']
        mask = ~((df['market'].isin(high_variance_markets)) & (df['confidence_float'] < 70.0))  # type: ignore
        removed = len(df) - mask.sum()
        if removed > 0:
            notes.append(f"🚫 Removed {removed} high variance/low confidence props")
            df = df[mask].copy()

    # Filter 3: Remove props with suspicious line movement (if you have historical data)
    # TODO: Add line movement analysis when historical data available

    # Filter 4: Minimum confidence threshold
    MIN_CONFIDENCE = 55.0
    if 'confidence_float' in df.columns:
        mask = df['confidence_float'] >= MIN_CONFIDENCE  # type: ignore
        removed = len(df) - mask.sum()
        if removed > 0:
            notes.append(f"🚫 Removed {removed} props below {MIN_CONFIDENCE}% confidence")
            df = df[mask].copy()

    filtered_count = len(df)
    if filtered_count < original_count:
        notes.append(f"✅ Filtered: {original_count} → {filtered_count} props ({original_count - filtered_count} removed)")

    return df, notes

# ============================================================================

class OptimizedSixParlaySystem:
    def __init__(self, total_bankroll: float = 20.0, use_advanced_risk: bool = True):
        """Initialize the 6-parlay lock system with optional advanced risk management"""
        self.total_bankroll = total_bankroll
        self.use_advanced_risk = use_advanced_risk

        # Fixed stake distribution (highest to lowest)
        self.stake_distribution = [5.00, 4.00, 3.50, 3.00, 2.50, 2.00]

        # Parlay names for branding
        self.parlay_names = [
            "THE FORTRESS",
            "THE CRUSHER",
            "MIXED EXCELLENCE",
            "THE PRODUCER",
            "VALUE STACK",
            "SNEAKY CORNERS"
        ]

        # Minimum confidence thresholds per tier
        self.confidence_tiers = {
            1: 80.0,  # Tier 1: 80%+ confidence
            2: 75.0,  # Tier 2: 75-80% confidence
            3: 70.0,  # Tier 3: 70-75% confidence
            4: 65.0,  # Tier 4: 65-70% confidence
            5: 60.0,  # Tier 5: 60-65% confidence
            6: 55.0   # Tier 6: 55%+ confidence
        }

        self.legs_per_parlay = 4  # Standard 4-leg parlays
        self.use_kelly_sizing = False  # Toggle for Kelly vs fixed stakes
        self.base_unit = 2.5  # Base unit for Kelly sizing

        # Initialize risk management components
        if self.use_advanced_risk:
            self.bankroll_manager = BankrollManager(default_bankroll=total_bankroll)
            self.risk_analyzer = RiskAnalyzer()
            self.performance_analyzer = PerformanceAnalyzer()
            # Update total_bankroll from saved state
            self.total_bankroll = self.bankroll_manager.get_bankroll()
            print(f"💰 Advanced Risk Management: Bankroll ${self.total_bankroll:,.2f}")
        else:
            self.bankroll_manager = None
            self.risk_analyzer = None
            self.performance_analyzer = None

        # Initialize override engine with empty data (load from files if available)
        self.override_engine = self._load_override_engine()
        self.game_script = GameScriptAnalyzer()
        
        # Initialize quiz calibrator for confidence adjustments
        try:
            from quiz_calibrator import QuizCalibrator
            self.quiz_calibrator = QuizCalibrator()
            print("🎯 Quiz calibrator initialized")
        except ImportError:
            self.quiz_calibrator = None
            print("⚠️  Quiz calibrator not available")
        
        # Calibration knobs (lightweight, can be moved to JSON later)
        self.confidence_floor = 50.0  # New: lower bound after adjustments
        self.confidence_cap = 90.0    # New: cap optimistic scores until calibrated
        
        # Phase 3: Initialize specialist models if available
        if SPECIALISTS_AVAILABLE:
            try:
                self.specialist_system = SpecialistModelSystem()
                self.feature_engineer = EnhancedFeatureEngineer()
                self.use_specialists = True
                print("✅ Phase 3: Specialist system initialized (Enhanced features + 3 specialist models)")
            except Exception as e:
                print(f"⚠️  Failed to initialize specialists: {e}")
                self.specialist_system = None
                self.feature_engineer = None
                self.use_specialists = False
        else:
            self.specialist_system = None
            self.feature_engineer = None
            self.use_specialists = False

    def _load_override_engine(self):
        """Load override engine with data from files if available"""
        override_dir = "data/override"

        # Load data files (gracefully handle missing files)
        weather_data: Dict[str, Any] = self._load_json_file(f"{override_dir}/weather_data.json", {})
        player_history: Dict[str, Any] = self._load_json_file(f"{override_dir}/player_history.json", {})
        matchup_data: Dict[str, Any] = self._load_json_file(f"{override_dir}/matchup_data.json", {})
        sportsbook_lines: Dict[str, Any] = self._load_json_file(f"{override_dir}/sportsbook_lines.json", {})
        prop_variance_db: Dict[str, Any] = self._load_json_file(f"{override_dir}/prop_variance.json", {})
        trust_list: Dict[str, Any] = self._load_json_file(
            f"{override_dir}/trust_list.json",
            {"strikeouts": [], "hits": [], "home_runs": []}
        )

        return ConfidenceOverrideEngine(
            weather_data=weather_data,
            player_history=player_history,
            matchup_data=matchup_data,
            sportsbook_lines=sportsbook_lines,
            prop_variance_db=prop_variance_db,
            trust_list=trust_list
        )

    def _load_json_file(self, filepath: str, default_value: Any) -> Any:
        """Load JSON file or return default if missing"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    return json.load(f)
            else:
                print(f"⚠️  Override data not found: {filepath} (using defaults)")
                return default_value
        except Exception as e:
            print(f"⚠️  Error loading {filepath}: {e} (using defaults)")
            return default_value

    def calculate_edge_percentage(self, confidence: float) -> float:
        """
        Calculate implied edge from confidence

        Simple proxy: edge ≈ (confidence - 50) for over/under bets
        More sophisticated: Compare to market odds
        """
        return max(0, confidence - 50)  # Basic edge calculation

    def kelly_stake_sizing(self, parlay_confidence: float, tier: int, parlay_odds: float = 3.0) -> float:
        """
        Calculate stake using Kelly Criterion formula

        Full Kelly Formula: f = (bp - q) / b
        where:
          b = decimal odds - 1
          p = probability of winning (confidence)
          q = 1 - p
          f = fraction of bankroll to bet

        We use fractional Kelly (default 0.5) for risk management
        """
        if not self.use_kelly_sizing:
            return self.stake_distribution[tier - 1] if tier <= len(self.stake_distribution) else 1.0

        # Convert confidence to probability
        p = parlay_confidence / 100.0
        q = 1 - p

        # Use parlay odds (default 3.0 for 4-leg parlays ~+300)
        b = parlay_odds - 1

        # Kelly formula
        kelly_fraction = ((b * p) - q) / b

        # Apply fractional Kelly (0.5 = half Kelly)
        kelly_fraction *= 0.5

        # Ensure positive and reasonable
        kelly_fraction = max(0.01, min(0.10, kelly_fraction))  # 1%-10% of bankroll

        # Calculate stake
        stake = self.total_bankroll * kelly_fraction

        # Apply risk limits if advanced risk management is enabled
        if self.use_advanced_risk and self.bankroll_manager:
            risk_limits = self.bankroll_manager.get_risk_limits()
            stake = min(stake, risk_limits["prop_max"])

        # Round to nearest $0.50
        return round(stake * 2) / 2

    def get_stake_for_parlay(self, tier: int, parlay_confidence: float) -> float:
        """Get stake for a parlay (Kelly or fixed)"""
        if self.use_kelly_sizing:
            return self.kelly_stake_sizing(parlay_confidence, tier)
        else:
            return self.stake_distribution[tier - 1] if tier <= len(self.stake_distribution) else 1.0

    def load_data(self, csv_file: str) -> pd.DataFrame:
        """Load betting data from CSV with trap filters applied"""
        try:
            df = pd.read_csv(csv_file)  # type: ignore[call-overload]
            print(f"✅ Loaded {len(df)} plays from {csv_file}")

            # Preserve source values for transparency
            df['source_confidence'] = df['confidence'].copy()
            df['source_prediction'] = df['prediction'].copy()

            # Apply trap filters to remove bad props
            df, filter_notes = filter_bad_props(df)
            for note in filter_notes:
                print(f"   {note}")
            
            # Apply quiz-based calibration if available
            if hasattr(self, 'quiz_calibrator') and self.quiz_calibrator:
                try:
                    df = self.quiz_calibrator.apply_calibration_to_props(df)
                except Exception as e:
                    print(f"⚠️  Quiz calibration skipped: {e}")
            
            # Apply historical game data calibration (system self-testing)
            try:
                historical_cal_path = "data/override/historical_calibration.json"
                if os.path.exists(historical_cal_path):
                    with open(historical_cal_path, 'r') as f:
                        historical_cal = json.load(f)
                    
                    # Normalize stat multipliers to lowercase for matching
                    stat_multipliers_raw = historical_cal.get('stat_multipliers', {})
                    stat_multipliers = {k.lower(): v for k, v in stat_multipliers_raw.items()}
                    
                    # Create mapping of common market variations to calibrated stats
                    market_mappings = {
                        'pass yards': 'passing yards',
                        'passing yards': 'passing yards',
                        'rush yards': 'rushing yards',
                        'rushing yards': 'rushing yards',
                        'receiving yards': 'receiving yards',
                        'rec yards': 'receiving yards',
                        'receptions': 'receptions',
                        'rec': 'receptions'
                    }
                    
                    applied_count = 0
                    shown_samples = 0
                    
                    for idx in df.index:
                        market = str(df.loc[idx, 'market']).strip().lower()
                        
                        # Try direct match first, then mapping
                        mapped_market = market_mappings.get(market, market)
                        
                        if mapped_market in stat_multipliers:
                            multiplier = stat_multipliers[mapped_market]['multiplier']
                            old_conf = df.loc[idx, 'confidence']
                            new_conf = old_conf * multiplier
                            df.loc[idx, 'confidence'] = new_conf
                            level = stat_multipliers[mapped_market]['level']
                            accuracy = stat_multipliers[mapped_market]['accuracy']
                            applied_count += 1
                            
                            if shown_samples < 3:  # Show first 3 applications
                                print(f"   📊 Historical: {market} → {multiplier}x ({accuracy:.1f}%, {level})")
                                shown_samples += 1
                    
                    overall_acc = historical_cal.get('overall_accuracy', 0)
                    print(f"✅ Applied historical calibration: {applied_count} props adjusted (system {overall_acc:.1f}% accurate)")
            except Exception as e:
                print(f"⚠️  Historical calibration skipped: {e}")

            return df
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return pd.DataFrame()

    def convert_confidence_to_decimal(self, conf_str: Any) -> float:
        """Convert confidence value to decimal percentage (e.g., '85%' -> 85.0)."""
        if conf_str is None:
            return 0.0
        if isinstance(conf_str, str):
            s = conf_str.strip()
            if s.endswith('%'):
                s = s[:-1]
            try:
                return float(s)
            except Exception:
                return 0.0
        try:
            return float(conf_str)
        except Exception:
            return 0.0

    def apply_confidence_calibration(self, base_conf: float, market: str, variance_tag: str, 
                                      weather: Optional[str] = None, location: Optional[str] = None) -> float:
        """
        Apply results-based calibration AND context awareness to confidence scores

        Now uses real betting results + weather/location context:
        - Loads calibration config from data/override/calibration_config.json
        - Applies global multiplier (reduces overall overconfidence)
        - Applies confidence bucket adjustments
        - Applies market-specific multipliers
        - Applies variance penalties
        - **NEW**: Applies weather and location context multipliers

        Falls back to simple variance-based adjustment if no calibration available.
        """
        # Try to use results-based calibration from override engine
        if hasattr(self, 'override_engine') and self.override_engine:
            calibrated = self.override_engine.apply_calibration(base_conf, market)
            
            # **NEW**: Apply context awareness (weather + location)
            if hasattr(self.override_engine, 'apply_context_adjustment'):
                calibrated, context_notes = self.override_engine.apply_context_adjustment(
                    calibrated, market, weather, location
                )
                # Log context adjustments if significant
                if context_notes and any('DANGER' in n or 'BOOST' in n for n in context_notes):
                    print(f"   🌤️ Context: {', '.join(context_notes)}")
            
            # Still apply variance adjustment on top if needed
            v = (variance_tag or '').lower()
            if v == 'high':
                calibrated -= 1.0  # Reduced from 3.0 since calibration handles most
            elif v == 'medium':
                calibrated -= 0.5  # Reduced from 1.0
            return max(self.confidence_floor, min(self.confidence_cap, calibrated))

        # Fallback: simple variance-based calibration
        adj = base_conf
        v = (variance_tag or '').lower()
        if v == 'high':
            adj -= 3.0
        elif v == 'medium':
            adj -= 1.0
        # Clamp
        return max(self.confidence_floor, min(self.confidence_cap, adj))

    def _get_play_confidence(self, play: Dict[str, Any]) -> float:
        """Return the confidence to use for a play (adjusted if available)."""
        if 'adjusted_confidence' in play and play['adjusted_confidence'] is not None:
            return float(play['adjusted_confidence'])
        conf = play.get('confidence')
        if isinstance(conf, str):
            try:
                return float(conf.strip('%'))
            except Exception:
                return float(conf)
        return float(conf) if conf is not None else 0.0

    def calculate_parlay_probability(self, plays: List[Dict[str, Any]]) -> float:
        """Calculate combined probability for a parlay"""
        probabilities = [self._get_play_confidence(p) / 100.0 for p in plays]
        combined_np = np.prod(probabilities) * 100
        combined = float(combined_np)
        return round(combined, 1)

    def create_unique_key(self, player: str, market: str, line: float) -> str:
        """
        Create unique identifier for a play
        Uses ONLY PLAYER NAME to enforce GLOBAL zero-overlap:
        Each player can only appear in ONE parlay across the entire system
        (different markets of same player = correlation risk, not diversification)
        
        This prevents: Caleb Williams in both THE CRUSHER and VALUE STACK
        """
        return f"{player}"  # GLOBAL zero-overlap: one player = one parlay only

    def select_plays_for_tier(self, available_plays: pd.DataFrame,
                              min_confidence: float,
                              num_plays: int,
                              used_keys: Set[str]) -> Tuple[List[Dict[str, Any]], Set[str]]:
        """
        Select plays for a specific tier without overlaps
        NOW WITH OVERRIDE ENGINE: Evaluates each pick through 6-layer brain
        MARKET DIVERSITY: Ensures variety of prop types in each parlay

        Returns: (selected_plays, updated_used_keys)
        """
        # Filter by confidence threshold
        eligible = available_plays[
            available_plays['confidence'] >= min_confidence
        ].copy()

        # Sort by confidence (highest first)
        eligible = eligible.sort_values('confidence', ascending=False)

        # BIAS BALANCE FIX: Ensure we include both OVERS and UNDERS in selection pool
        # Count available predictions
        over_count = (eligible['prediction'].str.upper() == 'OVER').sum()
        under_count = (eligible['prediction'].str.upper() == 'UNDER').sum()
        total_eligible = len(eligible)

        if total_eligible > 0:
            over_pct = (over_count / total_eligible) * 100
            under_pct = (under_count / total_eligible) * 100

            print(f"🎯 Tier selection pool: {total_eligible} plays ({over_count} overs/{under_count} unders = {over_pct:.1f}%/{under_pct:.1f}%)")

            # FORCE DIVERSITY: Always include both overs and unders in selection pool
            # This prevents all-over or all-under parlays even if confidence scores differ
            if over_pct > 60 and under_count > 0:
                print(f"   ⚖️  Forcing UNDER inclusion (pool was {over_pct:.1f}% overs)")
                # Take top picks from both to ensure diversity
                overs_df = eligible[eligible['prediction'].str.upper() == 'OVER'].head(num_plays * 2)
                unders_df = eligible[eligible['prediction'].str.upper() == 'UNDER'].head(num_plays * 2)
                eligible = pd.concat([overs_df, unders_df]).sort_values('confidence', ascending=False)
                print(f"   ✅ New pool: {len(overs_df)} overs + {len(unders_df)} unders")
            elif under_pct > 60 and over_count > 0:
                print(f"   ⚖️  Forcing OVER inclusion (pool was {under_pct:.1f}% unders)")
                # Take top picks from both to ensure diversity
                unders_df = eligible[eligible['prediction'].str.upper() == 'UNDER'].head(num_plays * 2)
                overs_df = eligible[eligible['prediction'].str.upper() == 'OVER'].head(num_plays * 2)
                eligible = pd.concat([unders_df, overs_df]).sort_values('confidence', ascending=False)
                print(f"   ✅ New pool: {len(unders_df)} unders + {len(overs_df)} overs")

        selected: List[Dict[str, Any]] = []
        new_used_keys: Set[str] = set(used_keys)
        override_notes: List[str] = []
        used_markets: Dict[str, int] = {}  # Track market usage for diversity
        MAX_SAME_MARKET = 2  # Allow max 2 of same market type per parlay

        # Track prediction diversity (OVER/UNDER balance)
        prediction_counts: Dict[str, int] = {'OVER': 0, 'UNDER': 0}
        MIN_UNDERS_PER_PARLAY = 1  # Require at least 1 UNDER per parlay (diversity)

        for _, play in eligible.iterrows():
            # Create unique key
            play_key = self.create_unique_key(
                play['player'],
                play['market'],
                play['line']
            )

            # Skip if already used
            if play_key in new_used_keys:
                continue

            # Check market diversity - skip if too many of this market already
            market = str(play.get('market', ''))
            if used_markets.get(market, 0) >= MAX_SAME_MARKET:
                continue  # Too many of this market type already

            # Apply override engine evaluation
            player_data = {
                'name': play['player'],
                'team': play.get('team', ''),
                'game_id': play.get('game_id', ''),
                'stadium': play.get('stadium', '')
            }

            override_result = self.override_engine.evaluate(
                player=player_data,
                prop_type=play['market'],
                line=play['line'],
                model_projection=play.get('projection', play['line']),
                venice_confidence=play['confidence']
            )

            # Apply override decision
            if override_result == "RED":
                override_notes.append(f"❌ SKIPPED {play['player']} {play['market']}: RED flag")
                continue  # Skip this pick entirely

            # Convert row to plain dict and add override tag
            play_dict: Dict[str, Any] = dict(play)  # type: ignore[arg-type]
            play_dict['override'] = override_result
            
            # ===================================================================
            # PHASE 3 INTEGRATION: Apply Specialist Models
            # ===================================================================
            if self.use_specialists and self.specialist_system and self.feature_engineer:
                try:
                    # Step 1: Apply enhanced feature engineering
                    play_dict = self.feature_engineer.engineer_all_features(play_dict)
                    
                    # Step 2: Get specialist prediction
                    specialist_result = self.specialist_system.ensemble_predict(play_dict)
                    
                    # Step 3: Check recommendation
                    if specialist_result['recommendation'] == 'SKIP':
                        # Danger scenario detected - auto-skip
                        override_notes.append(
                            f"🚨 SPECIALIST SKIP {play['player']} {play['market']}: "
                            f"{specialist_result['confidence']:.1f}% ({specialist_result['specialist_model']}) "
                            f"- {', '.join(specialist_result.get('adjustments', []))}"
                        )
                        continue  # Skip this pick
                    
                    # Step 4: Use specialist confidence if higher than base
                    specialist_conf = specialist_result['confidence']
                    base_conf_before_specialist = float(play['confidence'])
                    
                    if specialist_conf > base_conf_before_specialist:
                        # Specialist found boost scenario - use their confidence
                        play_dict['confidence'] = specialist_conf
                        play_dict['specialist_model'] = specialist_result['specialist_model']
                        play_dict['specialist_boost'] = specialist_conf - base_conf_before_specialist
                        override_notes.append(
                            f"✅ SPECIALIST BOOST {play['player']} {play['market']}: "
                            f"+{specialist_conf - base_conf_before_specialist:.1f}% ({specialist_result['specialist_model']})"
                        )
                    elif specialist_result['recommendation'] == 'MONITOR':
                        # Moderate confidence - use specialist insights
                        play_dict['specialist_model'] = specialist_result['specialist_model']
                        play_dict['specialist_note'] = 'MONITOR'
                        
                except Exception as e:
                    # If specialist fails, continue with normal processing
                    print(f"   ⚠️  Specialist error for {play['player']}: {e}")
            # ===================================================================
            # END PHASE 3 INTEGRATION
            # ===================================================================

            # Baseline confidence
            base_conf = float(play['confidence'])

            # CONFIDENCE BOOST: Add differentiation based on data quality
            # If all props have same confidence (like 70), add variance based on:
            # 1. Mandatory checks pass rate (higher = more confident)
            # 2. Line favorability (easier lines = more confident)

            # Mandatory checks boost (0-10 points)
            if 'mandatory_checks_pass_rate' in play:
                pass_rate = float(play.get('mandatory_checks_pass_rate', 0))
                base_conf += pass_rate * 10  # 40% pass rate = +4 points

            # Line favorability: INVERTED - Penalize suspiciously easy lines (trap props)
            # LOW lines often = player NOT featured (TE3, WR5, backup RB)
            # HIGH lines with high confidence = model sees edge on challenging line
            line_val = float(play.get('line', 0))
            market_lower = str(play.get('market', '')).lower()
            # Get TRUE source confidence (before any boosts)
            source_conf = float(play.get('confidence', 70))

            # Determine if this is a "yardage" market (higher numbers) vs "count" market (lower numbers)
            is_yardage = any(x in market_lower for x in ['yards', 'yds', 'passing', 'rushing', 'receiving'])

            # TRAP DETECTION: Low lines = backup players, low usage, DO NOT BET
            # Skip these entirely - they're traps, not value picks
            if play.get('prediction', 'OVER').upper() == 'OVER':
                # OVERS: Trap detection for suspiciously low lines
                if line_val <= 1.5:
                    # SKIP trap props entirely - set confidence below floor
                    base_conf = self.confidence_floor - 10  # Force skip
                elif line_val <= 2.5 and source_conf < 76:
                    base_conf -= 5  # Caution: Moderately low line, weak confidence
                # HIGH lines with high confidence = good value pick
                elif line_val >= 6.5 and source_conf >= 75:
                    base_conf += 3  # Challenging line, model likes it = value
                elif line_val >= 4.5 and source_conf >= 75:
                    base_conf += 1  # Medium-high line with confidence
            else:  # UNDER
                # UNDERS: Symmetric trap detection
                if not is_yardage:
                    # Count markets: Low unders with weak confidence = trap
                    if line_val <= 1.5:
                        base_conf -= 20  # MAXIMUM penalty - trap props (backup players)
                    elif line_val <= 2.5 and source_conf < 76:
                        base_conf -= 5
                    # High unders with confidence = value
                    elif line_val >= 6.5 and source_conf >= 75:
                        base_conf += 3
                else:
                    # Yardage markets: Reward challenging unders
                    if line_val >= 100 and source_conf >= 75:
                        base_conf += 3
                    elif line_val >= 50 and source_conf >= 75:
                        base_conf += 1            # Add game script adjustment (if game lines available)
            try:
                g_adj, g_reasons = self.game_script.analyze(
                    game_id=str(play.get('game_id', '')),
                    team=str(play.get('team', '')),
                    market=str(play.get('market', ''))
                )
            except Exception:
                g_adj, g_reasons = 0.0, []

            # Determine variance tag for market
            variance_dict: Dict[str, Any] = cast(Dict[str, Any], getattr(self.override_engine, 'variance', {}))
            variance_tag = str(variance_dict.get(str(play.get('market', '')), 'medium'))

            # Override-based nudges
            if override_result == "GREEN":
                base_conf += 3.0  # smaller than before
            elif override_result == "YELLOW":
                base_conf -= 3.0

            # Apply game script
            base_conf += g_adj

            # Extract weather and location context (if available)
            weather = None
            location = None
            
            # Try to get weather from play data
            if 'weather' in play:
                weather = str(play['weather'])
            elif 'stadium' in play:
                # Infer weather from stadium (dome vs outdoor)
                stadium = str(play.get('stadium', '')).lower()
                if 'dome' in stadium or 'indoor' in stadium or 'retractable' in stadium:
                    weather = 'dome'
                else:
                    weather = 'clear'  # Default outdoor to clear
            
            # Try to get location from play data
            if 'home_away' in play:
                location = str(play['home_away'])
            elif 'location' in play:
                location = str(play['location'])
            # If not available, leave as None (no context adjustment)

            # Apply variance calibration with context awareness
            calibrated = self.apply_confidence_calibration(
                base_conf, 
                str(play.get('market', '')), 
                variance_tag,
                weather=weather,
                location=location
            )
            play_dict['adjusted_confidence'] = calibrated
            if g_reasons:
                override_notes.extend([f"🧮 Script {play['player']} {play['market']}: {r}" for r in g_reasons])

            # Add to selected
            selected.append(play_dict)
            new_used_keys.add(play_key)

            # Track market usage for diversity
            used_markets[market] = used_markets.get(market, 0) + 1

            # Track prediction type (OVER/UNDER)
            pred_type = str(play.get('prediction', 'OVER')).upper()
            prediction_counts[pred_type] = prediction_counts.get(pred_type, 0) + 1

            # Stop when we have enough
            if len(selected) >= num_plays:
                break

        # ENFORCE UNDER MINIMUM: If we have no unders and unders are available, replace worst over with best under
        if prediction_counts.get('UNDER', 0) < MIN_UNDERS_PER_PARLAY and len(selected) > 0:
            unders_available = eligible[eligible['prediction'].str.upper() == 'UNDER']
            if len(unders_available) > 0:
                # Find the lowest confidence OVER in selected
                overs_in_selected = [p for p in selected if p.get('prediction', 'OVER').upper() == 'OVER']
                if len(overs_in_selected) > 0:
                    worst_over = min(overs_in_selected, key=lambda x: x.get('adjusted_confidence', 0))
                    worst_over_key = self.create_unique_key(worst_over['player'], worst_over['market'], worst_over['line'])

                    # Find best available UNDER (not already used)
                    for _, under_play in unders_available.iterrows():
                        under_key = self.create_unique_key(under_play['player'], under_play['market'], under_play['line'])
                        if under_key not in new_used_keys:
                            # Replace worst over with this under
                            selected = [p for p in selected if self.create_unique_key(p['player'], p['market'], p['line']) != worst_over_key]
                            under_dict = dict(under_play)
                            under_dict['adjusted_confidence'] = float(under_play.get('confidence', 70))
                            selected.append(under_dict)
                            new_used_keys.discard(worst_over_key)
                            new_used_keys.add(under_key)
                            print(f"   🔄 Swapped {worst_over['player']} OVER for {under_play['player']} UNDER (diversity)")
                            break

        # RANDOMIZE LEG ORDER: Prevent predictable patterns (UNDER always last)
        import random
        random.shuffle(selected)  # Mix up positions so UNDER isn't always in last leg

        # Print override notes if any
        if override_notes:
            print("\n🧠 OVERRIDE ENGINE ACTIONS:")
            for note in override_notes:
                print(f"   {note}")

        return selected, new_used_keys

    def reality_check(self, df: pd.DataFrame) -> None:
        """
        Reality check: Warn if betting patterns show fear/bias
        """
        print("\n" + "🧠 " + "="*78)
        print("MINDSET CHECK - Analyzing your betting psychology...")
        print("="*80)

        # Check 1: All OVER or all UNDER?
        if 'prediction' in df.columns:
            overs = (df['prediction'].str.upper() == 'OVER').sum()
            unders = (df['prediction'].str.upper() == 'UNDER').sum()
            total = len(df)

            if overs == total:
                print("⚠️  WARNING: 100% OVER picks. Do you have edge or bias?")
            elif unders == total:
                print("⚠️  WARNING: 100% UNDER picks. Do you have edge or bias?")
            else:
                print(f"✅ Good: {overs} OVER, {unders} UNDER - showing balanced analysis")

        # Check 2: Confidence distribution
        if 'confidence' in df.columns:
            conf_numeric = df['confidence'].apply(self.convert_confidence_to_decimal)  # type: ignore
            tier1 = (conf_numeric >= 80).sum()
            tier2 = ((conf_numeric >= 75) & (conf_numeric < 80)).sum()
            tier3 = ((conf_numeric >= 70) & (conf_numeric < 75)).sum()
            weak = (conf_numeric < 70).sum()

            print(f"\n📊 Confidence Distribution:")
            print(f"   🥇 Tier 1 (80%+): {tier1} picks - YOUR HAMMERS")
            print(f"   🥈 Tier 2 (75-80%): {tier2} picks - SOLID SUPPORT")
            print(f"   🥉 Tier 3 (70-75%): {tier3} picks - QUESTIONABLE")
            print(f"   🚫 Weak (<70%): {weak} picks - WHY BET THESE?")

            if tier1 == 0:
                print("\n⚠️  WARNING: No 80%+ confidence picks. Do you really have an edge?")
            elif tier1 >= 4:
                print(f"\n✅ EXCELLENT: {tier1} picks at 80%+ confidence. You have conviction.")

            if weak > tier1 + tier2:
                print("⚠️  WARNING: More weak picks than strong. You're betting scared.")

        # Check 3: Player concentration
        if 'player' in df.columns:
            player_counts = df['player'].value_counts()
            max_player = player_counts.max()
            max_player_name = player_counts.idxmax()

            if max_player > 6:
                print(f"\n⚠️  WARNING: {max_player_name} appears {max_player} times.")
                print("   This will create correlation. Use each player strategically once.")

        print("\n💭 REMEMBER: Bet your BEST picks with CONVICTION, not all picks with hope.")
        print("="*80 + "\n")

    def build_six_parlays(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Build exactly 6 parlays with zero overlap

        Returns list of parlay dictionaries
        """
        # First, run reality check on the data
        self.reality_check(df)

        print("="*80)
        print("🔒 BUILDING 6 OPTIMIZED PARLAY LOCKS")
        print("="*80)

        parlays: List[Dict[str, Any]] = []
        used_keys: Set[str] = set()

        # Ensure confidence is numeric
        if df['confidence'].dtype == 'object':
            df['confidence'] = df['confidence'].apply(self.convert_confidence_to_decimal)  # type: ignore

        for tier in range(1, 7):
            print(f"\n🎯 Building LOCK {tier}: {self.parlay_names[tier-1]}")

            min_conf = self.confidence_tiers[tier]
            # Stake will be calculated after we know parlay combined confidence
            stake = 0.0  # Placeholder

            # Select plays for this tier
            plays, used_keys = self.select_plays_for_tier(
                df, min_conf, self.legs_per_parlay, used_keys
            )

            if len(plays) < self.legs_per_parlay:
                print(f"⚠️  Warning: Only {len(plays)} plays available for tier {tier}")
                # If not enough plays, lower the threshold slightly
                min_conf -= 5
                plays, used_keys = self.select_plays_for_tier(
                    df, min_conf, self.legs_per_parlay, used_keys
                )

            if len(plays) < self.legs_per_parlay:
                print(f"❌ Error: Cannot build parlay {tier} - insufficient unique plays")
                continue

            # Calculate combined probability
            combined_prob = self.calculate_parlay_probability(plays)

            # Calculate stake (Kelly or fixed) based on combined confidence
            avg_conf = sum(self._get_play_confidence(p) for p in plays) / len(plays)
            stake = self.get_stake_for_parlay(tier, avg_conf)

            # Create parlay object
            parlay: Dict[str, Any] = {
                'parlay_id': f'LOCK{tier}',
                'parlay_name': self.parlay_names[tier-1],
                'tier': tier,
                'stake': stake,
                'combined_probability': combined_prob,
                'plays': plays,
                'calibration': {
                    'floor': self.confidence_floor,
                    'cap': self.confidence_cap
                },
                'num_legs': len(plays)
            }

            parlays.append(parlay)
            print(f"  ✅ {len(plays)} legs | ${stake} stake | {combined_prob}% combined | Avg: {avg_conf:.1f}%")

            for i, play in enumerate(plays, 1):
                conf = self._get_play_confidence(play)
                pred = play.get('prediction', 'OVER').upper()
                pred_symbol = "O" if pred == "OVER" else "U"
                market_display = play['market'].replace('_', ' ').title()[:20]
                print(f"     {i}. {play['player'][:22]:<22} {market_display:<20} {pred_symbol}{play['line']:<6} ({conf}%)")

        return parlays

    def create_betting_sheet(self, parlays: List[Dict[str, Any]]) -> pd.DataFrame:
        """Create a formatted betting sheet CSV"""
        rows: List[Dict[str, Any]] = []

        for parlay in parlays:
            for leg_num, play in enumerate(parlay['plays'], 1):
                conf = self._get_play_confidence(play)

                # Get prediction direction (default to OVER if not specified)
                prediction = play.get('prediction', 'OVER').upper()

                # Calculate confidence delta for transparency
                source_conf = play.get('source_confidence', conf)
                conf_delta = conf - source_conf
                source_pred = play.get('source_prediction', prediction).upper()
                pred_changed = '✓' if source_pred != prediction else ''

                row: Dict[str, Any] = {
                    'parlay': parlay['parlay_id'],
                    'leg': leg_num,
                    'player': play['player'],
                    'market': play['market'],
                    'line': play['line'],
                    'prediction': prediction,
                    'confidence': f"{conf:.1f}%",
                    'source_confidence': f"{source_conf:.1f}%",
                    'confidence_delta': f"{conf_delta:+.1f}%",
                    'source_prediction': source_pred,
                    'pred_changed': pred_changed,
                    'team': play.get('team', 'N/A'),
                    'stake': f"${parlay['stake']:.2f}",
                    'parlay_name': parlay['parlay_name'],
                    'combined_probability': f"{parlay['combined_probability']}%"
                }
                rows.append(row)

        return pd.DataFrame(rows)

    def generate_summary_report(self, parlays: List[Dict[str, Any]]) -> str:
        """Generate a text summary report"""
        report: List[str] = []
        report.append("\n" + "="*80)
        report.append("🎯 YOUR 6 PARLAY LOCKS - " + datetime.now().strftime("%B %d, %Y"))
        report.append("="*80)

        total_stake = sum(p['stake'] for p in parlays)

        for i, parlay in enumerate(parlays, 1):
            report.append(f"\n### 🔒 LOCK {i} - \"{parlay['parlay_name']}\" (${parlay['stake']} stake)")
            report.append(f"Combined Probability: {parlay['combined_probability']}%")
            report.append("-" * 60)

            for j, play in enumerate(parlay['plays'], 1):
                conf = self._get_play_confidence(play)
                pred = play.get('prediction', 'OVER').upper()
                pred_symbol = "O" if pred == "OVER" else "U"
                market_display = play['market'].replace('_', ' ').title()[:20]
                report.append(f"{j}. {play['player']:<24} {market_display:<20} {pred_symbol}{play['line']:<6} ({conf}%)")

        report.append("\n" + "="*80)
        report.append(f"💰 TOTAL INVESTMENT: ${total_stake:.2f}")
        report.append(f"🎲 Total Parlays: {len(parlays)}")
        report.append("🔥 Zero overlap - each pick used strategically once")
        report.append("📈 Stakes weighted by confidence tier")
        report.append("="*80)

        return "\n".join(report)

    def save_results(self, parlays: List[Dict[str, Any]], output_dir: str = "deployment_results"):
        """Save all results to files"""
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 1. Save betting sheet CSV
        betting_sheet = self.create_betting_sheet(parlays)
        csv_file = os.path.join(output_dir, "real_names_betting_sheet.csv")
        betting_sheet.to_csv(csv_file, index=False)
        print(f"\n✅ Betting sheet saved: {csv_file}")

        # 2. Save JSON with full details
        json_file = os.path.join(output_dir, f"parlay_locks_{timestamp}.json")
        with open(json_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'total_stake': sum(p['stake'] for p in parlays),
                'parlays': parlays
            }, f, indent=2, default=str)
        print(f"✅ JSON details saved: {json_file}")

        # 3. Save text summary
        summary = self.generate_summary_report(parlays)
        txt_file = os.path.join(output_dir, f"summary_report_{timestamp}.txt")
        with open(txt_file, 'w') as f:
            f.write(summary)
        print(f"✅ Summary report saved: {txt_file}")

        # Print summary to console
        print(summary)

        return csv_file, json_file, txt_file


def main(use_live_data: bool = False, league: str = "NFL") -> None:
    """Main execution function"""
    print("\n" + "🔒"*40)
    print("OPTIMIZED 6-PARLAY LOCK SYSTEM")
    print("🔒"*40)

    # Initialize system with advanced risk management
    system = OptimizedSixParlaySystem(total_bankroll=20.0, use_advanced_risk=True)

    # Check stop-loss conditions FIRST before doing anything else
    if system.use_advanced_risk and system.bankroll_manager:
        print("\n🛡️ Checking Stop-Loss Conditions...")
        stop_loss = system.bankroll_manager.check_stop_loss()

        if any(stop_loss.values()):
            print("\n" + "❌"*40)
            print("STOP-LOSS TRIGGERED - BETTING HALTED")
            print("❌"*40)
            for reason, triggered in stop_loss.items():
                if triggered:
                    print(f"  🚫 {reason.replace('_', ' ').title()} Stop Loss")
            print("\n⚠️  Take a break and review your strategy.")
            print("💡 Reasons to pause:")
            print("   - Emotional decision making")
            print("   - Chasing losses")
            print("   - System calibration needed")
            return

        print("✅ All stop-loss checks passed")

        # Display current risk limits
        risk_limits = system.bankroll_manager.get_risk_limits()
        print(f"\n📊 Today's Risk Limits:")
        print(f"  Max Daily Risk: ${risk_limits['daily_max']:,.2f} ({system.bankroll_manager.max_daily_risk_pct:.1%} of bankroll)")
        print(f"  Max Per Prop: ${risk_limits['prop_max']:,.2f} ({system.bankroll_manager.max_prop_risk_pct:.1%} of bankroll)")

    # Initialize bias tracker
    try:
        from bias_tracker import BiasTracker
        bias_tracker = BiasTracker(threshold=0.60, min_samples=10)
        print("✅ Bias tracking enabled")
    except ImportError:
        print("⚠️  bias_tracker.py not found - bias tracking disabled")
        bias_tracker = None

    # Initialize mandatory checks
    try:
        from mandatory_checks_integration import MandatoryChecks
        mandatory_checker = MandatoryChecks()
        print("✅ Mandatory checks enabled")
    except ImportError:
        print("⚠️  mandatory_checks_integration.py not found - validation disabled")
        mandatory_checker = None

    # Determine data source based on league
    if league == "NFL":
        sample_file = "data/nfl_props_enhanced.csv"  # Phase 3: Use enhanced data with specialist fields
        print(f"🏈 Loading NFL props from {sample_file}")
    elif league == "MLB":
        sample_file = "deployment_results/sample_input.csv"
        print(f"⚾ Loading MLB props from {sample_file}")
    else:
        sample_file = "deployment_results/sample_input.csv"
        print(f"📊 Loading props from {sample_file}")

    if use_live_data:
        print(f"\n📡 Fetching live {league} props...")
        try:
            from live_data_providers import LivePropsAggregator
            aggregator = LivePropsAggregator()
            live_df = aggregator.fetch_all_props(league)

            if not live_df.empty:
                # Save live data to sample_file for processing
                os.makedirs('deployment_results', exist_ok=True)
                live_df.to_csv(sample_file, index=False)
                print(f"✅ Live data saved to {sample_file}")
            else:
                print("⚠️  No live data available. Using existing CSV.")
        except Exception as e:
            print(f"⚠️  Error fetching live data: {e}")
            print("   Falling back to existing CSV...")

    # Load data - you can modify this to accept command line arguments
    # For now, looking for a CSV with columns: player, market, line, confidence, team

    # Example: Create sample data structure
    print("\n📊 Loading betting props...")
    print("Expected columns: player, market, line, confidence, team")

    # Check if file exists, if not create sample
    if not os.path.exists(sample_file):
        print(f"\n⚠️  No input file found. Creating sample data...")

        # Create sample data based on your Cubs example
        sample_data: Dict[str, Any] = {
            'player': ['Justin Steele', 'Justin Steele', 'Javier Assad', 'Javier Assad',
                      'Cody Bellinger', 'Christopher Morel', 'Ian Happ', 'Cody Bellinger',
                      'Javier Assad', 'Justin Steele', 'Cody Bellinger', 'Christopher Morel',
                      'Christopher Morel', 'Cody Bellinger', 'Ian Happ', 'Justin Steele',
                      'Ian Happ', 'Christopher Morel', 'Christopher Morel', 'Cody Bellinger',
                      'Ian Happ', 'Ian Happ', 'Christopher Morel', 'Justin Steele'],
            'market': ['strikeouts', 'pitching_outs', 'pitching_outs', 'pitching_outs',
                      'total_bases', 'total_bases', 'total_bases', 'hits',
                      'pitching_outs', 'strikeouts', 'total_bases', 'total_bases',
                      'rbi', 'rbi', 'hits', 'hits',
                      'runs', 'runs', 'hits', 'hits',
                      'rbi', 'runs', 'runs', 'hits'],
            'line': [7.5, 15.5, 17.5, 15.5,
                    2.0, 2.0, 2.0, 0.5,
                    17.0, 3.5, 2.0, 2.0,
                    1.5, 1.5, 0.5, 1.0,
                    1.5, 1.0, 1.0, 0.5,
                    0.5, 1.5, 1.0, 1.0],
            'prediction': ['OVER']*24,  # All overs by default
            'confidence': [85, 83, 82, 81,
                          77, 76, 75, 75,
                          79, 78, 77, 76,
                          74, 73, 74, 73,
                          72, 71, 72, 75,
                          71, 72, 71, 73],
            'team': ['CHC']*24
        }

        sample_df = pd.DataFrame(sample_data)
        os.makedirs('deployment_results', exist_ok=True)
        sample_df.to_csv(sample_file, index=False)
        print(f"✅ Sample data created: {sample_file}")

    # Load the data
    df = system.load_data(sample_file)

    if df.empty:
        print("❌ No data loaded. Exiting.")
        return

    # ========================================
    # BIAS CHECK - Priority #2
    # ========================================
    if bias_tracker is not None:
        print("\n🔍 Checking for over/under bias...")
        is_balanced, bias_report = bias_tracker.check_slate_bias(df, verbose=True)

        # Check market-level bias
        market_bias = bias_tracker.check_market_bias(df, verbose=True)

        # Auto-balance if biased
        if not is_balanced:
            print("\n🔄 Auto-balancing predictions...")
            df = bias_tracker.auto_balance_predictions(df, target_ratio=0.55)

            # Re-check after balancing
            print("\n✅ Re-checking bias after auto-balance...")
            is_balanced_after, bias_report_after = bias_tracker.check_slate_bias(df, verbose=True)

        # Log to history
        bias_tracker.log_bias_check(bias_report, market_bias)
    # ========================================

    # ========================================
    # MANDATORY CHECKS - Priority #3
    # ========================================
    if mandatory_checker is not None:
        df, check_results = mandatory_checker.validate_props(df, verbose=True)

        # Optional: Filter out props that failed critical checks
        # high_pass_props = df[df['mandatory_checks_pass_rate'] >= 0.6]
        # if len(high_pass_props) < len(df):
        #     print(f"\n⚠️  Filtered {len(df) - len(high_pass_props)} props with low pass rates")
        #     df = high_pass_props
    # ========================================    # Build the 6 parlays
    parlays = system.build_six_parlays(df)

    if not parlays:
        print("❌ Failed to build parlays. Exiting.")
        return

    # Save results
    system.save_results(parlays)

    print("\n🎉 SYSTEM COMPLETE!")
    print("📁 All files saved to deployment_results/")
    print("🚀 Ready to bet with confidence!")


if __name__ == "__main__":
    main(use_live_data=False, league="NFL")
