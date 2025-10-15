#!/usr/bin/env python3
"""
Pressure Test Performance Monitor
Tracks and analyzes system performance during pressure tests
"""

import asyncio
import psutil
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import statistics
import json


@dataclass
class MetricsSnapshot:
    """Single point-in-time metrics snapshot"""
    timestamp: str
    requests_per_second: float
    active_requests: int
    completed_requests: int
    failed_requests: int
    avg_response_time_ms: float
    p50_response_time_ms: float
    p95_response_time_ms: float
    p99_response_time_ms: float
    error_rate: float
    cpu_percent: float
    memory_percent: float
    memory_mb: float


@dataclass
class TestMetrics:
    """Accumulated test metrics"""
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    
    response_times: List[float] = field(default_factory=list)
    error_types: Dict[str, int] = field(default_factory=dict)
    
    snapshots: List[MetricsSnapshot] = field(default_factory=list)
    
    peak_rps: float = 0
    peak_cpu: float = 0
    peak_memory: float = 0


class PressureTestMonitor:
    """Monitors system performance during pressure tests"""
    
    def __init__(self, collection_interval: float = 1.0):
        self.collection_interval = collection_interval
        self.metrics = TestMetrics()
        self.is_running = False
        self.process = psutil.Process()
        
        # Track active requests
        self.active_request_count = 0
        self.completed_this_second = 0
        self.last_collection_time = time.time()
    
    async def start_monitoring(self):
        """Start collecting metrics"""
        self.is_running = True
        self.metrics.start_time = time.time()
        print("📊 Monitoring started")
        
        asyncio.create_task(self._collection_loop())
    
    async def stop_monitoring(self):
        """Stop collecting metrics"""
        self.is_running = False
        self.metrics.end_time = time.time()
        print("📊 Monitoring stopped")
    
    async def _collection_loop(self):
        """Continuous metrics collection loop"""
        while self.is_running:
            try:
                snapshot = self._collect_snapshot()
                self.metrics.snapshots.append(snapshot)
                
                # Track peaks
                self.metrics.peak_rps = max(self.metrics.peak_rps, snapshot.requests_per_second)
                self.metrics.peak_cpu = max(self.metrics.peak_cpu, snapshot.cpu_percent)
                self.metrics.peak_memory = max(self.metrics.peak_memory, snapshot.memory_percent)
                
                # Reset per-second counter
                self.completed_this_second = 0
                
            except Exception as e:
                print(f"⚠️  Metrics collection error: {e}")
            
            await asyncio.sleep(self.collection_interval)
    
    def _collect_snapshot(self) -> MetricsSnapshot:
        """Collect current metrics snapshot"""
        now = time.time()
        elapsed_since_last = now - self.last_collection_time
        rps = self.completed_this_second / elapsed_since_last if elapsed_since_last > 0 else 0
        self.last_collection_time = now
        
        # Calculate response time percentiles
        recent_response_times = self.metrics.response_times[-1000:]  # Last 1000 requests
        
        if recent_response_times:
            p50 = statistics.median(recent_response_times)
            p95 = self._percentile(recent_response_times, 95)
            p99 = self._percentile(recent_response_times, 99)
            avg = statistics.mean(recent_response_times)
        else:
            p50 = p95 = p99 = avg = 0
        
        # Calculate error rate
        total = self.metrics.total_requests
        error_rate = (self.metrics.failed_requests / total) if total > 0 else 0
        
        # System resources
        cpu_percent = self.process.cpu_percent()
        memory_info = self.process.memory_info()
        memory_mb = memory_info.rss / 1024 / 1024
        memory_percent = self.process.memory_percent()
        
        return MetricsSnapshot(
            timestamp=datetime.utcnow().isoformat(),
            requests_per_second=rps,
            active_requests=self.active_request_count,
            completed_requests=self.metrics.successful_requests,
            failed_requests=self.metrics.failed_requests,
            avg_response_time_ms=avg * 1000,
            p50_response_time_ms=p50 * 1000,
            p95_response_time_ms=p95 * 1000,
            p99_response_time_ms=p99 * 1000,
            error_rate=error_rate,
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_mb=memory_mb
        )
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile from sorted data"""
        if not data:
            return 0
        sorted_data = sorted(data)
        index = int((percentile / 100) * len(sorted_data))
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def record_request_start(self):
        """Record that a request has started"""
        self.active_request_count += 1
        self.metrics.total_requests += 1
    
    def record_request_complete(self, response_time: float, success: bool, error_type: Optional[str] = None):
        """Record request completion"""
        self.active_request_count -= 1
        self.completed_this_second += 1
        
        self.metrics.response_times.append(response_time)
        
        if success:
            self.metrics.successful_requests += 1
        else:
            self.metrics.failed_requests += 1
            if error_type:
                self.metrics.error_types[error_type] = self.metrics.error_types.get(error_type, 0) + 1
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive test report"""
        duration = (self.metrics.end_time or time.time()) - self.metrics.start_time
        
        # Calculate overall statistics
        all_response_times = self.metrics.response_times
        
        if all_response_times:
            avg_latency = statistics.mean(all_response_times) * 1000
            p50_latency = statistics.median(all_response_times) * 1000
            p95_latency = self._percentile(all_response_times, 95) * 1000
            p99_latency = self._percentile(all_response_times, 99) * 1000
        else:
            avg_latency = p50_latency = p95_latency = p99_latency = 0
        
        total = self.metrics.total_requests
        error_rate = (self.metrics.failed_requests / total) if total > 0 else 0
        
        return {
            "test_summary": {
                "duration_seconds": round(duration, 2),
                "total_requests": total,
                "successful_requests": self.metrics.successful_requests,
                "failed_requests": self.metrics.failed_requests,
                "error_rate_percentage": round(error_rate * 100, 2),
                "avg_throughput_rps": round(total / duration, 2) if duration > 0 else 0,
                "peak_rps": round(self.metrics.peak_rps, 2)
            },
            "latency_metrics": {
                "average_ms": round(avg_latency, 2),
                "p50_ms": round(p50_latency, 2),
                "p95_ms": round(p95_latency, 2),
                "p99_ms": round(p99_latency, 2)
            },
            "resource_usage": {
                "peak_cpu_percent": round(self.metrics.peak_cpu, 2),
                "peak_memory_percent": round(self.metrics.peak_memory, 2)
            },
            "error_breakdown": self.metrics.error_types,
            "breaking_points": self._identify_breaking_points(),
            "bottlenecks": self._identify_bottlenecks(),
            "recommendations": self._generate_recommendations()
        }
    
    def _identify_breaking_points(self) -> List[Dict[str, Any]]:
        """Identify points where system performance degraded"""
        breaking_points = []
        
        for i, snapshot in enumerate(self.metrics.snapshots):
            # Check for error rate spike
            if snapshot.error_rate > 0.05:  # 5% error threshold
                breaking_points.append({
                    "type": "High Error Rate",
                    "timestamp": snapshot.timestamp,
                    "error_rate": f"{snapshot.error_rate * 100:.1f}%",
                    "rps": snapshot.requests_per_second
                })
            
            # Check for latency spike
            if snapshot.p99_response_time_ms > 5000:  # 5 second threshold
                breaking_points.append({
                    "type": "High Latency",
                    "timestamp": snapshot.timestamp,
                    "p99_latency_ms": snapshot.p99_response_time_ms,
                    "rps": snapshot.requests_per_second
                })
            
            # Check for CPU saturation
            if snapshot.cpu_percent > 90:
                breaking_points.append({
                    "type": "CPU Saturation",
                    "timestamp": snapshot.timestamp,
                    "cpu_percent": snapshot.cpu_percent,
                    "rps": snapshot.requests_per_second
                })
        
        return breaking_points[:10]  # Return top 10
    
    def _identify_bottlenecks(self) -> List[str]:
        """Identify system bottlenecks"""
        bottlenecks = []
        
        if self.metrics.peak_cpu > 80:
            bottlenecks.append(f"CPU: Peaked at {self.metrics.peak_cpu:.1f}% - Consider CPU optimization")
        
        if self.metrics.peak_memory > 80:
            bottlenecks.append(f"Memory: Peaked at {self.metrics.peak_memory:.1f}% - Check for memory leaks")
        
        if self.metrics.response_times:
            p99 = self._percentile(self.metrics.response_times, 99) * 1000
            if p99 > 1000:
                bottlenecks.append(f"Latency: P99 at {p99:.0f}ms - Response time optimization needed")
        
        if self.metrics.failed_requests / self.metrics.total_requests > 0.01:
            bottlenecks.append("Error Rate: >1% failures - Investigate error handling")
        
        return bottlenecks
    
    def _generate_recommendations(self) -> List[str]:
        """Generate performance recommendations"""
        recommendations = []
        
        # Throughput recommendations
        avg_rps = self.metrics.total_requests / (self.metrics.end_time - self.metrics.start_time)
        if avg_rps < 100:
            recommendations.append("Low throughput detected - Consider async processing")
        
        # Latency recommendations
        if self.metrics.response_times:
            avg_latency = statistics.mean(self.metrics.response_times) * 1000
            if avg_latency > 500:
                recommendations.append("High average latency - Profile slow operations")
        
        # Resource recommendations
        if self.metrics.peak_cpu > 70:
            recommendations.append("High CPU usage - Consider horizontal scaling")
        
        if self.metrics.peak_memory > 70:
            recommendations.append("High memory usage - Implement caching strategies")
        
        # Error recommendations
        if self.metrics.failed_requests > 0:
            recommendations.append("Errors detected - Implement retry logic and circuit breakers")
        
        return recommendations
    
    def save_report(self, filename: str):
        """Save report to file"""
        report = self.generate_report()
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"📄 Report saved to: {filename}")
    
    def print_live_stats(self):
        """Print live statistics to console"""
        if not self.metrics.snapshots:
            return
        
        latest = self.metrics.snapshots[-1]
        
        print(f"\r📊 RPS: {latest.requests_per_second:6.0f} | "
              f"Latency: {latest.p50_response_time_ms:5.0f}ms (p50) {latest.p99_response_time_ms:5.0f}ms (p99) | "
              f"Errors: {latest.error_rate*100:4.1f}% | "
              f"CPU: {latest.cpu_percent:4.1f}% | "
              f"Mem: {latest.memory_mb:6.0f}MB", end="")


if __name__ == "__main__":
    # Quick test
    async def test_monitor():
        print("🧪 Testing Pressure Test Monitor\n")
        
        monitor = PressureTestMonitor(collection_interval=0.5)
        await monitor.start_monitoring()
        
        # Simulate some requests
        print("Simulating requests...")
        for i in range(100):
            monitor.record_request_start()
            await asyncio.sleep(0.01)  # Simulate work
            success = True if i < 95 else False  # 5% error rate
            monitor.record_request_complete(0.01, success, "timeout" if not success else None)
            
            if i % 10 == 0:
                monitor.print_live_stats()
        
        await monitor.stop_monitoring()
        
        print("\n\n📈 Generating report...")
        report = monitor.generate_report()
        print(json.dumps(report, indent=2))
    
    asyncio.run(test_monitor())
