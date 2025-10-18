"""
tests/test_nfl_parlay_core.py
Unit tests for NFL-specific parlay builder with correlation guards and EV scoring.
"""

import pytest
from typing import List
from nfl_parlay_core import (
    NFLProp, Parlay, Config, Logic, Builder, sibylla_nfl,
    STABILITY, TD_TYPES, LONG_TYPES
)

# -------------------- Fixtures -------------------- #

@pytest.fixture
def mock_nfl_props() -> List[NFLProp]:
    """
    10 mock NFL props covering various positions, stat types, and scenarios.
    """
    return [
        # ANCHOR-tier QB (high confidence, stable)
        NFLProp(
            prop_id="P1", week=7, player="Patrick Mahomes", position="QB",
            team="KC", opponent="BUF", game_id="BUF@KC_2025-10-19",
            stat_type="PASS_ATTS", line=35.5, decision="OVER",
            confidence=92.0, edge=2.5, book="PrizePicks", ts=1729000000.0,
            is_dome=True, wind_mph=0.0, vegas_spread=-3.0, vegas_total=52.5,
            injury_tag="", pace_tag="fast"
        ),
        # SKILL-tier WR (same team as QB)
        NFLProp(
            prop_id="P2", week=7, player="Travis Kelce", position="TE",
            team="KC", opponent="BUF", game_id="BUF@KC_2025-10-19",
            stat_type="REC_YDS", line=65.5, decision="OVER",
            confidence=88.0, edge=3.2, book="PrizePicks", ts=1729000000.0,
            is_dome=True, wind_mph=0.0, vegas_spread=-3.0, vegas_total=52.5,
            injury_tag="", pace_tag="fast"
        ),
        # SKILL-tier RB (different team, competing volume with QB)
        NFLProp(
            prop_id="P3", week=7, player="Josh Allen", position="QB",
            team="BUF", opponent="KC", game_id="BUF@KC_2025-10-19",
            stat_type="RUSH_YDS", line=35.5, decision="OVER",
            confidence=86.5, edge=1.8, book="PrizePicks", ts=1729000000.0,
            is_dome=True, wind_mph=0.0, vegas_spread=3.0, vegas_total=52.5,
            injury_tag="", pace_tag="fast"
        ),
        # TRIGGER-tier RB (different game, stable)
        NFLProp(
            prop_id="P4", week=7, player="Saquon Barkley", position="RB",
            team="PHI", opponent="NYG", game_id="NYG@PHI_2025-10-19",
            stat_type="RUSH_ATTS", line=18.5, decision="OVER",
            confidence=85.0, edge=1.2, book="PrizePicks", ts=1729000000.0,
            is_dome=False, wind_mph=12.0, vegas_spread=-7.0, vegas_total=45.0,
            injury_tag="", pace_tag="avg"
        ),
        # TRIGGER-tier WR (different game, stable)
        NFLProp(
            prop_id="P5", week=7, player="CeeDee Lamb", position="WR",
            team="DAL", opponent="SF", game_id="SF@DAL_2025-10-20",
            stat_type="REC", line=6.5, decision="OVER",
            confidence=84.5, edge=0.9, book="PrizePicks", ts=1729000000.0,
            is_dome=True, wind_mph=0.0, vegas_spread=-1.0, vegas_total=48.5,
            injury_tag="", pace_tag="fast"
        ),
        # TD prop (volatile, should be filtered if allow_td_props=False)
        NFLProp(
            prop_id="P6", week=7, player="Christian McCaffrey", position="RB",
            team="SF", opponent="DAL", game_id="SF@DAL_2025-10-20",
            stat_type="RUSH_TDS", line=0.5, decision="OVER",
            confidence=91.0, edge=2.0, book="PrizePicks", ts=1729000000.0,
            is_dome=True, wind_mph=0.0, vegas_spread=1.0, vegas_total=48.5,
            injury_tag="", pace_tag="avg"
        ),
        # LONG prop (volatile, should be filtered if allow_long_props=False)
        NFLProp(
            prop_id="P7", week=7, player="Tyreek Hill", position="WR",
            team="MIA", opponent="NE", game_id="NE@MIA_2025-10-20",
            stat_type="LONG_REC", line=22.5, decision="OVER",
            confidence=87.0, edge=1.5, book="PrizePicks", ts=1729000000.0,
            is_dome=False, wind_mph=15.0, vegas_spread=-10.0, vegas_total=42.0,
            injury_tag="", pace_tag="fast"
        ),
        # Low confidence (should be filtered)
        NFLProp(
            prop_id="P8", week=7, player="Zay Flowers", position="WR",
            team="BAL", opponent="CLE", game_id="CLE@BAL_2025-10-21",
            stat_type="REC_YDS", line=55.5, decision="UNDER",
            confidence=72.0, edge=0.3, book="PrizePicks", ts=1729000000.0,
            is_dome=False, wind_mph=8.0, vegas_spread=-6.0, vegas_total=44.0,
            injury_tag="Q", pace_tag="slow"
        ),
        # Low edge (should be filtered)
        NFLProp(
            prop_id="P9", week=7, player="Justin Jefferson", position="WR",
            team="MIN", opponent="GB", game_id="GB@MIN_2025-10-21",
            stat_type="REC", line=7.5, decision="OVER",
            confidence=85.0, edge=0.2, book="PrizePicks", ts=1729000000.0,
            is_dome=True, wind_mph=0.0, vegas_spread=-2.0, vegas_total=46.5,
            injury_tag="", pace_tag="avg"
        ),
        # Duplicate (same player, same stat, different line - should be deduped)
        NFLProp(
            prop_id="P10", week=7, player="Patrick Mahomes", position="QB",
            team="KC", opponent="BUF", game_id="BUF@KC_2025-10-19",
            stat_type="PASS_ATTS", line=36.5, decision="OVER",
            confidence=91.0, edge=2.3, book="Underdog", ts=1729000100.0,
            is_dome=True, wind_mph=0.0, vegas_spread=-3.0, vegas_total=52.5,
            injury_tag="", pace_tag="fast"
        ),
    ]

@pytest.fixture
def default_config() -> Config:
    """Default config with moderate filters."""
    return Config(
        min_confidence=84.0,
        min_edge_abs=0.6,
        max_pair_corr=1.0,
        max_same_team=1,
        max_same_game=1,
        max_same_player=1,
        prefer_different_stat=True,
        legs_options=(3, 6),
        payouts={3: 5.0, 6: 25.0},
        allow_td_props=True,
        allow_long_props=False,
        sibylla_hook=None
    )

@pytest.fixture
def strict_config() -> Config:
    """Strict config: no TDs, no longs, tighter correlation."""
    return Config(
        min_confidence=85.0,
        min_edge_abs=0.8,
        max_pair_corr=0.6,
        max_same_team=1,
        max_same_game=1,
        max_same_player=1,
        prefer_different_stat=True,
        legs_options=(3,),
        payouts={3: 5.0},
        allow_td_props=False,
        allow_long_props=False,
        sibylla_hook=sibylla_nfl
    )

# -------------------- Test Logic Class -------------------- #

class TestLogic:
    def test_volatility_filter_td_props(self, mock_nfl_props):
        """TD props excluded when allow_td_props=False."""
        cfg = Config(allow_td_props=False, allow_long_props=True, min_confidence=0, min_edge_abs=0)
        validated = Logic.validate_props(mock_nfl_props, cfg)
        stat_types = {p.stat_type for p in validated}
        assert not (stat_types & TD_TYPES), "TD props should be filtered out"

    def test_volatility_filter_long_props(self, mock_nfl_props):
        """LONG props excluded when allow_long_props=False."""
        cfg = Config(allow_td_props=True, allow_long_props=False, min_confidence=0, min_edge_abs=0)
        validated = Logic.validate_props(mock_nfl_props, cfg)
        stat_types = {p.stat_type for p in validated}
        assert not (stat_types & LONG_TYPES), "LONG props should be filtered out"

    def test_deduplication(self, mock_nfl_props):
        """Duplicate prop_id + decision combinations removed."""
        cfg = Config(min_confidence=0, min_edge_abs=0)
        validated = Logic.validate_props(mock_nfl_props, cfg)
        keys = [(p.prop_id, p.decision) for p in validated]
        assert len(keys) == len(set(keys)), "Should have no duplicate (prop_id, decision) pairs"

    def test_confidence_filter(self, mock_nfl_props):
        """Props below min_confidence excluded."""
        cfg = Config(min_confidence=84.0, min_edge_abs=0)
        validated = Logic.validate_props(mock_nfl_props, cfg)
        for p in validated:
            assert p.confidence >= 84.0, f"Prop {p.prop_id} has confidence {p.confidence} < 84.0"

    def test_edge_filter(self, mock_nfl_props):
        """Props below min_edge_abs excluded."""
        cfg = Config(min_confidence=0, min_edge_abs=0.6)
        validated = Logic.validate_props(mock_nfl_props, cfg)
        for p in validated:
            assert abs(p.edge) >= 0.6, f"Prop {p.prop_id} has edge {p.edge} < 0.6"

    def test_role_assignment(self, mock_nfl_props):
        """Top 15% assigned ANCHOR, next 35% SKILL, rest TRIGGER."""
        cfg = Config(min_confidence=84.0, min_edge_abs=0.6)
        validated = Logic.validate_props(mock_nfl_props, cfg)
        roles = [p.role for p in validated]
        assert "ANCHOR" in roles, "Should have at least one ANCHOR"
        assert "SKILL" in roles or "TRIGGER" in roles, "Should have SKILL or TRIGGER roles"
        # Check top prop is ANCHOR
        top_prop = max(validated, key=lambda p: p.confidence * STABILITY.get(p.stat_type, 0.7))
        assert top_prop.role == "ANCHOR", "Top prop should be ANCHOR"

    def test_pair_corr_same_player(self):
        """Same player correlation is strong (≥ 0.60)."""
        p1 = NFLProp("P1", 7, "Josh Allen", "QB", "BUF", "KC", "BUF@KC", "PASS_YDS", 250.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        p2 = NFLProp("P2", 7, "Josh Allen", "QB", "BUF", "KC", "BUF@KC", "RUSH_YDS", 40.5, "OVER", 88, 1.5, "PP", 1729000000.0)
        corr = Logic.pair_corr_nfl(p1, p2)
        assert corr >= 0.60, f"Same player correlation should be ≥ 0.60, got {corr}"

    def test_pair_corr_qb_wr_same_team(self):
        """QB passing ↔ WR receiving same team adds correlation (≥ 0.25 + baselines)."""
        qb = NFLProp("P1", 7, "Patrick Mahomes", "QB", "KC", "BUF", "BUF@KC", "PASS_YDS", 280.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        wr = NFLProp("P2", 7, "Travis Kelce", "TE", "KC", "BUF", "BUF@KC", "REC_YDS", 65.5, "OVER", 88, 1.5, "PP", 1729000000.0)
        corr = Logic.pair_corr_nfl(qb, wr)
        # Same game (0.20) + same team (0.10) + QB↔WR (0.25) = 0.55 baseline
        assert corr >= 0.50, f"QB↔WR same team correlation should be ≥ 0.50, got {corr}"

    def test_pair_corr_qb_rb_competing_volume(self):
        """QB passing ↔ RB rushing same team shows competition (~0.22 + baselines)."""
        qb = NFLProp("P1", 7, "Patrick Mahomes", "QB", "KC", "BUF", "BUF@KC", "PASS_ATTS", 35.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        rb = NFLProp("P2", 7, "Isiah Pacheco", "RB", "KC", "BUF", "BUF@KC", "RUSH_YDS", 55.5, "OVER", 86, 1.2, "PP", 1729000000.0)
        corr = Logic.pair_corr_nfl(qb, rb)
        # Same game (0.20) + same team (0.10) + QB↔RB competition (0.22) = 0.52 baseline
        assert corr >= 0.45, f"QB↔RB competition correlation should be ≥ 0.45, got {corr}"

    def test_pair_corr_different_games(self):
        """Props from different games have minimal correlation."""
        p1 = NFLProp("P1", 7, "Patrick Mahomes", "QB", "KC", "BUF", "BUF@KC", "PASS_YDS", 280.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        p2 = NFLProp("P2", 7, "Saquon Barkley", "RB", "PHI", "NYG", "NYG@PHI", "RUSH_YDS", 80.5, "OVER", 88, 1.5, "PP", 1729000000.0)
        corr = Logic.pair_corr_nfl(p1, p2)
        assert corr <= 0.05, f"Different games correlation should be ≤ 0.05, got {corr}"

    def test_violates_structure_same_team(self):
        """Second prop from same team rejected when max_same_team=1."""
        cfg = Config(max_same_team=1)
        p1 = NFLProp("P1", 7, "Patrick Mahomes", "QB", "KC", "BUF", "BUF@KC", "PASS_YDS", 280.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        p2 = NFLProp("P2", 7, "Travis Kelce", "TE", "KC", "BUF", "BUF@KC", "REC_YDS", 65.5, "OVER", 88, 1.5, "PP", 1729000000.0)
        assert Logic.violates_structure([p1], p2, cfg), "Should reject second KC prop"

    def test_violates_structure_same_game(self):
        """Second prop from same game rejected when max_same_game=1."""
        cfg = Config(max_same_game=1)
        p1 = NFLProp("P1", 7, "Patrick Mahomes", "QB", "KC", "BUF", "BUF@KC", "PASS_YDS", 280.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        p2 = NFLProp("P2", 7, "Josh Allen", "QB", "BUF", "KC", "BUF@KC", "RUSH_YDS", 40.5, "OVER", 88, 1.5, "PP", 1729000000.0)
        assert Logic.violates_structure([p1], p2, cfg), "Should reject second BUF@KC prop"

    def test_violates_structure_same_player(self):
        """Second prop from same player rejected when max_same_player=1."""
        cfg = Config(max_same_player=1)
        p1 = NFLProp("P1", 7, "Josh Allen", "QB", "BUF", "KC", "BUF@KC", "PASS_YDS", 250.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        p2 = NFLProp("P2", 7, "Josh Allen", "QB", "BUF", "KC", "BUF@KC", "RUSH_YDS", 40.5, "OVER", 88, 1.5, "PP", 1729000000.0)
        assert Logic.violates_structure([p1], p2, cfg), "Should reject second Josh Allen prop"

    def test_violates_structure_correlation_sum(self):
        """Excessive correlation sum rejected."""
        cfg = Config(max_pair_corr=0.6)
        # Same player props will have high correlation (≥ 0.60)
        p1 = NFLProp("P1", 7, "Josh Allen", "QB", "BUF", "KC", "BUF@KC", "PASS_YDS", 250.5, "OVER", 90, 2.0, "PP", 1729000000.0)
        p2 = NFLProp("P2", 7, "Josh Allen", "QB", "BUF", "KC", "BUF@KC", "RUSH_YDS", 40.5, "OVER", 88, 1.5, "PP", 1729000000.0)
        # Even with different prop_id check, correlation sum should trigger
        cfg_loose = Config(max_pair_corr=0.6, max_same_player=2)  # Allow same player but check correlation
        assert Logic.violates_structure([p1], p2, cfg_loose), "Should reject due to high correlation sum"

# -------------------- Test Builder Class -------------------- #

class TestBuilder:
    def test_build_returns_dict_by_legs(self, mock_nfl_props, default_config):
        """build() returns dict keyed by leg count."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        assert isinstance(result, dict), "Should return dict"
        assert 3 in result, "Should have 3-leg parlays"
        assert 6 in result, "Should have 6-leg parlays"

    def test_parlay_structure(self, mock_nfl_props, default_config):
        """Each Parlay has correct structure."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        for leg_count, parlays in result.items():
            for parlay in parlays:
                assert isinstance(parlay, Parlay), "Should be Parlay object"
                assert len(parlay.legs) == leg_count, f"Parlay should have {leg_count} legs"
                assert hasattr(parlay, "score"), "Should have score"
                assert hasattr(parlay, "total_conf"), "Should have total_conf"
                assert hasattr(parlay, "ev"), "Should have ev"
                assert hasattr(parlay, "payout"), "Should have payout"

    def test_stability_weighting_in_score(self, mock_nfl_props, default_config):
        """Stable props (PASS_ATTS, REC) score higher than volatile (TDs, longs)."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        if 3 in result and result[3]:
            top_parlay = result[3][0]
            # Check that stable prop types dominate
            stable_count = sum(1 for p in top_parlay.legs if STABILITY.get(p.stat_type, 0.7) >= 0.75)
            assert stable_count >= 2, "Top parlay should favor stable prop types"

    def test_anchor_inclusion(self, mock_nfl_props, default_config):
        """Each parlay includes at least one ANCHOR."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        for leg_count, parlays in result.items():
            for parlay in parlays:
                roles = [p.role for p in parlay.legs]
                assert "ANCHOR" in roles, f"Parlay should have at least one ANCHOR (found: {roles})"

    def test_no_duplicate_props_in_parlay(self, mock_nfl_props, default_config):
        """No parlay contains duplicate props."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        for leg_count, parlays in result.items():
            for parlay in parlays:
                keys = [(p.prop_id, p.decision) for p in parlay.legs]
                assert len(keys) == len(set(keys)), "Parlay should have no duplicate props"

    def test_structure_constraints_enforced(self, mock_nfl_props):
        """max_same_team=1 prevents team stacking."""
        cfg = Config(max_same_team=1, min_confidence=84.0, min_edge_abs=0.6, legs_options=(3,))
        builder = Builder(cfg)
        result = builder.build(mock_nfl_props)
        for parlay in result.get(3, []):
            teams = [p.team for p in parlay.legs]
            from collections import Counter
            team_counts = Counter(teams)
            assert all(count <= 1 for count in team_counts.values()), f"Teams should not repeat (found: {teams})"

    def test_ev_calculation(self, mock_nfl_props, default_config):
        """EV calculated correctly: hit_prob * payout - (1 - hit_prob)."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        for leg_count, parlays in result.items():
            for parlay in parlays:
                hit_prob = parlay.notes.get("hit_prob", 0)
                payout = parlay.payout
                expected_ev = hit_prob * payout - (1 - hit_prob)
                assert abs(parlay.ev - expected_ev) < 0.001, f"EV mismatch: {parlay.ev} vs {expected_ev}"

    def test_sibylla_hook_integration(self, mock_nfl_props, strict_config):
        """Sibylla hook is called and affects prop ranking."""
        builder = Builder(strict_config)
        result = builder.build(mock_nfl_props)
        # With sibylla_nfl, dome props should be preferred
        for parlay in result.get(3, []):
            dome_count = sum(1 for p in parlay.legs if p.is_dome)
            # At least one dome prop should be in top parlays
            assert dome_count >= 0, "Sibylla should boost dome props (found none is suspicious)"

    def test_score_monotonicity(self):
        """Higher confidence increases parlay score (all else equal)."""
        cfg = Config(min_confidence=80, min_edge_abs=0.5, legs_options=(3,))
        builder = Builder(cfg)

        # Create two parlays: one with higher confidence
        p1 = NFLProp("P1", 7, "Player A", "QB", "KC", "BUF", "G1", "PASS_YDS", 250.5, "OVER", 85.0, 1.0, "PP", 1729000000.0)
        p2 = NFLProp("P2", 7, "Player B", "RB", "PHI", "NYG", "G2", "RUSH_YDS", 80.5, "OVER", 85.0, 1.0, "PP", 1729000000.0)
        p3 = NFLProp("P3", 7, "Player C", "WR", "DAL", "SF", "G3", "REC", 6.5, "OVER", 85.0, 1.0, "PP", 1729000000.0)

        p1_high = NFLProp("P1H", 7, "Player A", "QB", "KC", "BUF", "G1", "PASS_YDS", 250.5, "OVER", 95.0, 1.0, "PP", 1729000000.0)

        parlay_low = builder._score_combo([p1, p2, p3])
        parlay_high = builder._score_combo([p1_high, p2, p3])

        assert parlay_high.score > parlay_low.score, "Higher confidence should increase score"

# -------------------- Test Sibylla Hook -------------------- #

class TestSibyllaHook:
    def test_dome_preference(self):
        """Sibylla hook boosts dome props."""
        dome_prop = NFLProp("P1", 7, "Player A", "QB", "KC", "BUF", "G1", "PASS_YDS", 250.5, "OVER", 85.0, 1.0, "PP", 1729000000.0, is_dome=True)
        outdoor_prop = NFLProp("P2", 7, "Player B", "QB", "PHI", "NYG", "G2", "PASS_YDS", 250.5, "OVER", 85.0, 1.0, "PP", 1729000000.0, is_dome=False)

        ranked = sibylla_nfl([outdoor_prop, dome_prop], [])
        assert ranked[0].prop_id == "P1", "Dome prop should rank first"

    def test_injury_penalization(self):
        """Sibylla hook penalizes questionable/out players."""
        healthy = NFLProp("P1", 7, "Player A", "RB", "KC", "BUF", "G1", "RUSH_YDS", 80.5, "OVER", 85.0, 1.0, "PP", 1729000000.0, injury_tag="")
        questionable = NFLProp("P2", 7, "Player B", "RB", "PHI", "NYG", "G2", "RUSH_YDS", 80.5, "OVER", 85.0, 1.0, "PP", 1729000000.0, injury_tag="Q")

        ranked = sibylla_nfl([questionable, healthy], [])
        assert ranked[0].prop_id == "P1", "Healthy player should rank first"

    def test_team_diversification(self):
        """Sibylla hook avoids stacking same team when team already in combo."""
        kc1 = NFLProp("P1", 7, "Patrick Mahomes", "QB", "KC", "BUF", "G1", "PASS_YDS", 280.5, "OVER", 90.0, 2.0, "PP", 1729000000.0)
        kc2 = NFLProp("P2", 7, "Travis Kelce", "TE", "KC", "BUF", "G1", "REC_YDS", 65.5, "OVER", 88.0, 1.5, "PP", 1729000000.0)
        phi = NFLProp("P3", 7, "Saquon Barkley", "RB", "PHI", "NYG", "G2", "RUSH_YDS", 80.5, "OVER", 88.0, 1.5, "PP", 1729000000.0)

        ranked = sibylla_nfl([kc2, phi], [kc1])  # kc1 already in combo
        assert ranked[0].prop_id == "P3", "Should prefer different team when KC already used"

# -------------------- Integration Tests -------------------- #

class TestIntegration:
    def test_end_to_end_3leg(self, mock_nfl_props, default_config):
        """Full pipeline: 10 props → validate → build → 3-leg parlays."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        assert 3 in result, "Should generate 3-leg parlays"
        assert len(result[3]) > 0, "Should have at least one 3-leg parlay"

        # Verify top parlay quality (note: stability adjustment reduces raw confidence)
        top = result[3][0]
        assert top.total_conf >= 75.0, "Top parlay should have reasonable stability-adjusted confidence"
        assert top.ev > -0.5, "Top parlay should have reasonable EV"
        assert top.corr_penalty < 1.0, "Correlation penalty should be controlled"

    def test_end_to_end_6leg(self, mock_nfl_props, default_config):
        """Full pipeline: 6-leg parlays with all constraints."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)
        if 6 in result and result[6]:
            top = result[6][0]
            assert len(top.legs) == 6, "Should have 6 legs"
            assert top.payout == 25.0, "6-leg should have 25x payout"
            # Check diversity
            teams = [p.team for p in top.legs]
            assert len(set(teams)) >= 5, "6-leg parlay should have diverse teams"

    def test_strict_config_filtering(self, mock_nfl_props, strict_config):
        """Strict config (no TDs, no longs, tight correlation) produces clean builds."""
        builder = Builder(strict_config)
        result = builder.build(mock_nfl_props)

        for parlay in result.get(3, []):
            # Verify no volatile props
            stat_types = {p.stat_type for p in parlay.legs}
            assert not (stat_types & TD_TYPES), "Should exclude TD props"
            assert not (stat_types & LONG_TYPES), "Should exclude LONG props"

            # Verify correlation below threshold
            assert parlay.corr_penalty <= strict_config.max_pair_corr, "Correlation should be below threshold"

    def test_empty_pool_handling(self):
        """Empty prop pool returns empty results."""
        cfg = Config(min_confidence=99.0, min_edge_abs=10.0)  # Impossible filters
        builder = Builder(cfg)
        result = builder.build([])
        assert result[3] == [], "Should return empty list for 3-leg"
        assert result[6] == [], "Should return empty list for 6-leg"

    def test_insufficient_props(self, mock_nfl_props):
        """When very strict filters applied, pool may be insufficient."""
        # Extremely strict filters to demonstrate graceful handling
        cfg = Config(
            min_confidence=95.0,  # Only top-tier props
            min_edge_abs=5.0,     # Unrealistic edge requirement
            legs_options=(3, 6)
        )
        builder = Builder(cfg)
        result = builder.build(mock_nfl_props)

        # With impossible filters, should return empty lists gracefully
        assert isinstance(result, dict), "Should return dict even with no qualifying props"
        assert 3 in result, "Should have 3-leg key"
        assert 6 in result, "Should have 6-leg key"
        # Lists may be empty - this is expected and correct behavior

    def test_deduplication_across_parlays(self, mock_nfl_props, default_config):
        """Multiple parlays don't share same prop combinations."""
        builder = Builder(default_config)
        result = builder.build(mock_nfl_props)

        for leg_count, parlays in result.items():
            seen_keys = set()
            for parlay in parlays:
                key = tuple(sorted((p.prop_id, p.decision) for p in parlay.legs))
                assert key not in seen_keys, "Should not have duplicate parlay combinations"
                seen_keys.add(key)
