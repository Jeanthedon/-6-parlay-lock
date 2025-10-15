#!/usr/bin/env python3
"""
NFL Props Pressure Testing Orchestrator
Execute comprehensive pressure tests against the 6 Parlay Lock system
"""

import asyncio
import argparse
import json
import sys
import os
import subprocess
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

from nfl_props_load_generator import NFLPropsLoadGenerator, PropRequestBatch
from pressure_test_monitor import PressureTestMonitor


class NFLPropsPressureTester:
    """Main orchestrator for NFL props pressure testing"""
    
    def __init__(self, config_file: str):
        self.config = self.load_config(config_file)
        self.load_generator = NFLPropsLoadGenerator(
            max_concurrent=self.config["test_parameters"]["max_concurrent_connections"]
        )
        self.monitor = PressureTestMonitor(collection_interval=1.0)
        self.test_results = []
        
        # Track system invocations
        self.system_calls = 0
        self.system_errors = 0
    
    def load_config(self, config_file: str) -> Dict[str, Any]:
        """Load test configuration"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️  Config file not found: {config_file}")
            print("Creating default configuration...")
            return self.create_default_config(config_file)
    
    def create_default_config(self, config_file: str) -> Dict[str, Any]:
        """Create default configuration"""
        config = {
            "target_system": {
                "mode": "local",
                "script_path": "optimized_6_parlay_system.py"
            },
            "test_parameters": {
                "max_concurrent_connections": 100,
                "connection_timeout": 30,
                "request_timeout": 5,
                "stop_on_failure": False,
                "collect_detailed_metrics": True
            },
            "load_profiles": {
                "normal_day": {"rps": 10, "duration_seconds": 60},
                "game_day": {"rps": 50, "duration_seconds": 180},
                "super_bowl": {"peak_rps": 200, "duration_seconds": 300}
            },
            "chaos_settings": {
                "enable_chaos": False,
                "failure_injection_rate": 0.001,
                "corrupt_data_rate": 0.01
            }
        }
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"✅ Created config: {config_file}")
        return config
    
    async def run_test_suite(self):
        """Execute complete pressure testing suite"""
        print("🏈 NFL PROPS PRESSURE TESTING SUITE")
        print("=" * 60)
        print(f"Target: {self.config['target_system']['script_path']}")
        print(f"Mode: {self.config['target_system']['mode']}")
        print("=" * 60 + "\n")
        
        test_scenarios = [
            ("Warmup Test", self.warmup_test),
            ("Normal Load Test", self.normal_load_test),
            ("Game Day Load", self.game_day_test),
            ("Sunday Kickoff Surge", self.sunday_surge_test),
            ("Super Bowl Chaos", self.super_bowl_test),
            ("Breaking Point Test", self.breaking_point_test),
            ("Recovery Test", self.recovery_test)
        ]
        
        for scenario_name, scenario_func in test_scenarios:
            print(f"\n{'='*60}")
            print(f"📊 SCENARIO: {scenario_name}")
            print('='*60)
            
            try:
                result = await scenario_func()
                self.test_results.append({
                    "scenario": scenario_name,
                    "timestamp": datetime.utcnow().isoformat(),
                    "result": result
                })
                
                if result["passed"]:
                    print(f"\n✅ {scenario_name} PASSED")
                else:
                    print(f"\n❌ {scenario_name} FAILED")
                    if self.config["test_parameters"].get("stop_on_failure", False):
                        print("⛔ Stopping test suite (stop_on_failure=True)")
                        break
                
            except Exception as e:
                print(f"\n💥 {scenario_name} CRASHED: {e}")
                self.test_results.append({
                    "scenario": scenario_name,
                    "timestamp": datetime.utcnow().isoformat(),
                    "result": {"passed": False, "error": str(e)}
                })
            
            # Cool down between tests
            print("\n⏸️  Cooling down (10 seconds)...")
            await asyncio.sleep(10)
        
        self.generate_final_report()
    
    async def warmup_test(self) -> Dict[str, Any]:
        """Gentle warmup to establish baseline"""
        print("Phase 1: 10 requests")
        print("Phase 2: 50 requests")
        print("Phase 3: 100 requests")
        
        await self.monitor.start_monitoring()
        
        result = await self.execute_batch_load([
            (10, 60, "Warmup phase 1"),
            (50, 60, "Warmup phase 2"),
            (100, 60, "Warmup phase 3")
        ])
        
        await self.monitor.stop_monitoring()
        
        return result
    
    async def normal_load_test(self) -> Dict[str, Any]:
        """Simulate typical game day load"""
        profile = self.config["load_profiles"]["normal_day"]
        rps = profile["rps"]
        duration = profile["duration_seconds"]
        
        print(f"Sustained load: {rps} RPS for {duration} seconds")
        
        await self.monitor.start_monitoring()
        result = await self.execute_batch_load([(rps, duration, "Normal load")])
        await self.monitor.stop_monitoring()
        
        return result
    
    async def game_day_test(self) -> Dict[str, Any]:
        """Simulate game day load"""
        profile = self.config["load_profiles"]["game_day"]
        rps = profile["rps"]
        duration = profile["duration_seconds"]
        
        print(f"Game day load: {rps} RPS for {duration} seconds")
        
        await self.monitor.start_monitoring()
        result = await self.execute_batch_load([(rps, duration, "Game day")])
        await self.monitor.stop_monitoring()
        
        return result
    
    async def sunday_surge_test(self) -> Dict[str, Any]:
        """Simulate Sunday 1PM ET kickoff surge"""
        print("Simulating Sunday kickoff surge pattern...")
        
        await self.monitor.start_monitoring()
        
        # Use load generator's Sunday pattern
        requests = await self.load_generator.sunday_kickoff_pattern()
        result = await self.process_requests(requests)
        
        await self.monitor.stop_monitoring()
        
        return result
    
    async def super_bowl_test(self) -> Dict[str, Any]:
        """Simulate Super Bowl load"""
        print("Simulating Super Bowl chaos pattern...")
        
        await self.monitor.start_monitoring()
        
        # Use load generator's Super Bowl pattern (scaled down)
        # Original is too intense, using game_day profile instead
        profile = self.config["load_profiles"]["super_bowl"]
        rps = profile["peak_rps"]
        duration = profile["duration_seconds"]
        
        result = await self.execute_batch_load([
            (rps // 2, 60, "Super Bowl pre-game"),
            (rps, 60, "Kickoff peak"),
            (rps // 2, duration - 120, "Sustained intensity")
        ])
        
        await self.monitor.stop_monitoring()
        
        return result
    
    async def breaking_point_test(self) -> Dict[str, Any]:
        """Find system breaking point"""
        print("Finding system breaking point...")
        
        await self.monitor.start_monitoring()
        
        rps = 10
        breaking_point_found = False
        breaking_point_rps = 0
        
        while rps <= 1000 and not breaking_point_found:
            print(f"\n  Testing {rps} RPS...")
            result = await self.execute_batch_load([(rps, 30, f"Breaking point test {rps}")])
            
            if result["error_rate"] > 0.05:  # 5% error threshold
                breaking_point_found = True
                breaking_point_rps = rps
                print(f"  💥 Breaking point found at {rps} RPS (error rate: {result['error_rate']*100:.1f}%)")
                break
            
            rps = int(rps * 1.5)  # Increase by 50%
        
        await self.monitor.stop_monitoring()
        
        if breaking_point_found:
            return {
                "passed": True,
                "breaking_point_rps": breaking_point_rps,
                "error_rate": result["error_rate"]
            }
        else:
            return {
                "passed": True,
                "breaking_point_rps": ">1000",
                "message": "No breaking point found within test limits"
            }
    
    async def recovery_test(self) -> Dict[str, Any]:
        """Test system recovery after overload"""
        print("Testing system recovery...")
        
        await self.monitor.start_monitoring()
        
        # Overload, then back to normal
        result = await self.execute_batch_load([
            (200, 30, "Overload phase"),
            (10, 60, "Recovery phase")
        ])
        
        await self.monitor.stop_monitoring()
        
        # Check if error rate dropped during recovery
        recovery_successful = result["error_rate"] < 0.01
        
        return {
            "passed": recovery_successful,
            "error_rate": result["error_rate"],
            "message": "System recovered" if recovery_successful else "Recovery issues detected"
        }
    
    async def execute_batch_load(
        self, 
        pattern: List[tuple[int, int, str]]
    ) -> Dict[str, Any]:
        """Execute a load pattern and return results"""
        all_requests = []
        
        for rps, duration, phase in pattern:
            print(f"\n  {phase}: {rps} RPS for {duration}s")
            batch = await self.load_generator.generate_sustained_load(rps, duration)
            all_requests.extend(batch)
            self.monitor.print_live_stats()
        
        print()  # New line after live stats
        return await self.process_requests(all_requests)
    
    async def process_requests(self, requests: List) -> Dict[str, Any]:
        """Process generated requests through the 6 Parlay Lock system"""
        print(f"\n  Processing {len(requests)} requests through system...")
        
        # Group requests into batches (simulate concurrent parlay generation)
        batch_size = 100  # Process 100 props at a time
        batches = [requests[i:i+batch_size] for i in range(0, len(requests), batch_size)]
        
        total_requests = 0
        successful_requests = 0
        failed_requests = 0
        
        for i, batch in enumerate(batches):
            batch_obj = PropRequestBatch(batch)
            
            # Save batch to temporary CSV
            temp_csv = f"data/pressure_test_batch_{i}.csv"
            self._save_batch_to_csv(batch_obj, temp_csv)
            
            # Execute system
            self.monitor.record_request_start()
            start_time = time.time()
            
            success = await self._execute_system(temp_csv)
            
            elapsed = time.time() - start_time
            self.monitor.record_request_complete(elapsed, success, None if success else "system_error")
            
            total_requests += 1
            if success:
                successful_requests += 1
            else:
                failed_requests += 1
            
            # Cleanup
            if os.path.exists(temp_csv):
                os.remove(temp_csv)
            
            # Show progress
            if (i + 1) % 10 == 0:
                self.monitor.print_live_stats()
        
        error_rate = failed_requests / total_requests if total_requests > 0 else 0
        
        return {
            "passed": error_rate < 0.05,  # Pass if <5% error rate
            "total_requests": total_requests,
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "error_rate": error_rate
        }
    
    def _save_batch_to_csv(self, batch: PropRequestBatch, filename: str):
        """Save prop batch to CSV for system input"""
        import csv
        
        data = batch.to_csv_format()
        
        with open(filename, 'w', newline='') as f:
            if data:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
    
    async def _execute_system(self, data_file: str) -> bool:
        """Execute the 6 Parlay Lock system"""
        try:
            script_path = self.config["target_system"]["script_path"]
            
            # Run system in subprocess
            result = subprocess.run(
                ["python3", script_path],
                capture_output=True,
                timeout=self.config["test_parameters"]["request_timeout"],
                text=True
            )
            
            self.system_calls += 1
            
            if result.returncode == 0:
                return True
            else:
                self.system_errors += 1
                print(f"\n⚠️  System error: {result.stderr[:100]}")
                return False
                
        except subprocess.TimeoutExpired:
            self.system_errors += 1
            print("\n⚠️  System timeout")
            return False
        except Exception as e:
            self.system_errors += 1
            print(f"\n⚠️  System exception: {e}")
            return False
    
    def generate_final_report(self):
        """Generate comprehensive test report"""
        print("\n" + "=" * 60)
        print("📈 PRESSURE TEST FINAL REPORT")
        print("=" * 60)
        
        passed_tests = sum(1 for r in self.test_results if r["result"].get("passed", False))
        total_tests = len(self.test_results)
        
        print(f"\nTests Passed: {passed_tests}/{total_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print(f"\nSystem Invocations: {self.system_calls}")
        print(f"System Errors: {self.system_errors}")
        
        # Get monitor report
        monitor_report = self.monitor.generate_report()
        
        print("\n📊 Performance Metrics:")
        print(f"  Total Requests: {monitor_report['test_summary']['total_requests']}")
        print(f"  Avg Throughput: {monitor_report['test_summary']['avg_throughput_rps']:.2f} RPS")
        print(f"  Peak RPS: {monitor_report['test_summary']['peak_rps']:.2f}")
        print(f"  Error Rate: {monitor_report['test_summary']['error_rate_percentage']:.2f}%")
        
        print("\n⏱️  Latency Metrics:")
        print(f"  Average: {monitor_report['latency_metrics']['average_ms']:.2f}ms")
        print(f"  P50: {monitor_report['latency_metrics']['p50_ms']:.2f}ms")
        print(f"  P95: {monitor_report['latency_metrics']['p95_ms']:.2f}ms")
        print(f"  P99: {monitor_report['latency_metrics']['p99_ms']:.2f}ms")
        
        print("\n💻 Resource Usage:")
        print(f"  Peak CPU: {monitor_report['resource_usage']['peak_cpu_percent']:.1f}%")
        print(f"  Peak Memory: {monitor_report['resource_usage']['peak_memory_percent']:.1f}%")
        
        if monitor_report['bottlenecks']:
            print("\n⚠️  Bottlenecks Detected:")
            for bottleneck in monitor_report['bottlenecks']:
                print(f"  - {bottleneck}")
        
        if monitor_report['recommendations']:
            print("\n💡 Recommendations:")
            for rec in monitor_report['recommendations']:
                print(f"  - {rec}")
        
        # Save detailed report
        report_filename = f"pressure_test_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        full_report = {
            "summary": {
                "passed": passed_tests,
                "total": total_tests,
                "success_rate": passed_tests / total_tests if total_tests > 0 else 0,
                "system_calls": self.system_calls,
                "system_errors": self.system_errors
            },
            "detailed_results": self.test_results,
            "performance_metrics": monitor_report,
            "configuration": self.config,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with open(report_filename, 'w') as f:
            json.dump(full_report, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: {report_filename}")
        print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NFL Props Pressure Tester")
    parser.add_argument("--config", default="pressure_test_config.json", help="Path to config file")
    parser.add_argument("--scenario", help="Run specific scenario only")
    
    args = parser.parse_args()
    
    tester = NFLPropsPressureTester(args.config)
    asyncio.run(tester.run_test_suite())
