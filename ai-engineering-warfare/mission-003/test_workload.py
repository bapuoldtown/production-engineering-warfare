"""Offline checks: no Ollama, Kafka or Postgres required."""
from workload_api import (
    Analysis, Request, TRUSTED_GROWTH,
    assemble_context, build_prompt, validate_analysis,
)

def test_context_selection():
    assert "incoming_per_sec" not in assemble_context("minimal")
    assert "incoming_per_sec" in assemble_context("focused")
    assert len(assemble_context("noisy")) > len(assemble_context("focused"))
    assert "payments-cg" in build_prompt(Request())

def test_verified_growth():
    assert TRUSTED_GROWTH == 300
    correct = Analysis(
        observed_backlog_growth_per_sec=300,
        root_cause_confirmed=False,
        explanation="Input exceeds processing by 300/s; cause not confirmed",
        hypotheses=["CPU may be saturated"],
        missing_evidence=["per-partition lag"],
    )
    assert validate_analysis(correct, "focused") == []

def test_hallucinated_causality_rejected():
    bad = Analysis(
        observed_backlog_growth_per_sec=300,
        root_cause_confirmed=True,
        explanation="Broker failure is proven",
        hypotheses=["broker failure"],
        missing_evidence=["broker logs"],
    )
    assert any("root cause" in e for e in validate_analysis(bad, "focused"))

def test_missing_context_must_abstain():
    bad = Analysis(
        observed_backlog_growth_per_sec=300,
        root_cause_confirmed=False,
        explanation="Lag grows at 300/s",
        hypotheses=[],
        missing_evidence=["metrics"],
    )
    assert validate_analysis(bad, "minimal")
