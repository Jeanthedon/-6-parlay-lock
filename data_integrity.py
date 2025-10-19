import pandas as pd
import numpy as np
import json
import os

class DataIntegrityChecker:
    def __init__(self, props_filepath='data/nfl_props.csv'):
        self.props_filepath = props_filepath
        self.issues = []
        self.props_df = None

    def log_issue(self, issue_type, message, details=None):
        self.issues.append({
            "type": issue_type,
            "message": message,
            "details": details or {}
        })

    def load_data(self):
        if not os.path.exists(self.props_filepath):
            self.log_issue("CRITICAL", f"Props file not found at {self.props_filepath}")
            return False
        try:
            self.props_df = pd.read_csv(self.props_filepath)
            print(f"✅ Successfully loaded {len(self.props_df)} props from {self.props_filepath}")
            return True
        except Exception as e:
            self.log_issue("CRITICAL", f"Failed to load or parse CSV: {e}")
            return False

    def check_missing_values(self):
        print("🔍 Checking for missing values...")
        missing_summary = self.props_df.isnull().sum()
        missing_cols = missing_summary[missing_summary > 0]
        if not missing_cols.empty:
            self.log_issue("WARNING", "Missing values detected", missing_cols.to_dict())
            print(f"   ⚠️ Found missing values in columns: {list(missing_cols.index)}")
        else:
            print("   ✅ No missing values found.")

    def check_data_types(self):
        print("🔍 Checking data types...")
        expected_types = {
            'player': 'object',
            'market': 'object',
            'line': 'float64',
            'confidence': 'float64',
            'team': 'object',
            'game_id': 'object',
            'prediction': 'object'
        }
        
        for col, expected in expected_types.items():
            if col in self.props_df.columns:
                actual_type = self.props_df[col].dtype
                if expected == 'float64':
                    if not np.issubdtype(actual_type, np.number):
                        self.props_df[col] = pd.to_numeric(self.props_df[col], errors='coerce')
                        if self.props_df[col].isnull().any():
                             self.log_issue("ERROR", f"Column '{col}' has non-numeric values.", {"column": col})
                             print(f"   ❌ Column '{col}' contains non-numeric values that were forced to NaN.")
                elif actual_type != expected:
                     self.log_issue("ERROR", f"Incorrect data type for column '{col}'. Expected {expected}, found {actual_type}", {"column": col, "expected": expected, "actual": str(actual_type)})
                     print(f"   ❌ Incorrect data type for column '{col}'.")
        print("   ✅ Data type check complete.")


    def check_confidence_range(self):
        print("🔍 Checking confidence score range (0-100)...")
        if 'confidence' in self.props_df.columns:
            invalid_confidence = self.props_df[(self.props_df['confidence'] < 0) | (self.props_df['confidence'] > 100)]
            if not invalid_confidence.empty:
                self.log_issue("ERROR", "Confidence scores outside of 0-100 range found.", {"count": len(invalid_confidence)})
                print(f"   ❌ Found {len(invalid_confidence)} props with confidence outside the 0-100 range.")
            else:
                print("   ✅ Confidence scores are within the valid range.")

    def check_prediction_values(self):
        print("🔍 Checking prediction values ('OVER'/'UNDER')...")
        if 'prediction' in self.props_df.columns:
            valid_predictions = ['OVER', 'UNDER']
            invalid_preds = self.props_df[~self.props_df['prediction'].str.upper().isin(valid_predictions)]
            if not invalid_preds.empty:
                self.log_issue("ERROR", "Invalid prediction values found.", {"count": len(invalid_preds), "examples": invalid_preds['prediction'].unique().tolist()})
                print(f"   ❌ Found {len(invalid_preds)} props with invalid prediction values (e.g., {invalid_preds['prediction'].unique()[0]}).")
            else:
                print("   ✅ Prediction values are valid.")

    def check_for_duplicates(self):
        print("🔍 Checking for duplicate props (player + market)...")
        duplicates = self.props_df[self.props_df.duplicated(subset=['player', 'market'], keep=False)]
        if not duplicates.empty:
            self.log_issue("WARNING", "Duplicate props found (same player and market).", {"count": len(duplicates), "examples": duplicates.head(2).to_dict('records')})
            print(f"   ⚠️ Found {len(duplicates)} duplicate props. This could cause issues with tiering.")
        else:
            print("   ✅ No duplicate props found.")

    def run_all_checks(self):
        print("\n--- Starting Data Integrity Check ---")
        if not self.load_data():
            print("❌ Halting checks due to critical error.")
            return
        
        self.check_missing_values()
        self.check_data_types()
        self.check_confidence_range()
        self.check_prediction_values()
        self.check_for_duplicates()
        
        print("\n--- Data Integrity Check Complete ---")

    def save_report(self, report_path='deployment_results/data_integrity_report.json'):
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        report = {
            "timestamp": pd.Timestamp.now().isoformat(),
            "file_checked": self.props_filepath,
            "total_props": len(self.props_df) if self.props_df is not None else 0,
            "summary": {
                "critical_issues": len([i for i in self.issues if i['type'] == 'CRITICAL']),
                "errors": len([i for i in self.issues if i['type'] == 'ERROR']),
                "warnings": len([i for i in self.issues if i['type'] == 'WARNING']),
            },
            "issues": self.issues
        }
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=4)
        print(f"\n✅ Report saved to {report_path}")

if __name__ == "__main__":
    checker = DataIntegrityChecker()
    checker.run_all_checks()
    checker.save_report()

    if any(issue['type'] in ['CRITICAL', 'ERROR'] for issue in checker.issues):
        print("\n‼️ CRITICAL or ERROR level issues found. System may not function correctly.")
    elif any(issue['type'] == 'WARNING' for issue in checker.issues):
        print("\n⚠️ WARNING level issues found. Review the report for potential problems.")
    else:
        print("\n🎉 No major data integrity issues found. Data looks clean!")
