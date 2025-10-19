import pandas as pd
from typing import List, Dict, Any
import os

class PerformanceAnalyzer:
    """
    Analyzes the performance of generated parlays and the distribution of confidence scores.
    """

    def __init__(self, output_dir: str = "deployment_results/charts"):
        """
        Initializes the PerformanceAnalyzer.

        Args:
            output_dir (str): Directory to save analysis charts and reports.
        """
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def display_run_analysis(self, parlays: List[Dict[str, Any]], final_df: pd.DataFrame):
        """
        Analyzes the results of a single system run, focusing on confidence distribution.

        Args:
            parlays (List[Dict[str, Any]]): The list of generated parlays.
            final_df (pd.DataFrame): The final DataFrame containing all props and their adjusted confidences.
        """
        if not parlays:
            print("\n--- Performance Analysis ---")
            print("No parlays were generated, so no performance analysis to display.")
            return

        all_legs = [leg for parlay in parlays for leg in parlay.get('legs', [])]
        
        if not all_legs:
            print("\n--- Performance Analysis ---")
            print("Parlays were generated, but they contain no legs. Cannot analyze performance.")
            return

        legs_df = pd.DataFrame(all_legs)

        print("\n--- Performance Analysis ---")
        print("\nConfidence Score Distribution (for legs in generated parlays):")
        
        if 'confidence' in legs_df.columns:
            conf_stats = legs_df['confidence'].describe()
            print(f"  - Count:    {conf_stats.get('count', 0):.0f}")
            print(f"  - Mean:     {conf_stats.get('mean', 0):.2f}%")
            print(f"  - Std Dev:  {conf_stats.get('std', 0):.2f}%")
            print(f"  - Min:      {conf_stats.get('min', 0):.2f}%")
            print(f"  - 25%:      {conf_stats.get('25%', 0):.2f}%")
            print(f"  - 50% (Med):{conf_stats.get('50%', 0):.2f}%")
            print(f"  - 75%:      {conf_stats.get('75%', 0):.2f}%")
            print(f"  - Max:      {conf_stats.get('max', 0):.2f}%")
        else:
            print("  - No 'confidence' column found in parlay legs.")

        print("\nOverall Adjusted Confidence Distribution (all props):")
        if 'adjusted_confidence' in final_df.columns:
            adj_conf_stats = final_df['adjusted_confidence'].describe()
            print(f"  - Count:    {adj_conf_stats.get('count', 0):.0f}")
            print(f"  - Mean:     {adj_conf_stats.get('mean', 0):.2f}%")
            print(f"  - Max:      {adj_conf_stats.get('max', 0):.2f}%")
            
            # Highlight potential for Tier 1
            tier_1_potential = final_df[final_df['adjusted_confidence'] >= 80].shape[0]
            tier_2_potential = final_df[final_df['adjusted_confidence'] >= 75].shape[0]
            
            print(f"\n  - Props with 80%+ confidence (Tier 1 Potential): {tier_1_potential}")
            print(f"  - Props with 75%+ confidence (Tier 2 Potential): {tier_2_potential}")
        else:
            print("  - No 'adjusted_confidence' column found in the final DataFrame.")
        
        print("\n--- End of Analysis ---")

    def generate_performance_report(self) -> Dict[str, Any]:
        """Placeholder for a more detailed historical performance report."""
        print("Historical performance report generation is not fully implemented.")
        return {}