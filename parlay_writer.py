
"""
Handles writing parlays to various output formats with enhanced robustness and typing.
"""
import json
from datetime import datetime
import pandas as pd
import os
from typing import List, Dict, Any

class ParlayWriter:
    def __init__(self, output_dir: str = "deployment_results"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def write_results(self, parlays: List[Dict[str, Any]], final_df: pd.DataFrame):
        """Writes all result files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.write_json(parlays, timestamp)
        self.write_csv(parlays)
        self.write_summary_report(parlays, timestamp)
        print(f"✅ All results saved to '{self.output_dir}' directory.")

    def write_json(self, parlays: List[Dict[str, Any]], timestamp: str):
        """Saves the full parlay data to a JSON file."""
        filename = os.path.join(self.output_dir, f"parlay_locks_{timestamp}.json")
        try:
            with open(filename, 'w') as f:
                json.dump(parlays, f, indent=4)
            print(f"   - JSON report saved: {os.path.basename(filename)}")
        except Exception as e:
            print(f"   - ❌ Error saving JSON report: {e}")

    def write_csv(self, parlays: List[Dict[str, Any]]):
        """Saves a user-friendly betting sheet to CSV."""
        filename = os.path.join(self.output_dir, "real_names_betting_sheet.csv")
        rows = []
        for parlay in parlays:
            for leg in parlay.get('legs', []):
                rows.append({
                    "Parlay Tier": parlay.get('name', 'N/A'),
                    "Player": leg.get('player_name', 'N/A'),
                    "Market": leg.get('market', 'N/A'),
                    "Prediction": f"{leg.get('prediction', 'N/A')} {leg.get('line', 'N/A')}",
                    "Confidence": f"{leg.get('confidence', 0):.1f}%%",
                    "Stake": f"${parlay.get('stake', 0):.2f}"
                })
        
        if not rows:
            print("   - ⚠️ No legs found to create a CSV betting sheet.")
            return

        try:
            df = pd.DataFrame(rows)
            df.to_csv(filename, index=False)
            print(f"   - CSV betting sheet saved: {os.path.basename(filename)}")
        except Exception as e:
            print(f"   - ❌ Error saving CSV betting sheet: {e}")

    def write_summary_report(self, parlays: List[Dict[str, Any]], timestamp: str):
        """Saves a human-readable summary of the parlays to a text file."""
        filename = os.path.join(self.output_dir, f"summary_report_{timestamp}.txt")
        total_investment = sum(p.get('stake', 0) for p in parlays)
        
        try:
            with open(filename, 'w') as f:
                f.write("="*50 + "\n")
                f.write("Betting System Summary Report\n")
                f.write("="*50 + "\n")
                f.write(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Parlays Generated: {len(parlays)}\n")
                f.write(f"Total Investment: ${total_investment:.2f}\n\n")
                
                for parlay in parlays:
                    f.write(f"--- {parlay.get('name', 'Unnamed Parlay')} ---\n")
                    f.write(f"  Stake: ${parlay.get('stake', 0):.2f}\n")
                    f.write(f"  Combined Probability: {parlay.get('total_probability', 0):.1f}%\n")
                    f.write("  Legs:\n")
                    for leg in parlay.get('legs', []):
                        f.write(f"    - {leg.get('player_name', 'N/A'):<22} {leg.get('market', 'N/A'):<20} {leg.get('prediction', 'N/A')} {leg.get('line', 'N/A')} ({leg.get('confidence', 0):.1f}%)\n")
                    f.write("\n")
            print(f"   - Text summary saved: {os.path.basename(filename)}")
        except Exception as e:
            print(f"   - ❌ Error saving summary report: {e}")
import json
from datetime import datetime
import pandas as pd
import os
from typing import List, Dict, Any

class ParlayWriter:
    def __init__(self, output_dir: str = "deployment_results"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def write_results(self, parlays: List[Dict[str, Any]], final_df: pd.DataFrame):
        """Writes all result files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.write_json(parlays, timestamp)
        self.write_csv(parlays)
        self.write_summary_report(parlays, timestamp)
        print(f"\n✅ All results saved to '{self.output_dir}' directory.")

    def write_json(self, parlays: List[Dict[str, Any]], timestamp: str):
        """Saves the full parlay data to a JSON file."""
        filename = os.path.join(self.output_dir, f"parlay_locks_{timestamp}.json")
        try:
            with open(filename, 'w') as f:
                json.dump(parlays, f, indent=4)
            print(f"   - JSON report saved: {os.path.basename(filename)}")
        except Exception as e:
            print(f"   - ❌ Error saving JSON report: {e}")

    def write_csv(self, parlays: List[Dict[str, Any]]):
        """Saves a user-friendly betting sheet to CSV."""
        filename = os.path.join(self.output_dir, "real_names_betting_sheet.csv")
        rows = []
        for parlay in parlays:
            for leg in parlay.get('legs', []):
                rows.append({
                    "Parlay Tier": parlay.get('name', 'N/A'),
                    "Player": leg.get('player_name', 'N/A'),
                    "Market": leg.get('market', 'N/A'),
                    "Prediction": f"{leg.get('prediction', 'N/A')} {leg.get('line', 'N/A')}",
                    "Confidence": f"{leg.get('confidence', 0):.1f}%",
                    "Stake": f"${parlay.get('stake', 0):.2f}"
                })
        
        if not rows:
            print("   - ⚠️ No legs found to create a CSV betting sheet.")
            return

        try:
            df = pd.DataFrame(rows)
            df.to_csv(filename, index=False)
            print(f"   - CSV betting sheet saved: {os.path.basename(filename)}")
        except Exception as e:
            print(f"   - ❌ Error saving CSV betting sheet: {e}")

    def write_summary_report(self, parlays: List[Dict[str, Any]], timestamp: str):
        """Saves a human-readable summary of the parlays to a text file."""
        filename = os.path.join(self.output_dir, f"summary_report_{timestamp}.txt")
        total_investment = sum(p.get('stake', 0) for p in parlays)
        
        try:
            with open(filename, 'w') as f:
                f.write("="*50 + "\n")
                f.write("Betting System Summary Report\n")
                f.write("="*50 + "\n")
                f.write(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Parlays Generated: {len(parlays)}\n")
                f.write(f"Total Investment: ${total_investment:.2f}\n\n")
                
                for parlay in parlays:
                    f.write(f"--- {parlay.get('name', 'Unnamed Parlay')} ---\n")
                    f.write(f"  Stake: ${parlay.get('stake', 0):.2f}\n")
                    f.write(f"  Combined Probability: {parlay.get('total_probability', 0):.1f}%\n")
                    f.write("  Legs:\n")
                    for leg in parlay.get('legs', []):
                        f.write(f"    - {leg.get('player_name', 'N/A'):<22} {leg.get('market', 'N/A'):<20} {leg.get('prediction', 'N/A')} {leg.get('line', 'N/A')} ({leg.get('confidence', 0):.1f}%)\n")
                    f.write("\n")
            print(f"   - Text summary saved: {os.path.basename(filename)}")
        except Exception as e:
            print(f"   - ❌ Error saving summary report: {e}")
