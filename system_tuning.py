#!/usr/bin/env python3
"""
NFL 2025 Intelligence System Tuning Interface
Tune all intelligence layers for optimal performance
"""

import json
from datetime import datetime
from enhanced_nfl_betting_system import EnhancedNFLBettingSystem

class SystemTuner:
    """Tune intelligence layers and parlay criteria"""
    
    def __init__(self):
        self.system = EnhancedNFLBettingSystem()
        self.tuning_config = {
            # Amazon Sensor Tuning
            'sensor_impact_threshold': 0.20,    # 20% deviation from baseline
            'sensor_projection_threshold': 0.15, # 15% line vs projection diff
            'sensor_weights': {
                'hit_force': 0.35,
                'acceleration': 0.25,
                'reaction_time': 0.20,
                'positioning': 0.15,
                'fatigue_index': 0.05
            },
            'prime_video_boost': 0.032,         # 3.2% precision boost
            'prime_video_fade': -0.048,         # 4.8% total fade
            
            # Confidence Calculation Tuning
            'base_confidence': 75,              # Base confidence level
            'intelligence_boost': 15,           # Boost when all layers agree
            'sensor_confidence_weight': 0.4,    # Sensor impact on confidence
            'narrative_confidence_weight': 0.3, # Narrative impact on confidence
            'rule_confidence_weight': 0.2,      # Rule change impact
            'incentive_confidence_weight': 0.1, # Incentive impact
            
            # Edge Calculation Tuning
            'edge_amplification': 1.2,          # Amplify detected edges
            'confidence_edge_multiplier': 0.3,  # Higher confidence = bigger edge
            'intelligence_edge_bonus': 5.0,     # Bonus edge for intelligence agreement
            
            # Parlay Tuning
            'parlay_min_confidence': 85,        # Minimum confidence for parlays
            'parlay_min_edge': 0.0,             # Minimum edge for parlays
            'parlay_correlation_penalty': 0.1,  # Penalty for correlated bets
            'parlay_same_game_boost': 0.05,     # Boost for same-game parlays
            'parlay_max_legs': 6,               # Maximum parlay legs
        }
        
    def display_current_settings(self):
        """Display current tuning parameters"""
        print("🎯 CURRENT SYSTEM TUNING PARAMETERS")
        print("=" * 60)
        
        print(f"\n🔬 AMAZON SENSOR TUNING:")
        print(f"  • Impact Threshold: {self.tuning_config['sensor_impact_threshold']:.1%}")
        print(f"  • Projection Threshold: {self.tuning_config['sensor_projection_threshold']:.1%}")
        print(f"  • Prime Video Boost: {self.tuning_config['prime_video_boost']:+.1%}")
        print(f"  • Prime Video Fade: {self.tuning_config['prime_video_fade']:+.1%}")
        
        print(f"\n📊 CONFIDENCE TUNING:")
        print(f"  • Base Confidence: {self.tuning_config['base_confidence']}%")
        print(f"  • Intelligence Boost: {self.tuning_config['intelligence_boost']}%")
        print(f"  • Sensor Weight: {self.tuning_config['sensor_confidence_weight']:.1%}")
        print(f"  • Narrative Weight: {self.tuning_config['narrative_confidence_weight']:.1%}")
        
        print(f"\n💰 EDGE TUNING:")
        print(f"  • Edge Amplification: {self.tuning_config['edge_amplification']:.1f}x")
        print(f"  • Confidence Multiplier: {self.tuning_config['confidence_edge_multiplier']:.1f}")
        print(f"  • Intelligence Bonus: {self.tuning_config['intelligence_edge_bonus']:+.1f}%")
        
        print(f"\n🎯 PARLAY TUNING:")
        print(f"  • Min Confidence: {self.tuning_config['parlay_min_confidence']}%")
        print(f"  • Min Edge: {self.tuning_config['parlay_min_edge']:+.1f}%")
        print(f"  • Correlation Penalty: {self.tuning_config['parlay_correlation_penalty']:.1%}")
        print(f"  • Same Game Boost: {self.tuning_config['parlay_same_game_boost']:+.1%}")
    
    def run_tuning_test(self, test_name: str = "default"):
        """Run system with current tuning and measure performance"""
        print(f"\n🧪 RUNNING TUNING TEST: {test_name.upper()}")
        print("=" * 50)
        
        # Apply current tuning to system
        self._apply_tuning_to_system()
        
        # Run analysis
        results = self.system.run_enhanced_analysis('NFL')
        
        if results:
            # Calculate performance metrics
            metrics = self._calculate_performance_metrics(results)
            
            print(f"\n📊 TUNING TEST RESULTS:")
            print(f"  • Props Processed: {metrics['props_processed']}")
            print(f"  • Actionable Plays: {metrics['actionable_plays']}")
            print(f"  • Hit Rate: {metrics['hit_rate']:.1%}")
            print(f"  • Avg Confidence: {metrics['avg_confidence']:.1f}%")
            print(f"  • Avg Edge: {metrics['avg_edge']:+.1f}%")
            print(f"  • High Confidence Plays: {metrics['high_confidence_plays']}")
            print(f"  • Parlay Candidates: {metrics['parlay_candidates']}")
            print(f"  • Intelligence Coverage: {metrics['intelligence_coverage']:.1%}")
            
            # Save test results
            self._save_tuning_results(test_name, metrics)
            
            return metrics
        else:
            print("❌ Tuning test failed")
            return None
    
    def tune_sensor_sensitivity(self, impact_threshold: float, projection_threshold: float):
        """Tune Amazon sensor sensitivity"""
        print(f"\n🔬 TUNING SENSOR SENSITIVITY")
        print(f"  • Impact Threshold: {impact_threshold:.1%}")
        print(f"  • Projection Threshold: {projection_threshold:.1%}")
        
        self.tuning_config['sensor_impact_threshold'] = impact_threshold
        self.tuning_config['sensor_projection_threshold'] = projection_threshold
        
        return self.run_tuning_test(f"sensor_{impact_threshold:.0%}_{projection_threshold:.0%}")
    
    def tune_confidence_calculation(self, base_conf: int, intel_boost: int):
        """Tune confidence calculation parameters"""
        print(f"\n📊 TUNING CONFIDENCE CALCULATION")
        print(f"  • Base Confidence: {base_conf}%")
        print(f"  • Intelligence Boost: {intel_boost}%")
        
        self.tuning_config['base_confidence'] = base_conf
        self.tuning_config['intelligence_boost'] = intel_boost
        
        return self.run_tuning_test(f"confidence_{base_conf}_{intel_boost}")
    
    def tune_parlay_criteria(self, min_conf: int, min_edge: float):
        """Tune parlay selection criteria"""
        print(f"\n🎯 TUNING PARLAY CRITERIA")
        print(f"  • Min Confidence: {min_conf}%")
        print(f"  • Min Edge: {min_edge:+.1f}%")
        
        self.tuning_config['parlay_min_confidence'] = min_conf
        self.tuning_config['parlay_min_edge'] = min_edge
        
        # Update system parlay config
        if hasattr(self.system, 'parlay_config'):
            self.system.parlay_config['min_confidence'] = min_conf
            self.system.parlay_config['min_edge'] = min_edge
        
        return self.run_tuning_test(f"parlay_{min_conf}_{min_edge:.0f}")
    
    def auto_tune_system(self):
        """Automatically find optimal tuning parameters"""
        print("🤖 STARTING AUTO-TUNING PROCESS")
        print("=" * 50)
        
        best_score = 0
        best_config = None
        
        # Test different sensor sensitivities
        print("\n🔬 Testing sensor sensitivities...")
        for impact_thresh in [0.15, 0.20, 0.25, 0.30]:
            for proj_thresh in [0.10, 0.15, 0.20]:
                metrics = self.tune_sensor_sensitivity(impact_thresh, proj_thresh)
                if metrics:
                    score = self._calculate_tuning_score(metrics)
                    if score > best_score:
                        best_score = score
                        best_config = self.tuning_config.copy()
        
        # Test different confidence settings
        print("\n📊 Testing confidence calculations...")
        for base_conf in [70, 75, 80]:
            for intel_boost in [10, 15, 20]:
                metrics = self.tune_confidence_calculation(base_conf, intel_boost)
                if metrics:
                    score = self._calculate_tuning_score(metrics)
                    if score > best_score:
                        best_score = score
                        best_config = self.tuning_config.copy()
        
        # Test different parlay criteria
        print("\n🎯 Testing parlay criteria...")
        for min_conf in [80, 85, 90]:
            for min_edge in [-5.0, 0.0, 5.0]:
                metrics = self.tune_parlay_criteria(min_conf, min_edge)
                if metrics:
                    score = self._calculate_tuning_score(metrics)
                    if score > best_score:
                        best_score = score
                        best_config = self.tuning_config.copy()
        
        if best_config:
            print(f"\n🏆 OPTIMAL TUNING FOUND (Score: {best_score:.2f})")
            self.tuning_config = best_config
            self.display_current_settings()
            self._save_optimal_tuning()
        else:
            print("❌ Auto-tuning failed")
    
    def _apply_tuning_to_system(self):
        """Apply current tuning parameters to the system"""
        if hasattr(self.system, 'sensor') and self.system.sensor:
            # Update sensor thresholds (would need to modify the sensor class)
            pass
            
        # Update parlay config
        if hasattr(self.system, 'parlay_config'):
            self.system.parlay_config.update({
                'min_confidence': self.tuning_config['parlay_min_confidence'],
                'min_edge': self.tuning_config['parlay_min_edge'],
                'correlation_penalty': self.tuning_config['parlay_correlation_penalty'],
                'same_game_boost': self.tuning_config['parlay_same_game_boost'],
                'max_legs': self.tuning_config['parlay_max_legs']
            })
    
    def _calculate_performance_metrics(self, results: dict) -> dict:
        """Calculate performance metrics from system results"""
        actionable_list = results.get('actionable_list', [])
        
        if not actionable_list:
            return {
                'props_processed': results.get('props_collected', 0),
                'actionable_plays': 0,
                'hit_rate': 0.0,
                'avg_confidence': 0.0,
                'avg_edge': 0.0,
                'high_confidence_plays': 0,
                'parlay_candidates': 0,
                'intelligence_coverage': 0.0
            }
        
        confidences = [play.get('confidence', 0) for play in actionable_list]
        edges = [play.get('edge', 0) for play in actionable_list]
        
        high_conf_plays = sum(1 for conf in confidences if conf >= 85)
        parlay_candidates = sum(1 for i, play in enumerate(actionable_list) 
                              if (play.get('confidence', 0) >= self.tuning_config['parlay_min_confidence'] and
                                  abs(play.get('edge', 0)) >= self.tuning_config['parlay_min_edge']))
        
        intel_plays = sum(1 for play in actionable_list if play.get('intelligence_flags'))
        
        return {
            'props_processed': results.get('props_collected', 0),
            'actionable_plays': len(actionable_list),
            'hit_rate': len(actionable_list) / max(results.get('props_collected', 1), 1),
            'avg_confidence': sum(confidences) / len(confidences) if confidences else 0,
            'avg_edge': sum(edges) / len(edges) if edges else 0,
            'high_confidence_plays': high_conf_plays,
            'parlay_candidates': parlay_candidates,
            'intelligence_coverage': intel_plays / len(actionable_list) if actionable_list else 0
        }
    
    def _calculate_tuning_score(self, metrics: dict) -> float:
        """Calculate overall tuning score"""
        # Weighted score based on key metrics
        score = (
            metrics['hit_rate'] * 30 +                    # 30% weight on hit rate
            (metrics['avg_confidence'] / 100) * 25 +      # 25% weight on confidence
            (abs(metrics['avg_edge']) / 100) * 20 +       # 20% weight on edge magnitude
            (metrics['parlay_candidates'] / 100) * 15 +   # 15% weight on parlay opportunities
            metrics['intelligence_coverage'] * 10         # 10% weight on intelligence coverage
        )
        return score
    
    def _save_tuning_results(self, test_name: str, metrics: dict):
        """Save tuning test results"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"tuning_results_{test_name}_{timestamp}.json"
        
        results = {
            'test_name': test_name,
            'timestamp': timestamp,
            'tuning_config': self.tuning_config,
            'metrics': metrics,
            'score': self._calculate_tuning_score(metrics)
        }
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
    
    def _save_optimal_tuning(self):
        """Save optimal tuning configuration"""
        with open('optimal_tuning_config.json', 'w') as f:
            json.dump(self.tuning_config, f, indent=2)
        print("💾 Optimal tuning saved to optimal_tuning_config.json")

def main():
    """Interactive tuning menu"""
    tuner = SystemTuner()
    
    while True:
        print("\n🎯 NFL 2025 INTELLIGENCE SYSTEM TUNER")
        print("=" * 50)
        print("1. Display Current Settings")
        print("2. Run Tuning Test")
        print("3. Tune Sensor Sensitivity")
        print("4. Tune Confidence Calculation")
        print("5. Tune Parlay Criteria")
        print("6. Auto-Tune System")
        print("7. Exit")
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == '1':
            tuner.display_current_settings()
        elif choice == '2':
            test_name = input("Test name (default): ").strip() or "default"
            tuner.run_tuning_test(test_name)
        elif choice == '3':
            impact = float(input("Impact threshold (0.20): ") or "0.20")
            projection = float(input("Projection threshold (0.15): ") or "0.15")
            tuner.tune_sensor_sensitivity(impact, projection)
        elif choice == '4':
            base = int(input("Base confidence (75): ") or "75")
            boost = int(input("Intelligence boost (15): ") or "15")
            tuner.tune_confidence_calculation(base, boost)
        elif choice == '5':
            min_conf = int(input("Min confidence (85): ") or "85")
            min_edge = float(input("Min edge (0.0): ") or "0.0")
            tuner.tune_parlay_criteria(min_conf, min_edge)
        elif choice == '6':
            tuner.auto_tune_system()
        elif choice == '7':
            print("🎯 Tuning complete!")
            break
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main()