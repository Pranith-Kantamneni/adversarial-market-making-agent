from mm.bench.runner import format_report, run_benchmark, run_one


def test_benchmark_is_byte_deterministic():
    assert repr(run_benchmark(range(5), ticks=20)) == repr(run_benchmark(range(5), ticks=20))


def test_benchmark_has_required_evidence():
    report = run_benchmark(range(100), ticks=5)
    assert report["seeds"] == 100
    assert len(report["latency_p50_p95_p99"]) == 3
    assert "bootstrap CI" in format_report(report)

