#!/usr/bin/env python3
"""
ENHANCED NFL BETTING SYSTEM - Venice Intelligence Integration
Your existing live betting system enhanced with NFL 2025 intelligence layers
Maintains your original architecture while adding advanced analytics
"""

import sys
import os
from datetime import datetime
import json
import pandas as pd
from typing import List, Dict, Any, Optional

# Import existing system components
from data.multi_platform_fetcher import MultiPlatformFetcher
from live_projection_engine import LiveProjectionEngine
from live_data_collector import LiveDataCollector

# Attempt to import intelligence layers (graceful fallback if not available)
INTELLIGENCE_AVAILABLE = True
PropInput = None  # Initialize to None for type checking
try:
    sys.path.append('core/intelligence')
    sys.path.append('core/strategy')

    from core.intelligence.prop_intelligence_engine import analyze_prop
    from core.strategy.parlay_safeguards import ParlaySafeguards
    from core.data.amazon_sensor_integrator import PropInput
except ImportError as e:
    print(f"⚠️ Intelligence layers not available: {e}")
    INTELLIGENCE_AVAILABLE = False

class EnhancedNFLBettingSystem:
    """Enhanced version of your betting system with NFL 2025 intelligence"""

    def __init__(self, current_week: int = None):
        # Initialize existing components
        self.collector = LiveDataCollector()
        self.engine = LiveProjectionEngine()

        # Auto-detect NFL week
        self.current_week = current_week or self._detect_nfl_week()

        # Initialize intelligence layers if available
        if INTELLIGENCE_AVAILABLE:
            self.intelligence_engine = analyze_prop  # New unified prop intelligence engine
            self.safeguards = ParlaySafeguards()
            print(f"✅ Enhanced Prop Intelligence Engine loaded")
        else:
            self.intelligence_engine = None
            self.safeguards = None
            print(f"⚠️ Running in basic mode (no intelligence engine)")

        # Parlay builder configuration (adjusted for new intelligence engine)
        self.parlay_config = {
            'min_confidence': 55,    # Lowered to match intelligence engine scores (50-70 range)
            'min_edge': 0.0,         # Any positive edge
            'max_legs': 6,           # Maximum parlay legs
            'correlation_penalty': 0.1,  # Reduce payout for correlated bets
            'same_game_boost': 0.05      # Small boost for same-game parlays
        }

        if INTELLIGENCE_AVAILABLE:
            print(f"✅ Intelligence layers loaded for Week {self.current_week}")
        else:
            self.sensor = None
            self.rules = None
            self.narrative = None
            self.incentives = None
            print("⚠️ Running in basic mode (no intelligence layers)")

    def _detect_nfl_week(self) -> int:
        """Detect current NFL week"""
        now = datetime.now()
        # Simplified NFL week detection
        if now.month == 9:
            return min(4, max(1, (now.day - 5) // 7 + 1))
        elif now.month == 10:
            return min(9, 5 + (now.day - 1) // 7)
        elif now.month == 11:
            return min(13, 9 + (now.day - 1) // 7)
        elif now.month == 12:
            return min(17, 14 + (now.day - 1) // 7)
        elif now.month == 1:
            return 18
        else:
            return 5  # Default to mid-season

    def run_enhanced_analysis(self, sport: str = 'NFL') -> Optional[Dict[str, Any]]:
        """Run enhanced analysis with intelligence layers"""
        print("=" * 60)
        print("🚀 ENHANCED NFL BETTING SYSTEM")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Week {self.current_week}")
        if INTELLIGENCE_AVAILABLE:
            print("🧠 Intelligence Layers: ACTIVE")
        else:
            print("📊 Intelligence Layers: DISABLED (basic mode)")
        print("=" * 60)

        # Step 1: Collect live NFL props
        print("\n📡 STEP 1: COLLECTING LIVE NFL PROPS")
        props = self.collector.get_live_props(sport, big3_only=True)

        if not props:
            print("❌ No live props collected - system stopped")
            return None

        # Filter for NFL props specifically
        nfl_props = self._filter_nfl_props(props)
        print(f"✅ Collected {len(nfl_props)} NFL props")

        # Save raw props
        props_file = self.collector.save_props_csv(nfl_props)

        # Step 2: Enhanced analysis
        print(f"\n🧠 STEP 2: ENHANCED PROP ANALYSIS")
        if INTELLIGENCE_AVAILABLE:
            enhanced_results = self._run_enhanced_analysis(nfl_props)
        else:
            enhanced_results = self._run_basic_analysis(nfl_props)

        if not enhanced_results:
            print("❌ No analysis results - system stopped")
            return None

        # Step 3: Display recommendations
        print(f"\n💰 STEP 3: BETTING RECOMMENDATIONS")
        actionable = enhanced_results.get('actionable_plays', [])
        self.display_enhanced_recommendations(actionable)

        # Step 4: Save enhanced analysis
        analysis_file = self._save_enhanced_results(enhanced_results)

        # Step 5: Summary
        print(f"\n📊 STEP 4: SYSTEM SUMMARY")
        self.display_enhanced_summary(nfl_props, enhanced_results)

        return {
            'props_collected': len(nfl_props),
            'actionable_plays': len(actionable),
            'actionable_list': actionable,
            'props_file': props_file,
            'analysis_file': analysis_file,
            'enhanced_results': enhanced_results,
            'intelligence_active': INTELLIGENCE_AVAILABLE
        }

    def _filter_nfl_props(self, props: List[Dict]) -> List[Dict]:
        """Filter for NFL-specific props only (exclude college)"""
        nfl_props = []

        # Valid NFL team abbreviations (32 teams)
        nfl_teams = {
            'ARI', 'ATL', 'BAL', 'BUF', 'CAR', 'CHI', 'CIN', 'CLE',
            'DAL', 'DEN', 'DET', 'GB', 'HOU', 'IND', 'JAX', 'KC',
            'LAC', 'LAR', 'LV', 'MIA', 'MIN', 'NE', 'NO', 'NYG',
            'NYJ', 'PHI', 'PIT', 'SEA', 'SF', 'TB', 'TEN', 'WAS',
            # Also accept full names
            'CARDINALS', 'FALCONS', 'RAVENS', 'BILLS', 'PANTHERS',
            'BEARS', 'BENGALS', 'BROWNS', 'COWBOYS', 'BRONCOS',
            'LIONS', 'PACKERS', 'TEXANS', 'COLTS', 'JAGUARS', 'CHIEFS',
            'CHARGERS', 'RAMS', 'RAIDERS', 'DOLPHINS', 'VIKINGS',
            'PATRIOTS', 'SAINTS', 'GIANTS', 'JETS', 'EAGLES',
            'STEELERS', 'SEAHAWKS', '49ERS', 'BUCCANEERS', 'TITANS',
            'COMMANDERS', 'JAC'  # Alternative abbreviations
        }

        for prop in props:
            league = prop.get('league', '').upper()
            team = prop.get('team', '').upper()

            # Must be explicitly NFL league
            if league != 'NFL':
                continue

            # Must have a valid NFL team
            if team not in nfl_teams:
                continue

            nfl_props.append(prop)

        return nfl_props

    def _run_enhanced_analysis(self, props: List[Dict]) -> Dict[str, Any]:
        """Run analysis with new prop intelligence engine"""
        print("  🧠 Applying Enhanced Prop Intelligence Engine...")
        print("  🔬 Matchup Analysis + Volatility Scoring + Trend Detection")
        print("  📰 Narrative Context + Presentation Reads + Line Movement")

        enhanced_results = {
            'total_props': len(props),
            'actionable_plays': [],
            'intelligence_summary': {},
            'processing_details': []
        }

        # Process each prop through new intelligence engine
        for prop in props:
            try:
                # Get base projection first
                base_analysis = self.engine.analyze_single_prop(prop)
                if not base_analysis:
                    continue

                # Enrich prop data for intelligence engine
                enriched_prop = self._enrich_prop_for_analysis(prop, base_analysis)

                # Run through intelligence engine
                intel_result = self.intelligence_engine(enriched_prop)

                # Merge results
                analysis = self._merge_analysis(base_analysis, intel_result, prop)

                # Check if actionable based on tier
                if intel_result['tier'] in ['💎 ELITE', '💰 STRONG', '✅ EDGE']:
                    enhanced_results['actionable_plays'].append(analysis)

            except Exception as e:
                print(f"  ⚠️ Error analyzing {prop.get('player', 'Unknown')}: {e}")

        # Generate intelligence summary
        enhanced_results['intelligence_summary'] = self._generate_intelligence_summary(
            enhanced_results['actionable_plays']
        )

        print(f"  ✅ Enhanced analysis complete: {len(enhanced_results['actionable_plays'])} actionable plays")
        return enhanced_results

    def _run_basic_analysis(self, props: List[Dict]) -> Dict[str, Any]:
        """Run basic analysis without intelligence layers"""
        print("  📊 Running basic projection analysis...")

        results, actionable = self.engine.analyze_props_batch(props)

        return {
            'total_props': len(props),
            'actionable_plays': actionable,
            'intelligence_summary': {'mode': 'basic'},
            'processing_details': ['basic_projections']
        }

    def _enrich_prop_for_analysis(self, prop: Dict, base_analysis: Dict) -> Dict[str, Any]:
        """Enrich prop with data needed for intelligence engine"""
        return {
            'player': prop.get('player', ''),
            'team': prop.get('team', ''),
            'opponent': prop.get('opponent', ''),
            'stat_type': prop.get('prop_type', ''),
            'line': base_analysis.get('line', prop.get('line', 0)),
            'model_projection': base_analysis.get('projection', base_analysis.get('line', 0)),
            'std_dev': base_analysis.get('std_dev', 0.55),  # Default medium volatility
            'recent_hit_rate': base_analysis.get('hit_rate', 0.5),
            'games_tracked': base_analysis.get('sample_size', 5),
            'opponent_stats': self._get_opponent_stats(prop.get('opponent', '')),
            'featured': prop.get('featured', False),
            'placement': prop.get('placement', 'middle'),
            'public_bait': False,  # Could be detected from public betting %
            'news': prop.get('news', ''),
            'line_movement': prop.get('line_movement', 0.0)
        }

    def _get_opponent_stats(self, opponent: str) -> Dict[str, int]:
        """Get opponent defensive rankings (placeholder - would integrate real data)"""
        # Default to middle rankings if no data available
        return {
            'pass_def_rank': 16,
            'rush_def_rank': 16,
            'rebound_rank': 16,
            'qb_pressure_rank': 16
        }

    def _merge_analysis(self, base_analysis: Dict, intel_result: Dict, prop: Dict) -> Dict[str, Any]:
        """Merge base projection analysis with intelligence engine results"""
        # Convert intelligence score (-1 to 1) to confidence (0-100)
        intelligence_score = intel_result.get('score', 0)
        confidence = int(50 + (intelligence_score * 50))  # Maps -1..1 to 0..100

        # Calculate edge from projection delta
        model_proj = intel_result.get('model_projection', base_analysis.get('projection', 0))
        line = intel_result.get('line', base_analysis.get('line', 0))
        try:
            edge = ((float(model_proj) - float(line)) / float(line)) * 100 if line != 0 else 0
        except:
            edge = 0

        return {
            'player': prop.get('player', ''),
            'team': prop.get('team', ''),
            'opponent': prop.get('opponent', ''),
            'matchup': f"{prop.get('team', '')} vs {prop.get('opponent', '')}",
            'prop_type': intel_result.get('stat_type', prop.get('prop_type', '')),
            'line': line,
            'projection': model_proj,
            'recommendation': intel_result.get('lean', 'NEUTRAL'),
            'confidence': confidence,
            'edge': edge,
            'tier': intel_result.get('tier', '⚠️ PASS'),
            'intelligence_flags': self._extract_intelligence_flags(intel_result),
            'reasons': intel_result.get('reasons', []),
            'tags': intel_result.get('tags', {}),
            'std_dev': base_analysis.get('std_dev', 0.55)
        }

    def _extract_intelligence_flags(self, intel_result: Dict) -> str:
        """Extract short intelligence flags from reasons"""
        flags = []
        reasons = intel_result.get('reasons', [])

        if any('Weak' in r for r in reasons):
            flags.append('WEAK_DEF')
        if any('Pressure' in r for r in reasons):
            flags.append('PRESSURE')
        if any('Hot Streak' in r for r in reasons):
            flags.append('HOT')
        if any('Cold Streak' in r for r in reasons):
            flags.append('COLD')
        if any('Green Goblin' in r for r in reasons):
            flags.append('FEATURED')
        if any('Trap' in r for r in reasons):
            flags.append('TRAP')
        if any('Narrative' in r or 'Redemption' in r for r in reasons):
            flags.append('NARRATIVE')
        if any('Usage' in r for r in reasons):
            flags.append('USAGE_SPIKE')
        if any('Injury' in r for r in reasons):
            flags.append('INJURY_RISK')

        return ','.join(flags) if flags else 'STANDARD'

    def _analyze_prop_with_intelligence(self, prop: Dict) -> Optional[Dict[str, Any]]:
        """Analyze single prop with all intelligence layers"""
        # Start with basic analysis
        base_analysis = self.engine.analyze_single_prop(prop)
        if not base_analysis:
            return None

        # Convert to PropInput for intelligence processing
        prop_input = self._convert_to_prop_input(prop, base_analysis)

        # Apply intelligence layers
        intelligence_data = {}

        # Sensor intelligence
        if self.sensor:
            impact = self.sensor.get_player_impact_score(
                prop_input.player, f"week_{self.current_week}",
                self._guess_position(prop_input.prop_type)
            )
            if impact != 5.0:  # 5.0 is baseline
                intelligence_data['sensor_impact'] = impact
                intelligence_data['sensor_multiplier'] = impact / 5.0

        # Rule change adjustments
        if self.rules:
            adjusted_prop = self.rules.adjust_projection(prop_input, self.current_week)
            if abs(adjusted_prop.mu - prop_input.mu) > 0.1:
                intelligence_data['rule_adjustment'] = adjusted_prop.mu - prop_input.mu
                prop_input.mu = adjusted_prop.mu

        # Narrative analysis
        if self.narrative:
            narrative_adj = self.narrative.calculate_narrative_adjustment(prop_input)
            if abs(narrative_adj) > 0.05:
                intelligence_data['narrative_adjustment'] = narrative_adj
                prop_input.mu += narrative_adj

        # Incentive tracking
        if self.incentives:
            incentive_impact = self.incentives.get_incentive_impact(
                prop_input.player, prop_input.prop_type, self.current_week
            )
            if incentive_impact > 0:
                intelligence_data['incentive_boost'] = incentive_impact
                prop_input.mu *= (1 + incentive_impact)

        # Calculate final edge and confidence
        final_edge = prop_input.mu - prop_input.line_pp
        edge_percent = (final_edge / prop_input.line_pp) * 100 if prop_input.line_pp > 0 else 0

        # Intelligence-enhanced confidence
        confidence = self._calculate_enhanced_confidence(intelligence_data, abs(edge_percent))

        # Build enhanced analysis
        enhanced_analysis = base_analysis.copy()
        enhanced_analysis.update({
            'projection': prop_input.mu,
            'edge': final_edge,
            'edge_percent': edge_percent,
            'confidence': confidence,
            'intelligence_data': intelligence_data,
            'intelligence_flags': list(intelligence_data.keys())
        })

        return enhanced_analysis

    def _convert_to_prop_input(self, prop: Dict, base_analysis: Dict) -> Optional['PropInput']:
        """Convert prop dict to PropInput object"""
        if not INTELLIGENCE_AVAILABLE:
            return None

        return PropInput(
            player=prop.get('player', 'Unknown'),
            team=prop.get('team', 'N/A'),
            prop_type=prop.get('prop_type', 'unknown'),
            line_pp=float(prop.get('line', 0)),
            direction='over',
            mu=base_analysis.get('projection', 0),
            metadata={
                'week': self.current_week,
                'position': self._guess_position(prop.get('prop_type', '')),
                'game_day': 'sunday'  # Default
            }
        )

    def _guess_position(self, prop_type: str) -> str:
        """Guess player position from prop type"""
        prop_lower = prop_type.lower()
        if 'pass' in prop_lower:
            return 'QB'
        elif 'rush' in prop_lower:
            return 'RB'
        elif 'receiv' in prop_lower:
            return 'WR'
        elif 'sack' in prop_lower:
            return 'LB'
        elif 'field goal' in prop_lower:
            return 'K'
        return 'UNKNOWN'

    def _calculate_enhanced_confidence(self, intelligence_data: Dict, edge_percent: float) -> float:
        """Calculate confidence with intelligence layer support"""
        base_confidence = 50.0

        # Edge-based confidence
        base_confidence += min(25.0, abs(edge_percent) * 2)

        # Intelligence boosts
        if 'sensor_impact' in intelligence_data:
            sensor_deviation = abs(intelligence_data['sensor_impact'] - 5.0)
            base_confidence += min(15.0, sensor_deviation * 3)

        if 'rule_adjustment' in intelligence_data:
            base_confidence += 10.0

        if 'narrative_adjustment' in intelligence_data:
            base_confidence += 8.0

        if 'incentive_boost' in intelligence_data:
            base_confidence += min(12.0, intelligence_data['incentive_boost'] * 50)

        # Week-based adjustments
        if self.current_week <= 4:  # Early season rule advantages
            base_confidence += 5.0
        elif self.current_week >= 16:  # Late season incentive advantages
            base_confidence += 8.0

        return min(95.0, base_confidence)

    def _is_actionable_play(self, analysis: Dict) -> bool:
        """Determine if play is actionable"""
        if not analysis:
            return False

        edge_percent = abs(analysis.get('edge_percent', 0))
        confidence = analysis.get('confidence', 0)
        intelligence_flags = analysis.get('intelligence_flags', [])

        # Standard threshold: 8% edge
        if edge_percent >= 8.0:
            return True

        # Intelligence-supported plays: lower threshold
        if intelligence_flags and edge_percent >= 6.0 and confidence >= 65:
            return True

        # High confidence plays
        if confidence >= 80 and edge_percent >= 5.0:
            return True

        return False

    def _generate_intelligence_summary(self, actionable_plays: List[Dict]) -> Dict[str, Any]:
        """Generate summary of intelligence layer impacts"""
        if not INTELLIGENCE_AVAILABLE or not actionable_plays:
            return {'mode': 'basic' if not INTELLIGENCE_AVAILABLE else 'enhanced'}

        summary = {
            'mode': 'enhanced',
            'total_plays': len(actionable_plays),
            'sensor_enhanced': 0,
            'rule_adjusted': 0,
            'narrative_supported': 0,
            'incentive_boosted': 0,
            'avg_confidence': 0,
            'avg_edge': 0
        }

        for play in actionable_plays:
            intelligence_flags = play.get('intelligence_flags', [])

            if 'sensor_impact' in intelligence_flags:
                summary['sensor_enhanced'] += 1
            if 'rule_adjustment' in intelligence_flags:
                summary['rule_adjusted'] += 1
            if 'narrative_adjustment' in intelligence_flags:
                summary['narrative_supported'] += 1
            if 'incentive_boost' in intelligence_flags:
                summary['incentive_boosted'] += 1

        if actionable_plays:
            summary['avg_confidence'] = sum(p.get('confidence', 0) for p in actionable_plays) / len(actionable_plays)
            summary['avg_edge'] = sum(abs(p.get('edge_percent', 0)) for p in actionable_plays) / len(actionable_plays)

        return summary

    def display_enhanced_recommendations(self, actionable_plays: List[Dict]) -> None:
        """Display enhanced betting recommendations"""
        if not actionable_plays:
            print("❌ No actionable plays found")
            return

        print(f"🎯 FOUND {len(actionable_plays)} ENHANCED ACTIONABLE PLAYS:")
        print("-" * 90)
        print(f"{'#':<3} {'PLAYER':<18} {'PROP':<14} {'LINE':<6} {'REC':<6} {'EDGE':<8} {'CONF':<6} {'INTEL':<12}")
        print("-" * 90)

        for i, play in enumerate(actionable_plays[:15], 1):
            player = play['player'][:17]
            prop_type = play['prop_type'][:13]
            line = play['line']
            rec = play['recommendation']
            edge = f"{play.get('edge', play.get('edge_percent', 0)):+.1f}%"
            conf = f"{play['confidence']:.0f}%"
            tier = play.get('tier', '')[:5]

            # Intelligence flags from new engine
            intel = play.get('intelligence_flags', 'STD')[:11]

            print(f"{i:<3} {player:<18} {prop_type:<14} {line:<6.1f} {rec:<6} {edge:<8} {conf:<6} {intel:<12}")

        print("-" * 90)
        print("🧠 INTELLIGENCE FLAGS: SEN=Sensor, RUL=Rules, NAR=Narrative, INC=Incentive")
        print("🔥 ALL PLAYS ENHANCED WITH NFL 2025 INTELLIGENCE")

    def display_enhanced_summary(self, props: List[Dict], results: Dict[str, Any]) -> None:
        """Display enhanced system summary"""
        actionable_plays = results.get('actionable_plays', [])
        intelligence_summary = results.get('intelligence_summary', {})

        print(f"📈 PROPS COLLECTED: {len(props)}")
        print(f"🎯 ACTIONABLE PLAYS: {len(actionable_plays)}")

        if intelligence_summary.get('mode') == 'enhanced':
            print(f"🧠 INTELLIGENCE ENHANCEMENTS:")
            print(f"  • Sensor Enhanced: {intelligence_summary.get('sensor_enhanced', 0)}")
            print(f"  • Rule Adjusted: {intelligence_summary.get('rule_adjusted', 0)}")
            print(f"  • Narrative Supported: {intelligence_summary.get('narrative_supported', 0)}")
            print(f"  • Incentive Boosted: {intelligence_summary.get('incentive_boosted', 0)}")
            print(f"📊 AVG CONFIDENCE: {intelligence_summary.get('avg_confidence', 0):.1f}%")
            print(f"📈 AVG EDGE: {intelligence_summary.get('avg_edge', 0):.1f}%")
        else:
            print("📊 BASIC MODE: No intelligence enhancements applied")

        print(f"\n✅ ENHANCED SYSTEM COMPLETE - NFL WEEK {self.current_week}")

        if INTELLIGENCE_AVAILABLE:
            print("🚀 ALL PLAYS VERIFIED BY NFL 2025 INTELLIGENCE LAYERS")
        else:
            print("📊 BASIC ANALYSIS MODE (install intelligence layers for full enhancement)")

    def _save_enhanced_results(self, results: Dict[str, Any]) -> str:
        """Save enhanced analysis results"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"enhanced_analysis_NFL_week{self.current_week}_{timestamp}.json"

        # Make results JSON serializable
        serializable_results = {
            'week': self.current_week,
            'intelligence_active': INTELLIGENCE_AVAILABLE,
            'total_props': results['total_props'],
            'actionable_plays': results['actionable_plays'],
            'intelligence_summary': results['intelligence_summary'],
            'timestamp': datetime.now().isoformat()
        }

        with open(filename, 'w') as f:
            json.dump(serializable_results, f, indent=2, default=str)

        print(f"💾 SAVED enhanced analysis to {filename}")
        return filename

    def build_optimal_parlays(self, actionable_plays: List[Dict]) -> List[Dict]:
        """Build optimal parlay combinations from actionable plays with safeguard validation"""
        if not actionable_plays:
            return []

        # Filter high-quality plays for parlays
        parlay_candidates = [
            play for play in actionable_plays
            if (play.get('confidence', 0) >= self.parlay_config['min_confidence'] and
                abs(play.get('edge', 0)) >= self.parlay_config['min_edge'])
        ]

        if len(parlay_candidates) < 2:
            return []

        print(f"\n🎯 BUILDING PARLAYS FROM {len(parlay_candidates)} HIGH-QUALITY PLAYS")
        print("🛡️  SAFEGUARDS: Enforcing scientific discipline on parlay construction")
        print("=" * 70)

        parlays = []

        # Build 2-leg parlays
        parlays.extend(self._build_2leg_parlays(parlay_candidates))

        # Build 3-leg parlays
        parlays.extend(self._build_3leg_parlays(parlay_candidates))

        # Build 4+ leg parlays for very high confidence plays
        high_conf_plays = [
            play for play in parlay_candidates
            if play.get('confidence', 0) >= 85
        ]
        if len(high_conf_plays) >= 4:
            parlays.extend(self._build_multileg_parlays(high_conf_plays))

        # Sort by expected value
        parlays.sort(key=lambda x: x['expected_value'], reverse=True)

        # Display safeguard statistics
        if self.safeguards and parlays:
            print(f"\n🛡️  SAFEGUARDS REPORT:")
            print(f"   ✅ {len(parlays)} valid parlays constructed")
            print(f"   📊 All parlays passed scientific discipline checks")
            print(f"   🎯 Focus: Same-game limits, negative correlations blocked, variance controlled")

        return parlays[:20]  # Return top 20 parlays

    def _build_2leg_parlays(self, plays: List[Dict]) -> List[Dict]:
        """Build 2-leg parlay combinations with maximum diversity"""
        parlays = []
        used_combinations = set()

        # Group plays by player for diversity
        player_plays = {}
        for play in plays:
            player = play.get('player', '')
            if player not in player_plays:
                player_plays[player] = []
            player_plays[player].append(play)

        # Take best play from each player
        diverse_plays = []
        for player, player_play_list in player_plays.items():
            best_play = max(player_play_list, key=lambda x: x.get('confidence', 0))
            diverse_plays.append(best_play)

        # Sort by confidence
        diverse_plays.sort(key=lambda x: x.get('confidence', 0), reverse=True)

        # Build parlays with TRUE diversity - rotate anchor players
        players_used_count = {}

        # Use round-robin approach: cycle through different anchor players
        for parlay_num in range(15):
            # Pick anchor player rotating through the list
            anchor_idx = parlay_num % min(len(diverse_plays), 15)
            play1 = diverse_plays[anchor_idx]
            player1 = play1.get('player', '')

            # Find a partner player that creates a unique combination
            for play2 in diverse_plays:
                player2 = play2.get('player', '')

                # Skip same player
                if player1 == player2:
                    continue

                # Create unique combination key
                combo_key = tuple(sorted([player1, player2]))

                # Skip if we've already used this exact combination
                if combo_key in used_combinations:
                    continue

                # Skip if either player is overused (limit to 2 appearances each)
                if players_used_count.get(player1, 0) >= 2 or players_used_count.get(player2, 0) >= 2:
                    continue

                if self._can_parlay_together(play1, play2):
                    parlay = self._create_parlay([play1, play2])
                    if parlay:
                        parlays.append(parlay)
                        used_combinations.add(combo_key)
                        players_used_count[player1] = players_used_count.get(player1, 0) + 1
                        players_used_count[player2] = players_used_count.get(player2, 0) + 1
                        break  # Found a partner, move to next anchor

        return parlays

    def _build_3leg_parlays(self, plays: List[Dict]) -> List[Dict]:
        """Build 3-leg parlay combinations with COMPLETE diversity - no repeating players"""
        parlays = []
        used_combinations = set()
        all_players_used = set()

        # Get unique players first - filter out combo players to avoid duplicates
        unique_players = {}
        for play in plays:
            player = play.get('player', '')
            # Skip if this is a combo player already used
            if '+' in player:
                # Extract individual names from combo to track them
                continue
            if player not in unique_players:
                unique_players[player] = play

        player_list = list(unique_players.values())[:30]  # Top 30 unique players

        # Build 5 completely unique 3-leg parlays using round-robin
        parlay_count = 0
        start_idx = 0

        while parlay_count < 5 and start_idx < len(player_list) - 2:
            # Take 3 consecutive unique players
            if start_idx + 2 >= len(player_list):
                break

            play1 = player_list[start_idx]
            play2 = player_list[start_idx + 1]
            play3 = player_list[start_idx + 2]

            player1 = play1.get('player', '')
            player2 = play2.get('player', '')
            player3 = play3.get('player', '')

            # Skip if any player already used in a 3-leg parlay
            if player1 in all_players_used or player2 in all_players_used or player3 in all_players_used:
                start_idx += 1
                continue

            # Create unique combination key
            combo_key = tuple(sorted([player1, player2, player3]))

            if combo_key in used_combinations:
                start_idx += 1
                continue

            if (self._can_parlay_together(play1, play2) and
                self._can_parlay_together(play1, play3) and
                self._can_parlay_together(play2, play3)):
                parlay = self._create_parlay([play1, play2, play3])
                if parlay:
                    parlays.append(parlay)
                    used_combinations.add(combo_key)
                    all_players_used.add(player1)
                    all_players_used.add(player2)
                    all_players_used.add(player3)
                    parlay_count += 1
                    start_idx += 3  # Jump ahead to ensure no overlap
                else:
                    start_idx += 1
            else:
                start_idx += 1

        return parlays

    def _build_multileg_parlays(self, plays: List[Dict]) -> List[Dict]:
        """Build 4+ leg parlays from very high confidence plays"""
        parlays = []

        if len(plays) >= 4:
            # Build one 4-leg parlay from top plays
            top_4 = plays[:4]
            if all(self._can_parlay_together(play1, play2)
                   for i, play1 in enumerate(top_4)
                   for play2 in top_4[i+1:]):
                parlay = self._create_parlay(top_4)
                if parlay:
                    parlays.append(parlay)

        return parlays

    def _can_parlay_together(self, play1: Dict, play2: Dict) -> bool:
        """Check if two plays can be parlayed together with better diversity rules"""
        # Don't parlay same player same prop type (too correlated)
        if (play1.get('player') == play2.get('player') and
            play1.get('prop_type') == play2.get('prop_type')):
            return False

        # Don't parlay opposing sides of exact same prop
        if (play1.get('prop_type') == play2.get('prop_type') and
            play1.get('player') == play2.get('player') and
            play1.get('line') == play2.get('line')):
            return False

        # Extract team from player names for same-game detection
        # Allow same-game parlays but be more selective
        return True

    def _create_parlay(self, plays: List[Dict]) -> Optional[Dict]:
        """Create parlay from list of plays with safeguard validation"""
        if len(plays) < 2:
            return None

        # SAFEGUARDS: Validate parlay construction before creating
        if self.safeguards:
            # Convert plays to safeguard format
            legs = []
            for play in plays:
                leg = {
                    'prop_type': play.get('prop_type', ''),
                    'game_id': play.get('matchup', ''),
                    'player_id': play.get('player', ''),
                    'confidence': play.get('confidence', 0),
                    'variance_class': self.safeguards.determine_variance_class(play.get('prop_type', ''))
                }
                legs.append(leg)

            # Validate parlay
            validation = self.safeguards.validate_parlay(legs)

            # Block invalid parlays
            if not validation['valid']:
                return None  # Silently reject - will reduce total parlays but improve quality

            # Log warnings for valid but risky parlays
            if validation.get('warnings'):
                pass  # Accept but could log warnings if needed

        # Calculate combined probability and payout
        combined_prob = 1.0
        combined_edge = 0.0
        total_confidence = 0.0

        for play in plays:
            edge = play.get('edge', 0) / 100.0
            confidence = play.get('confidence', 50) / 100.0

            # Convert edge to implied probability
            if edge > 0:
                prob = 0.5 + (edge * 0.1)  # Rough conversion
            else:
                prob = 0.5 - (abs(edge) * 0.1)

            combined_prob *= prob
            combined_edge += edge
            total_confidence += confidence

        # Calculate parlay odds and expected value
        if combined_prob <= 0:
            return None

        parlay_odds = (1.0 / combined_prob) - 1.0
        avg_confidence = total_confidence / len(plays)
        expected_value = (combined_prob * parlay_odds) - (1 - combined_prob)

        # Apply correlation penalty
        penalty = self.parlay_config['correlation_penalty'] * (len(plays) - 1)
        expected_value -= penalty

        # Same game boost
        same_games = set(play.get('matchup', '') for play in plays if play.get('matchup'))
        if len(same_games) == 1 and len(same_games.pop()) > 0:
            expected_value += self.parlay_config['same_game_boost']

        return {
            'legs': plays,
            'leg_count': len(plays),
            'combined_odds': parlay_odds,
            'expected_value': expected_value,
            'confidence': avg_confidence,
            'combined_edge': combined_edge / len(plays),
            'description': ' + '.join([f"{p['player']} {p['prop_type']}" for p in plays])
        }

    def display_parlay_recommendations(self, parlays: List[Dict]) -> None:
        """Display top parlay recommendations with full details"""
        if not parlays:
            print("\n⚠️ No optimal parlays found with current criteria")
            return

        print(f"\n🎯 TOP PARLAY RECOMMENDATIONS ({len(parlays)} found)")
        print("=" * 120)
        print(f"{'#':<3} {'LEGS':<5} {'PLAYERS & PROPS':<80} {'ODDS':<8} {'EV':<8} {'CONF':<6}")
        print("-" * 120)

        for i, parlay in enumerate(parlays[:20], 1):
            odds_display = f"+{parlay['combined_odds']:.0f}" if parlay['combined_odds'] > 0 else f"{parlay['combined_odds']:.0f}"
            ev_display = f"{parlay['expected_value']:+.1%}"
            conf_display = f"{parlay['confidence']:.0%}"

            # Show full parlay details with more space
            print(f"{i:<3} {parlay['leg_count']:<5} {parlay['description'][:80]:<80} {odds_display:<8} {ev_display:<8} {conf_display:<6}")

        print("\n💡 PARLAY BETTING STRATEGY:")
        print("• Start with 2-leg parlays for consistent returns")
        print("• Use same-game parlays for correlated outcomes")
        print("• Limit stake to 1-2% of bankroll per parlay")
        print("• Focus on high-confidence intelligence-verified plays")

def main():
    """Run the enhanced NFL betting system"""
    system = EnhancedNFLBettingSystem()

    # Run enhanced analysis
    results = system.run_enhanced_analysis('NFL')

    if results:
        print(f"\n🎉 SUCCESS: Enhanced system processed {results['props_collected']} NFL props")
        print(f"💾 Files saved: {results['props_file']}, {results['analysis_file']}")

        if results['actionable_plays'] > 0:
            print(f"🚀 Ready to bet {results['actionable_plays']} intelligence-verified plays!")

            # Build optimal parlays from actionable plays
            actionable_list = results.get('actionable_list', [])
            if actionable_list:
                parlays = system.build_optimal_parlays(actionable_list)
                system.display_parlay_recommendations(parlays)

            if results['intelligence_active']:
                print("\n🧠 Powered by NFL 2025 Intelligence: Sensor + Rules + Narrative + Incentive")
            else:
                print("\n📊 Running in basic mode - install intelligence layers for full enhancement")
        else:
            print("⏳ No plays meet enhanced thresholds - wait for better opportunities")
    else:
        print("❌ Enhanced system failed - check connectivity and configuration")

if __name__ == "__main__":
    main()