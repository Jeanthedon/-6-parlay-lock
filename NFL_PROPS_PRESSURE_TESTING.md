# NFL Props Pressure Testing Framework

## Overview
Comprehensive load and performance testing framework for the 6 Parlay Lock system. Tests system behavior under realistic NFL betting loads, from normal game days to Super Bowl chaos.

## Architecture

### Three-Component System

```
┌─────────────────────────────────────────────────────────────┐
│                NFL Props Pressure Tester                     │
│                  (Orchestrator)                              │
│  - Test scenario management                                  │
│  - Config loading                                            │
│  - Report generation                                         │
└──────────────────┬────────────────────┬─────────────────────┘
                   │                    │
                   ▼                    ▼
      ┌────────────────────┐  ┌─────────────────────┐
      │  Load Generator    │  │  Monitor            │
      │  - Request gen     │  │  - Metrics tracking │
      │  - Load patterns   │  │  - Performance      │
      │  - Realistic data  │  │  - Bottlenecks      │
      └────────────────────┘  └─────────────────────┘
```

## Files

### 1. `nfl_props_pressure_tester.py` (Main Orchestrator)
**Purpose**: Executes complete test suite with different scenarios
**Key Functions**:
- `run_test_suite()` - Runs all scenarios sequentially
- `warmup_test()` - Gentle baseline establishment
- `normal_load_test()` - Typical game day simulation
- `game_day_test()` - High-traffic game day
- `sunday_surge_test()` - Sunday 1PM kickoff spike
- `super_bowl_test()` - Championship game chaos
- `breaking_point_test()` - Find system limits
- `recovery_test()` - Test recovery after overload

### 2. `nfl_props_load_generator.py` (Load Generation)
**Purpose**: Generate realistic NFL prop bet requests
**Key Features**:
- **Realistic Player Names**: Mahomes, Allen, Jefferson, McCaffrey, etc.
- **Realistic Markets**: Receptions, rush yards, pass yards, TDs, etc.
- **Realistic Lines**: Context-aware (pass yards 225-325, receptions 2-8)
- **Load Patterns**: 
  - `generate_sustained_load(rps, duration)` - Constant RPS
  - `sunday_kickoff_pattern()` - 1PM ET surge simulation
  - `super_bowl_pattern()` - Championship game chaos
  - `injury_news_spike()` - Breaking news spike

### 3. `pressure_test_monitor.py` (Performance Monitoring)
**Purpose**: Track system performance and resource usage
**Metrics Collected**:
- **Throughput**: Requests per second (RPS)
- **Latency**: Average, P50, P95, P99 response times
- **Error Rate**: Percentage of failed requests
- **Resources**: CPU usage, memory usage
- **Breaking Points**: When system degrades
- **Bottlenecks**: What limits performance

### 4. `pressure_test_config.json` (Configuration)
**Purpose**: Centralized test configuration
**Sections**:
- `target_system` - System to test (local script or API)
- `test_parameters` - Timeouts, concurrency limits
- `load_profiles` - Pre-defined load patterns
- `chaos_settings` - Failure injection (optional)
- `monitoring` - Alert thresholds
- `success_criteria` - Pass/fail criteria

## Quick Start

### 1. Basic Test Run
```bash
# Run full test suite with default config
python3 nfl_props_pressure_tester.py

# Expected output:
# - Warmup test (10, 50, 100 RPS)
# - Normal load (10 RPS for 60s)
# - Game day (50 RPS for 180s)
# - Sunday surge (1k → 15k → 8k RPS)
# - Super bowl (100 → 200 → 100 RPS)
# - Breaking point (find limits)
# - Recovery (overload then recover)
```

### 2. Custom Configuration
```bash
# Create custom config
cp pressure_test_config.json my_test_config.json

# Edit: Adjust RPS, duration, thresholds
nano my_test_config.json

# Run with custom config
python3 nfl_props_pressure_tester.py --config my_test_config.json
```

### 3. Test Individual Components
```bash
# Test load generator
python3 nfl_props_load_generator.py
# Output: Generates sample requests, burst, sustained load

# Test monitor
python3 pressure_test_monitor.py
# Output: Simulates monitoring 100 requests
```

## Test Scenarios

### Scenario 1: Warmup Test
**Purpose**: Establish baseline performance
**Load Pattern**:
- 10 RPS for 60 seconds (600 requests)
- 50 RPS for 60 seconds (3,000 requests)
- 100 RPS for 60 seconds (6,000 requests)

**Success Criteria**:
- Error rate < 5%
- All requests complete

### Scenario 2: Normal Load Test
**Purpose**: Test typical weekday load
**Load Pattern**:
- 10 RPS sustained for 60 seconds

**Success Criteria**:
- Error rate < 1%
- P99 latency < 5 seconds

### Scenario 3: Game Day Load
**Purpose**: Test Sunday NFL game day
**Load Pattern**:
- 50 RPS sustained for 180 seconds (9,000 requests)

**Success Criteria**:
- Error rate < 5%
- System remains responsive

### Scenario 4: Sunday Kickoff Surge
**Purpose**: Simulate Sunday 1PM ET spike
**Load Pattern**:
- 2,000 RPS baseline (60s)
- 10,000 RPS spike (10s)
- 15,000 RPS peak (30s)
- 8,000 RPS sustained (120s)
- 3,000 RPS return (60s)

**Success Criteria**:
- System handles spike without crashing
- Recovery after peak

### Scenario 5: Super Bowl Chaos
**Purpose**: Maximum load simulation
**Load Pattern**:
- 100 RPS pre-game (60s)
- 200 RPS kickoff peak (60s)
- 100 RPS sustained (180s)

**Success Criteria**:
- System survives chaos
- Graceful degradation only

### Scenario 6: Breaking Point Test
**Purpose**: Find system limits
**Load Pattern**:
- Start at 10 RPS
- Increase by 50% every 30 seconds
- Stop when error rate > 5%

**Result**: Reports breaking point RPS

### Scenario 7: Recovery Test
**Purpose**: Test recovery after overload
**Load Pattern**:
- 200 RPS overload (30s)
- 10 RPS normal load (60s)

**Success Criteria**:
- Error rate drops below 1% during recovery

## Output Files

### 1. Console Output
Real-time progress with live stats:
```
📊 RPS:    150 | Latency:   234ms (p50)  891ms (p99) | Errors:  2.1% | CPU: 45.3% | Mem:  1234MB
```

### 2. JSON Report
**File**: `pressure_test_report_YYYYMMDD_HHMMSS.json`
**Sections**:
- `summary` - Pass/fail, success rate, total requests
- `detailed_results` - Per-scenario results
- `performance_metrics` - Latency, throughput, resources
- `bottlenecks` - Identified performance issues
- `recommendations` - Optimization suggestions

**Example**:
```json
{
  "summary": {
    "passed": 6,
    "total": 7,
    "success_rate": 0.857,
    "system_calls": 1543,
    "system_errors": 12
  },
  "performance_metrics": {
    "test_summary": {
      "total_requests": 1543,
      "avg_throughput_rps": 45.32,
      "peak_rps": 187.5,
      "error_rate_percentage": 0.78
    },
    "latency_metrics": {
      "average_ms": 234.5,
      "p50_ms": 198.3,
      "p95_ms": 567.8,
      "p99_ms": 891.2
    }
  },
  "bottlenecks": [
    "Latency: P99 at 891ms - Response time optimization needed"
  ],
  "recommendations": [
    "High average latency - Profile slow operations",
    "High CPU usage - Consider horizontal scaling"
  ]
}
```

## Performance Metrics

### Throughput Metrics
- **RPS (Requests Per Second)**: Current request rate
- **Peak RPS**: Highest achieved RPS
- **Avg Throughput**: Average RPS over test duration

### Latency Metrics
- **Average Latency**: Mean response time
- **P50 (Median)**: 50% of requests faster than this
- **P95**: 95% of requests faster than this
- **P99**: 99% of requests faster than this

### Error Metrics
- **Error Rate**: Percentage of failed requests
- **Error Types**: Breakdown by error type (timeout, system_error)

### Resource Metrics
- **CPU Usage**: Percentage CPU utilization
- **Memory Usage**: RAM consumption (MB and %)
- **Peak Resources**: Highest resource usage observed

## Configuration Guide

### Adjusting Load Profiles

**Light Testing** (development):
```json
"normal_day": {
  "rps": 5,
  "duration_seconds": 30
}
```

**Heavy Testing** (pre-production):
```json
"super_bowl": {
  "peak_rps": 500,
  "duration_seconds": 600
}
```

### Success Criteria

**Strict** (production-ready):
```json
"success_criteria": {
  "max_error_rate": 0.01,     // 1% max
  "max_p99_latency_ms": 1000, // 1 second
  "min_throughput_rps": 50,
  "max_cpu_percent": 80
}
```

**Lenient** (early testing):
```json
"success_criteria": {
  "max_error_rate": 0.10,     // 10% max
  "max_p99_latency_ms": 10000, // 10 seconds
  "min_throughput_rps": 1,
  "max_cpu_percent": 95
}
```

## Integration with Existing System

### How It Works
1. **Load Generator** creates realistic NFL prop requests
2. **Requests batched** into CSV files (100 props per batch)
3. **System executed** via `python3 optimized_6_parlay_system.py`
4. **Monitor tracks** response times, errors, resources
5. **Report generated** with bottlenecks and recommendations

### Data Flow
```
Load Generator → PropRequestBatch → CSV File → 6 Parlay System → Monitor
                                        ↓
                                 data/pressure_test_batch_N.csv
```

### Compatibility
- **Input**: Generates props in same format as `data/nfl_props.csv`
- **Output**: Doesn't interfere with `deployment_results/` files
- **Cleanup**: Removes temporary CSVs after each batch

## Interpreting Results

### ✅ Good Results
- Error rate < 1%
- P99 latency < 1 second
- CPU < 80%
- All scenarios pass

### ⚠️ Warning Signs
- Error rate 1-5%
- P99 latency 1-5 seconds
- CPU 80-90%
- Breaking point < 100 RPS

### ❌ Critical Issues
- Error rate > 5%
- P99 latency > 5 seconds
- CPU > 90%
- Breaking point < 50 RPS
- System crashes during test

## Troubleshooting

### Issue: High Error Rate
**Symptoms**: >5% failed requests
**Possible Causes**:
- System timeout too low
- Input data invalid
- System bugs under load

**Solutions**:
1. Increase `request_timeout` in config
2. Check system error messages in console
3. Reduce RPS to find stable threshold

### Issue: High Latency
**Symptoms**: P99 > 5 seconds
**Possible Causes**:
- CPU bottleneck
- Memory bottleneck
- I/O bottleneck (CSV reading/writing)

**Solutions**:
1. Profile system with `cProfile`
2. Optimize slow functions
3. Add caching for repeated operations

### Issue: System Crashes
**Symptoms**: Python errors, segfaults
**Possible Causes**:
- Memory leak
- Unhandled exceptions
- Resource exhaustion

**Solutions**:
1. Check error logs
2. Add try/except blocks
3. Implement resource limits

### Issue: Low Throughput
**Symptoms**: Breaking point < 50 RPS
**Possible Causes**:
- Synchronous processing
- Blocking I/O
- Inefficient algorithms

**Solutions**:
1. Profile bottleneck operations
2. Add async processing
3. Optimize data structures

## Advanced Usage

### Custom Test Scenario
```python
# In nfl_props_pressure_tester.py
async def my_custom_test(self) -> Dict[str, Any]:
    """My custom test scenario"""
    print("Running custom scenario...")
    
    await self.monitor.start_monitoring()
    
    result = await self.execute_batch_load([
        (20, 120, "Phase 1: Ramp up"),
        (100, 60, "Phase 2: Peak load"),
        (20, 60, "Phase 3: Cool down")
    ])
    
    await self.monitor.stop_monitoring()
    
    return result

# Add to test_scenarios in run_test_suite()
test_scenarios = [
    # ... existing scenarios ...
    ("My Custom Test", self.my_custom_test),
]
```

### Chaos Engineering
Enable in config to inject failures:
```json
"chaos_settings": {
  "enable_chaos": true,
  "failure_injection_rate": 0.01,  // 1% requests fail randomly
  "corrupt_data_rate": 0.01,        // 1% props have bad data
  "random_timeouts": true
}
```

### API Mode (Future)
If you expose system as HTTP API:
```json
"target_system": {
  "mode": "api",
  "base_url": "http://localhost:8000",
  "endpoint": "/v1/generate-parlays"
}
```

## Comparison with Existing Pressure Testers

### This Framework vs. Existing Tools

| Feature | **NFL Props Pressure Tester** (NEW) | `system_pressure_tester.py` | `full_system_pressure_tester.py` |
|---------|-------------------------------------|------------------------------|-----------------------------------|
| **Purpose** | Load/performance testing | Smart prop validation | Chaos engineering |
| **Tests** | Throughput, latency, scaling | Trap detection, data quality | Architecture resilience |
| **Load** | 10-25,000 RPS | N/A | N/A |
| **Metrics** | RPS, P99 latency, CPU, memory | Pass/Yellow/Block flags | Chaos handling |
| **Use Case** | Production readiness | Pre-parlay validation | Development testing |
| **When to Use** | Before big events (Super Bowl) | Every production run | After code changes |

### When to Use Each Tool

1. **Development Phase**: Use `full_system_pressure_tester.py`
   - Test architecture resilience
   - Inject chaos (typos, nulls, edge cases)
   - Validate error handling

2. **Pre-Production Phase**: Use this framework
   - Test performance under load
   - Find breaking points
   - Optimize bottlenecks

3. **Production Phase**: Use `system_pressure_tester.py`
   - Validate prop quality
   - Catch trap props
   - 8-layer smart detection

## Success Metrics

### Target Performance
- **Throughput**: 100+ RPS sustained
- **Latency**: P99 < 500ms
- **Error Rate**: < 1%
- **Resource Usage**: CPU < 70%, Memory < 70%
- **Breaking Point**: > 200 RPS

### Current Baseline (To Be Measured)
Run baseline test to establish current performance:
```bash
python3 nfl_props_pressure_tester.py --scenario warmup
```

## Future Enhancements

### Phase 1 (Current)
- ✅ Load generation with realistic NFL data
- ✅ Performance monitoring (latency, throughput, resources)
- ✅ Multiple test scenarios
- ✅ Detailed reporting with bottleneck detection

### Phase 2 (Future)
- [ ] Distributed load generation (multiple machines)
- [ ] Real-time Grafana dashboard integration
- [ ] Database connection pool monitoring
- [ ] Network I/O tracking
- [ ] Compare baseline vs. current performance

### Phase 3 (Advanced)
- [ ] Chaos engineering integration (random failures)
- [ ] Geographic distribution simulation
- [ ] API mode for HTTP endpoints
- [ ] Kubernetes auto-scaling triggers
- [ ] Continuous performance regression testing

## Related Documentation
- `TESTING_FRAMEWORKS_COMPARISON.md` - Compare all test tools
- `PRESSURE_TESTER_GUIDE.md` - Smart prop validation layer
- `FULL_SYSTEM_PRESSURE_TESTER_GUIDE.md` - Chaos engineering tool
- `README.md` - Main system documentation
- `STATUS.txt` - Quick reference

---

**System Status**: ✅ Ready for testing
**Last Updated**: October 15, 2025
**Version**: 1.0.0
